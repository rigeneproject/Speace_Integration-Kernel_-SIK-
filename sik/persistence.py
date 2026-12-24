"""Kernel instance persistence: signed snapshots (SIK-ACHAN F3-B).

Snapshot format ``sik-kernel-snapshot/1``: canonical JSON header + state,
``state_sha256`` over the canonical state bytes, Ed25519 signature by the
instance (test) key over a purpose-bound envelope in a separate ``.sig``
file. Writes are atomic (temp 0600, fsync, rename, fsync directory) and
the last two generations are kept. Reading verifies permissions, format,
state hash, signature and expected identity; a corrupt latest generation
halts with a typed error and never silently falls back (D-F3-3).

Restore (Kernel.open, replay, report) is F3-C; idempotency/lock F3-D.
"""

from __future__ import annotations

import json
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .canonical import sha256_canonical
from .crypto import HAVE_ED25519, Ed25519Root, ed25519_sign, envelope

SNAPSHOT_FORMAT = "sik-kernel-snapshot/1"
SNAPSHOT_PURPOSE = "kernel_snapshot"
_KEEP_GENERATIONS = 2
_NAME = re.compile(r"^snapshot-(\d+)\.json$")


class PersistenceError(Exception):
    """Base class for persistence failures."""


class SnapshotError(PersistenceError):
    """A snapshot is missing, malformed, tampered or for another instance."""


class PermissionError_(PersistenceError):
    """Home/file permissions are wider than 0700/0600; never fixed silently."""


@dataclass(frozen=True)
class SnapshotInfo:
    path: Path
    ledger_seq: int
    ledger_head: str
    state_sha256: str


def _check_permissions(home: Path, files: Tuple[Path, ...] = ()) -> None:
    mode = stat.S_IMODE(home.stat().st_mode)
    if mode != 0o700:
        raise PermissionError_(f"home {home} mode {mode:04o}, expected 0700")
    for f in files:
        mode = stat.S_IMODE(f.stat().st_mode)
        if mode != 0o600:
            raise PermissionError_(f"file {f} mode {mode:04o}, expected 0600")


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    os.rename(tmp, path)
    _fsync_dir(path.parent)


def _generations(home: Path) -> list:
    found = []
    for p in home.iterdir():
        m = _NAME.match(p.name)
        if m:
            found.append((int(m.group(1)), p))
    return sorted(found)


def write_snapshot(
    home: Path,
    *,
    system_id: str,
    profile_sha256: str,
    policy_hash: str,
    instance_nonce: str,
    ledger_seq: int,
    ledger_head: str,
    created_at: int,
    state: Dict[str, Any],
    signing_key: bytes,
) -> SnapshotInfo:
    """Write a signed snapshot generation; prune to the last two."""
    if not HAVE_ED25519:
        raise SnapshotError("snapshot signing needs the optional dependency: cryptography")
    home = Path(home)
    home.mkdir(parents=True, exist_ok=True)
    if stat.S_IMODE(home.stat().st_mode) != 0o700:
        # A fresh home we just created may inherit a wider umask; only a
        # pre-existing wider home is a halt. Distinguish by emptiness is
        # fragile, so require the caller to prepare 0700 and fail closed.
        raise PermissionError_(f"home {home} is not 0700; prepare it explicitly")
    header = {
        "format": SNAPSHOT_FORMAT,
        "system_id": system_id,
        "profile_sha256": profile_sha256,
        "policy_hash": policy_hash,
        "instance_nonce": instance_nonce,
        "ledger_seq": ledger_seq,
        "ledger_head": ledger_head,
        "created_at": created_at,
        "state_sha256": sha256_canonical(state),
    }
    body = {"header": header, "state": state}
    data = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    env = envelope(SNAPSHOT_PURPOSE, system_id, f"snapshot-{ledger_seq}", header)
    signature = ed25519_sign(signing_key, env)
    path = home / f"snapshot-{ledger_seq}.json"
    _atomic_write(path, data)
    _atomic_write(path.with_name(path.name + ".sig"), (signature + "\n").encode("ascii"))
    gens = _generations(home)
    for _, old in gens[:-_KEEP_GENERATIONS]:
        old.unlink(missing_ok=True)
        old.with_name(old.name + ".sig").unlink(missing_ok=True)
    if len(gens) > _KEEP_GENERATIONS:
        _fsync_dir(home)
    return SnapshotInfo(path=path, ledger_seq=ledger_seq,
                        ledger_head=ledger_head, state_sha256=header["state_sha256"])


def read_snapshot(
    home: Path,
    *,
    expected_system_id: str,
    expected_profile_sha256: str,
    expected_instance_nonce: str,
    public_key: bytes,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Read and verify the latest generation. Returns (header, state).

    Any failure raises a typed error and returns no state; there is no
    silent fallback to an older generation (D-F3-3).
    """
    if not HAVE_ED25519:
        raise SnapshotError("snapshot verification needs the optional dependency: cryptography")
    home = Path(home)
    if not home.is_dir():
        raise SnapshotError(f"home not found: {home}")
    _check_permissions(home)
    gens = _generations(home)
    if not gens:
        raise SnapshotError(f"no snapshot in {home}")
    seq, path = gens[-1]
    sig_path = path.with_name(path.name + ".sig")
    if not sig_path.exists():
        raise SnapshotError(f"missing signature for {path.name}")
    _check_permissions(home, (path, sig_path))
    try:
        body = json.loads(path.read_bytes().decode("utf-8"))
        header, state = body["header"], body["state"]
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise SnapshotError(f"malformed snapshot {path.name}: {exc}") from exc
    if header.get("format") != SNAPSHOT_FORMAT:
        raise SnapshotError(f"unknown snapshot format: {header.get('format')!r}")
    if header.get("ledger_seq") != seq:
        raise SnapshotError("snapshot filename seq does not match header ledger_seq")
    for field, expected in (("system_id", expected_system_id),
                            ("profile_sha256", expected_profile_sha256),
                            ("instance_nonce", expected_instance_nonce)):
        if header.get(field) != expected:
            raise SnapshotError(f"snapshot {field} mismatch: not this instance/profile")
    if sha256_canonical(state) != header.get("state_sha256"):
        raise SnapshotError("state_sha256 mismatch: snapshot state was altered")
    env = envelope(SNAPSHOT_PURPOSE, expected_system_id, f"snapshot-{seq}", header)
    signature = sig_path.read_text(encoding="ascii").strip()
    if not Ed25519Root(public_key).verify(env, signature):
        raise SnapshotError("snapshot signature does not verify")
    return header, state


# --------------------------------------------------------------------- F3-C
import copy as _copy

from .crypto import sign as _sign
from .kernel import Kernel, SIKError
from .ledger import Ledger
from .types import NOT_ADMITTED, Capability, Function, Node, NodeStatus, Provenance

CLOCK_ROLLBACK_TOLERANCE = 120  # D-F3-5
SNAPSHOT_EVERY = 100  # D-F3-2


class RestoreError(PersistenceError):
    """Restore halted; no kernel state is exposed."""


@dataclass(frozen=True)
class RestoreReport:
    ledger_seq: int
    ledger_head: str
    snapshot_seq: int
    snapshot_state_sha256: str
    entries_replayed: int
    truncated_tail: bool
    expired_capabilities: int
    halted: bool
    fencing_token: int = 0


def _node_from_record(rec: Dict[str, Any]) -> Node:
    return Node(
        node_id=rec["node_id"], endpoint=rec["endpoint"],
        provenance=Provenance[rec["provenance"]],
        claimed_function=Function(rec["claimed_function"]),
        licence_ref=rec.get("licence_ref"), via=rec.get("via"),
        data_classes=tuple(rec.get("data_classes", ())),
        personal_data=rec.get("personal_data", False),
        gdpr_basis=rec.get("gdpr_basis"), attested=rec.get("attested", False),
        observed_function=Function(rec["observed_function"]) if rec.get("observed_function") else None,
        status=NodeStatus(rec["status"]), depth=rec["depth"],
        depth_since=rec.get("depth_since", 0), anomalies=rec.get("anomalies", 0),
        anomalies_at_depth=rec.get("anomalies_at_depth", 0),
        anomaly_times=list(rec.get("anomaly_times", [])),
    )



# --------------------------------------------------------------------- F4-C
CERT_FORMAT = "sik-instance-cert/1"
CERT_MAX_VALIDITY = 90 * 86400
_CERT_FIELDS = {"format", "instance_nonce", "public_key", "profile_sha256",
                "key_epoch", "valid_from", "valid_until", "signature"}


def _public_from_private(private_key: bytes) -> bytes:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    return Ed25519PrivateKey.from_private_bytes(private_key).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def make_instance_cert(founder_private_key: bytes, *, instance_nonce: str,
                       public_key: bytes, profile_sha256: str, key_epoch: int,
                       valid_from: int, valid_until: int) -> Dict[str, Any]:
    """Founder-signed instance key certificate (test keys in F4-C)."""
    body = {"format": CERT_FORMAT, "instance_nonce": instance_nonce,
            "public_key": public_key.hex(), "profile_sha256": profile_sha256,
            "key_epoch": key_epoch, "valid_from": valid_from,
            "valid_until": valid_until}
    signed = envelope("instance_cert", instance_nonce, str(key_epoch), body)
    return {**body, "signature": ed25519_sign(founder_private_key, signed)}


def verify_instance_cert(cert: Any, *, founder_public_key: bytes,
                         instance_nonce: str, profile_sha256: str,
                         now: int) -> Dict[str, Any]:
    if not isinstance(cert, dict) or set(cert) != _CERT_FIELDS:
        raise RestoreError("malformed instance certificate")
    body = {k: v for k, v in cert.items() if k != "signature"}
    if body["format"] != CERT_FORMAT or body["instance_nonce"] != instance_nonce             or body["profile_sha256"] != profile_sha256:
        raise RestoreError("instance certificate binding mismatch")
    if body["valid_until"] <= body["valid_from"] or             body["valid_until"] - body["valid_from"] > CERT_MAX_VALIDITY:
        raise RestoreError("instance certificate validity window invalid")
    if not body["valid_from"] <= now <= body["valid_until"]:
        raise RestoreError("instance certificate expired or not yet valid")
    signed = envelope("instance_cert", instance_nonce,
                      str(body["key_epoch"]), body)
    if not Ed25519Root(founder_public_key).verify(signed, cert["signature"]):
        raise RestoreError("instance certificate founder signature invalid")
    return cert


def _cert_path(home: Path, epoch: int) -> Path:
    return Path(home) / f"instance-cert-{epoch}.json"


def _load_certs(home: Path):
    certs = []
    for path in sorted(Path(home).glob("instance-cert-*.json")):
        try:
            certs.append(json.loads(path.read_text(encoding="utf-8")))
        except Exception as exc:
            raise RestoreError(f"malformed certificate file {path.name}") from exc
    return sorted(certs, key=lambda c: c.get("key_epoch", -1))


def _revoked_epochs(home: Path):
    epochs = set()
    for path in Path(home).glob("instance-cert-revoked-*.json"):
        try:
            epochs.add(int(path.stem.rsplit("-", 1)[1]))
        except ValueError:
            raise RestoreError(f"malformed revocation file {path.name}")
    return epochs


def _current_cert(home: Path, *, founder_public_key, instance_nonce,
                  profile_sha256, now):
    certs = _load_certs(home)
    if not certs:
        return None
    if founder_public_key is None:
        raise RestoreError("certified instance requires founder public key")
    cert = certs[-1]
    verify_instance_cert(cert, founder_public_key=founder_public_key,
                         instance_nonce=instance_nonce,
                         profile_sha256=profile_sha256, now=now)
    if cert["key_epoch"] in _revoked_epochs(home):
        raise RestoreError("instance certificate revoked; halted")
    return cert


def store_instance_cert(home: Path, cert: Dict[str, Any]) -> None:
    _atomic_write(_cert_path(home, cert["key_epoch"]),
                  json.dumps(cert, sort_keys=True).encode("utf-8"))

def create_instance(home: Path, *, self_record, root_key, policy, kernel_secret: bytes,
                    profile_sha256: str, instance_nonce: str, now: int,
                    signing_key: bytes, project_rules=(),
                    instance_cert=None, founder_public_key=None) -> Kernel:
    """Genesis for a test instance home; a second genesis is refused."""
    home = Path(home)
    if (home / "instance.json").exists() or (home / "ledger.jsonl").exists():
        raise RestoreError(f"instance already exists in {home}; genesis refused")
    if instance_cert is not None:
        verify_instance_cert(instance_cert,
                             founder_public_key=founder_public_key,
                             instance_nonce=instance_nonce,
                             profile_sha256=profile_sha256, now=now)
        if _public_from_private(signing_key).hex() != instance_cert["public_key"]:
            raise RestoreError("signing key is not the certified instance key")
    home.mkdir(parents=True, exist_ok=True)
    os.chmod(home, 0o700)
    if instance_cert is not None:
        store_instance_cert(home, instance_cert)
    lock = InstanceLock.acquire(home)
    instance = {
        "system_id": self_record.system_id,
        "profile_sha256": profile_sha256,
        "policy_hash": policy.policy_hash(),
        "instance_nonce": instance_nonce,
        "created_at": now,
        "secret_verifier": _secret_verifier(kernel_secret, instance_nonce),
        "fencing_token": 1,
    }
    _atomic_write(home / "instance.json",
                  json.dumps(instance, sort_keys=True).encode("utf-8"))
    kernel = Kernel(self_record, root_key, policy,
                    ledger_path=home / "ledger.jsonl",
                    kernel_secret=kernel_secret, now=now,
                    instance_nonce=instance_nonce, project_rules=project_rules)
    os.chmod(home / "ledger.jsonl", 0o600)
    snapshot_kernel(home, kernel, profile_sha256=profile_sha256,
                    created_at=now, signing_key=signing_key,
                    founder_public_key=founder_public_key)
    kernel._instance_lock = lock
    kernel._fencing_token = 1
    return kernel


def snapshot_kernel(home: Path, kernel: Kernel, *, profile_sha256: str,
                    created_at: int, signing_key: bytes,
                    founder_public_key=None) -> SnapshotInfo:
    cert = _current_cert(Path(home), founder_public_key=founder_public_key,
                         instance_nonce=kernel.instance_nonce,
                         profile_sha256=profile_sha256, now=created_at)
    if cert is not None and _public_from_private(signing_key).hex() != cert["public_key"]:
        raise RestoreError("snapshot signing key is not the certified instance key")
    entries = kernel.ledger.entries()
    return write_snapshot(
        home, system_id=kernel.self_record.system_id,
        profile_sha256=profile_sha256, policy_hash=kernel.policy.policy_hash(),
        instance_nonce=kernel.instance_nonce,
        ledger_seq=len(entries) - 1, ledger_head=entries[-1]["entry_hash"],
        created_at=created_at, state=kernel.state_dict(), signing_key=signing_key)


def maybe_snapshot(home: Path, kernel: Kernel, *, profile_sha256: str, created_at: int,
                   signing_key: bytes, shutdown: bool = False) -> Optional[SnapshotInfo]:
    """D-F3-2 cadence as an explicit call: every 100 entries, or shutdown."""
    seq = len(kernel.ledger) - 1
    gens = _generations(Path(home))
    last = gens[-1][0] if gens else -1
    if shutdown or seq - last >= SNAPSHOT_EVERY:
        return snapshot_kernel(home, kernel, profile_sha256=profile_sha256,
                               created_at=created_at, signing_key=signing_key)
    return None


_KNOWN_KINDS = {
    "genesis", "register", "register_refused", "admit", "admit_refused",
    "authorize_refused", "anomaly", "quarantine", "revoke", "cap_revoke",
    "tripwire", "self_release", "self_release_refused", "belief_store",
    "belief_store_refused", "belief_delta", "belief_delta_refused",
    "governance_approve", "governance_refused", "ingest", "ingest_refused",
    "perception_write", "proposal", "proposal_refused",
    "node_identity", "observation_recorded", "node_key_rotated",
    "cap_renew", "halt_resumed", "instance_key_rotated",
    "instance_cert_revoked",
}


def _replay(kernel: Kernel, entries) -> None:
    """Apply only transitions fully determined by entry bodies; halt otherwise."""
    for e in entries:
        kind, p, ts = e["kind"], e["payload"], e["ts"]
        if kind.startswith(Kernel.NOTE_KINDS):
            continue
        if kind.startswith("admin_"):
            # F4-A receipt entry: the effect entry itself replays; the
            # admin record only attests actor, reason and command hash.
            if not {"actor", "reason", "command_id", "command_sha256"} <= set(p):
                raise RestoreError(f"malformed admin entry at seq {e['seq']}")
            continue
        if kind not in _KNOWN_KINDS:
            raise RestoreError(f"unknown ledger kind {kind!r} at seq {e['seq']}")
        if kind == "register":
            node = _node_from_record(p["node"])
            if node.node_id in kernel.registry._nodes:
                raise RestoreError(f"duplicate register for {node.node_id} at seq {e['seq']}")
            kernel.registry._nodes[node.node_id] = node
        elif kind == "admit":
            node = kernel.registry._nodes.get(p["node_id"])
            if node is None or node.status == NodeStatus.REVOKED:
                raise RestoreError(f"admit for unknown/revoked node at seq {e['seq']}")
            for body in p["capabilities"]:
                kernel._caps[body["cap_id"]] = Capability(
                    **body, signature=_sign(kernel._secret, body))
                kernel._cap_counter = max(
                    kernel._cap_counter, int(body["cap_id"].split("-")[1]))
            node.depth = p["depth"]
            node.depth_since = ts
            node.anomalies_at_depth = 0
            node.status = NodeStatus.QUARANTINE if p["depth"] == 0 else NodeStatus.MEMBER
            kernel.quarantine_buffers.setdefault(node.node_id, [])
        elif kind == "cap_revoke":
            for cid in p["cap_ids"]:
                kernel._caps.pop(cid, None)
                kernel._revoked_caps.add(cid)
        elif kind == "quarantine":
            node = kernel.registry._nodes.get(p["node_id"])
            if node is None:
                raise RestoreError(f"quarantine for unknown node at seq {e['seq']}")
            if node.status != NodeStatus.REVOKED:
                node.depth = 0
                node.depth_since = ts
                node.anomalies_at_depth = 0
                node.status = NodeStatus.QUARANTINE
                kernel.quarantine_buffers.setdefault(node.node_id, [])
        elif kind == "revoke":
            node = kernel.registry._nodes.get(p["node_id"])
            if node is None:
                raise RestoreError(f"revoke for unknown node at seq {e['seq']}")
            kernel.belief.revert_source(node.node_id)
            kernel.perception_buffer = [x for x in kernel.perception_buffer
                                        if x["source"] != node.node_id]
            kernel.proposals = [x for x in kernel.proposals if x["source"] != node.node_id]
            kernel.quarantine_buffers.pop(node.node_id, None)
            node.status = NodeStatus.REVOKED
            node.depth = NOT_ADMITTED
        elif kind == "anomaly":
            node = kernel.registry._nodes.get(p["node_id"])
            if node is None:
                raise RestoreError(f"anomaly for unknown node at seq {e['seq']}")
            node.anomalies = p["anomalies"]
            node.anomalies_at_depth += 1
            node.anomaly_times.append(ts)
        elif kind == "tripwire":
            kernel.tripwires.append({"code": p["code"], "ts": ts, "detail": p["detail"]})
            if p["code"] == "T7":
                kernel.halted = True
        elif kind in ("belief_store", "belief_delta", "governance_approve",
                      "perception_write", "proposal", "ingest", "self_release"):
            # State-changing kinds whose full effect is not determined by the
            # entry body alone in F3-C: halt rather than invent state. A
            # snapshot after such operations restores cleanly.
            raise RestoreError(
                f"entry kind {kind!r} at seq {e['seq']} after snapshot is not "
                "replayable in F3-C; snapshot after it instead")
        elif kind == "node_identity":
            if p["node_id"] not in kernel.registry._nodes:
                raise RestoreError(f"identity for unknown node at seq {e['seq']}")
            kernel.node_identities[p["node_id"]] = dict(p["identity"])
        elif kind == "observation_recorded":
            node = kernel.registry._nodes.get(p["node_id"])
            if node is None:
                raise RestoreError(f"observation for unknown node at seq {e['seq']}")
            kernel.observations.append(dict(p))
            node.observed_function = Function(p["observed_function"])
        elif kind == "node_key_rotated":
            ident = kernel.node_identities.get(p["node_id"])
            if ident is None:
                raise RestoreError(f"rotation without identity at seq {e['seq']}")
            ident["public_key"] = p["public_key"]
            ident["key_epoch"] = p["key_epoch"]
        elif kind == "cap_renew":
            for cid in p["revoked_cap_ids"]:
                kernel._caps.pop(cid, None)
                kernel._revoked_caps.add(cid)
            for body in p["capabilities"]:
                kernel._caps[body["cap_id"]] = Capability(
                    **body, signature=_sign(kernel._secret, body))
                kernel._cap_counter = max(
                    kernel._cap_counter, int(body["cap_id"].split("-")[1]))
        elif kind == "halt_resumed":
            kernel.halted = False
        elif kind in ("instance_key_rotated", "instance_cert_revoked"):
            pass  # certificate files are the state; entry is the record
        # *_refused kinds change no derived state.


def open_instance(home: Path, *, self_record, root_key, policy, kernel_secret: bytes,
                  profile_sha256: str, public_key: bytes, now: int,
                  epigenome_guard=None, founder_public_key=None):
    """Restore a test instance; returns (kernel, RestoreReport). Fail-closed."""
    home = Path(home)
    if not (home / "instance.json").exists():
        raise RestoreError(f"no instance in {home}; genesis has not happened")
    lock = InstanceLock.acquire(home)
    try:
        return _open_locked(home, lock, self_record=self_record, root_key=root_key,
                            policy=policy, kernel_secret=kernel_secret,
                            profile_sha256=profile_sha256, public_key=public_key,
                            now=now, epigenome_guard=epigenome_guard,
                            founder_public_key=founder_public_key)
    except BaseException:
        lock.release()
        raise


def _open_locked(home, lock, *, self_record, root_key, policy, kernel_secret,
                 profile_sha256, public_key, now, epigenome_guard=None,
                 founder_public_key=None):
    _check_permissions(home, (home / "instance.json",))
    instance = json.loads((home / "instance.json").read_text(encoding="utf-8"))
    expected = {"system_id": self_record.system_id,
                "profile_sha256": profile_sha256,
                "policy_hash": policy.policy_hash()}
    for field, want in expected.items():
        if instance.get(field) != want:
            raise RestoreError(f"instance.json {field} mismatch: not this instance/profile")
    if not kernel_secret or instance.get("secret_verifier") != _secret_verifier(
            kernel_secret, instance["instance_nonce"]):
        raise RestoreError("kernel secret does not match this instance; halted")
    instance["fencing_token"] = int(instance.get("fencing_token", 0)) + 1
    _atomic_write(home / "instance.json",
                  json.dumps(instance, sort_keys=True).encode("utf-8"))
    ledger, load_report = Ledger.load(home / "ledger.jsonl")
    entries = ledger.entries()
    if not entries or entries[0]["kind"] != "genesis":
        raise RestoreError("ledger does not start with genesis")
    if entries[0]["payload"].get("instance_nonce") != instance["instance_nonce"]:
        raise RestoreError("genesis instance_nonce does not match instance.json")
    last_ts = entries[-1]["ts"]
    if now < last_ts - CLOCK_ROLLBACK_TOLERANCE:
        raise RestoreError(
            f"clock rollback: now {now} is more than {CLOCK_ROLLBACK_TOLERANCE}s "
            f"before last ledger ts {last_ts}")
    cert = _current_cert(home, founder_public_key=founder_public_key,
                         instance_nonce=instance["instance_nonce"],
                         profile_sha256=profile_sha256, now=now)
    candidate_keys = [public_key]
    if cert is not None:
        # Historical snapshots verify with their epoch certificate key.
        candidate_keys = [bytes.fromhex(c["public_key"])
                          for c in reversed(_load_certs(home))]
        for c in _load_certs(home):
            verify_instance_cert(c, founder_public_key=founder_public_key,
                                 instance_nonce=instance["instance_nonce"],
                                 profile_sha256=profile_sha256,
                                 now=min(max(now, c["valid_from"]), c["valid_until"]))
    header = state = None
    last_exc = None
    for key in candidate_keys:
        try:
            header, state = read_snapshot(
                home, expected_system_id=self_record.system_id,
                expected_profile_sha256=profile_sha256,
                expected_instance_nonce=instance["instance_nonce"], public_key=key)
            break
        except Exception as exc:  # try historical epoch key
            last_exc = exc
    if header is None:
        raise last_exc
    snap_seq = header["ledger_seq"]
    if snap_seq > load_report.head_seq:
        raise RestoreError("snapshot is ahead of the ledger")
    if entries[snap_seq]["entry_hash"] != header["ledger_head"]:
        raise RestoreError("snapshot ledger_head diverges from the ledger entry")
    if header["policy_hash"] != policy.policy_hash():
        raise RestoreError("snapshot policy_hash mismatch")
    try:
        kernel = Kernel._from_restored(
            self_record, root_key, policy, ledger, kernel_secret,
            instance["instance_nonce"], state, epigenome_guard=epigenome_guard)
    except SIKError as exc:
        raise RestoreError(str(exc)) from exc
    replay = entries[snap_seq + 1:]
    _replay(kernel, replay)
    expired = sum(1 for c in kernel._caps.values() if c.expires < now)
    report = RestoreReport(
        ledger_seq=load_report.head_seq, ledger_head=load_report.head_hash,
        snapshot_seq=snap_seq, snapshot_state_sha256=header["state_sha256"],
        entries_replayed=len(replay), truncated_tail=load_report.truncated_tail,
        expired_capabilities=expired, halted=kernel.halted,
        fencing_token=instance["fencing_token"])
    kernel._instance_lock = lock
    kernel._fencing_token = instance["fencing_token"]
    return kernel, report


# --------------------------------------------------------------------- F3-D
import fcntl
import hashlib
import hmac


class LockError(PersistenceError):
    """Another live kernel holds the instance home."""


def _secret_verifier(kernel_secret: bytes, instance_nonce: str) -> str:
    return hmac.new(kernel_secret,
                    f"sik-instance-secret-verifier/1:{instance_nonce}".encode("utf-8"),
                    hashlib.sha256).hexdigest()


class InstanceLock:
    """Exclusive flock on kernel.lock, held for the instance lifetime."""

    def __init__(self, home: Path, fd: int):
        self.home = home
        self._fd = fd

    @classmethod
    def acquire(cls, home: Path) -> "InstanceLock":
        home = Path(home)
        path = home / "kernel.lock"
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        os.fchmod(fd, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            os.close(fd)
            raise LockError(f"instance home {home} is held by another live kernel") from exc
        return cls(home, fd)

    def release(self) -> None:
        if self._fd is not None:
            fcntl.flock(self._fd, fcntl.LOCK_UN)
            os.close(self._fd)
            self._fd = None


def close_instance(kernel: Kernel) -> None:
    lock = getattr(kernel, "_instance_lock", None)
    if lock is not None:
        lock.release()
        kernel._instance_lock = None


class IdempotencyStore:
    """Append-only (node_id, request_id) -> receipt, fsynced per record."""

    def __init__(self, home: Path):
        self.path = Path(home) / "idempotency.jsonl"
        self._records: Dict[Tuple[str, str], Dict[str, Any]] = {}
        self.truncated_tail = False
        if self.path.exists():
            _check_permissions(Path(home), (self.path,))
            raw = self.path.read_bytes()
            lines = raw.split(b"\n")
            tail = lines.pop()
            if tail:
                try:
                    json.loads(tail.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    self.truncated_tail = True
                else:
                    lines.append(tail)
            for line in lines:
                if not line.strip():
                    raise RestoreError("blank line in idempotency store")
                try:
                    rec = json.loads(line.decode("utf-8"))
                    key = (rec["node_id"], rec["request_id"])
                except Exception as exc:
                    raise RestoreError(f"malformed idempotency record: {exc}") from exc
                if key in self._records:
                    raise RestoreError(f"duplicate idempotency key {key}")
                self._records[key] = rec

    def get(self, node_id: str, request_id: str) -> Optional[Dict[str, Any]]:
        rec = self._records.get((node_id, request_id))
        return dict(rec) if rec else None

    def record(self, node_id: str, request_id: str, *, outcome: str,
               ledger_seq: int, entry_hash: str, ts: int) -> Dict[str, Any]:
        key = (node_id, request_id)
        if key in self._records:
            raise RestoreError(f"duplicate idempotency key {key}")
        rec = {"node_id": node_id, "request_id": request_id, "outcome": outcome,
               "ledger_seq": ledger_seq, "entry_hash": entry_hash, "ts": ts}
        with open(self.path, "a", encoding="utf-8") as f:
            os.chmod(self.path, 0o600)
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self._records[key] = rec
        return dict(rec)


def execute_once(home: Path, kernel: Kernel, *, node_id: str, request_id: str,
                 now: int, fn) -> Dict[str, Any]:
    """Run fn once per (node_id, request_id); retries return the receipt.

    fn() must produce the effect and its ledger entry and return an
    outcome string. The idempotency record is fsynced after the effect;
    a crash in between is the window F3-E measures (declared, not hidden).
    """
    store = IdempotencyStore(home)
    existing = store.get(node_id, request_id)
    if existing is not None:
        return existing
    outcome = fn()
    entries = kernel.ledger.entries()
    return store.record(node_id, request_id, outcome=outcome,
                        ledger_seq=len(entries) - 1,
                        entry_hash=entries[-1]["entry_hash"], ts=now)
