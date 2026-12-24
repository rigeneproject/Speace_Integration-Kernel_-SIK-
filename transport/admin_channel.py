"""Founder admin channel (SIK-ACHAN F4-A): signed command envelopes.

Separate from the agent channel: commands arrive as Ed25519-signed
envelopes from the founder operator key, are dispatched to existing
kernel methods only (fixed surface), and each executed command leaves
an ``admin_<command>`` ledger entry with actor, reason and command
hash. The channel transports; it never bypasses gate, dwell, anomaly
or policy checks, and root-signed commands still need their root
signature on the existing bodies.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from sik.crypto import Ed25519Root, envelope
from sik.persistence import IdempotencyStore
from sik.types import Function, Node, Provenance, SelfRecord

FORMAT = "sik-admin-command/1"
MAX_VALIDITY_SECONDS = 300
CLOCK_TOLERANCE_SECONDS = 60
COMMANDS = (
    "register", "admit", "quarantine", "revoke", "record_anomaly",
    "release_self", "governance_approve", "observe_function",
    "rotate_node_key", "renew_capability", "checkpoint",
    "resume_after_halt", "rotate_instance_key",
    "revoke_instance_cert",
)
_FIELDS = {
    "format", "command", "params", "actor", "reason", "issued_at",
    "expires_at", "command_id", "instance_nonce", "signature",
}
_PARAM_FIELDS = {
    "register": {"node"},
    "admit": {"node_id", "function", "depth"},
    "quarantine": {"node_id"},
    "revoke": {"node_id"},
    "record_anomaly": {"node_id", "anomaly_reason"},
    "release_self": {"new_record", "root_signature"},
    "governance_approve": {"delta_id", "root_signature"},
    "observe_function": {"node_id", "observed_function", "evidence"},
    "rotate_node_key": {"node_id", "new_public_key", "old_signature"},
    "renew_capability": {"node_id"},
    "checkpoint": {"signing_key_ref"},
    "resume_after_halt": set(),
    "rotate_instance_key": {"new_cert", "old_signature"},
    "revoke_instance_cert": {"key_epoch"},
}
_NODE_FIELDS = {
    "identity",
    "node_id", "endpoint", "provenance", "claimed_function",
    "licence_ref", "via", "data_classes", "personal_data",
    "gdpr_basis", "attested", "observed_function",
}


class AdminError(Exception):
    """Typed refusal; no kernel mutation has happened."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def command_hash(body: Dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(body)).hexdigest()


def sign_command(private_key: bytes, body: Dict[str, Any]) -> Dict[str, Any]:
    """Operator-side helper (tests/offline tooling): attach the signature."""
    from sik.crypto import ed25519_sign
    env = envelope("admin_command", body["instance_nonce"],
                   body["command_id"], body)
    return {**body, "signature": ed25519_sign(private_key, env)}


class AdminChannel:
    def __init__(self, home: Path, kernel, *, operator_public_key: bytes,
                 instance_nonce: str):
        self.home = Path(home)
        self.kernel = kernel
        self._operator = Ed25519Root(operator_public_key)
        self.instance_nonce = instance_nonce
        self.security_events = []

    def _refuse(self, code: str, detail: str = ""):
        self.security_events.append({"code": code})
        raise AdminError(code, detail)

    def execute(self, env: Any, *, now: int) -> Dict[str, Any]:
        if not isinstance(env, dict) or set(env) != _FIELDS:
            self._refuse("bad_fields")
        body = {k: v for k, v in env.items() if k != "signature"}
        if body["format"] != FORMAT:
            self._refuse("bad_format")
        if body["command"] not in COMMANDS:
            self._refuse("unknown_command", str(body["command"]))
        if not isinstance(body["params"], dict) or \
                set(body["params"]) != _PARAM_FIELDS[body["command"]]:
            self._refuse("bad_params")
        for name in ("actor", "reason", "command_id", "instance_nonce"):
            if not isinstance(body[name], str) or not body[name] or len(body[name]) > 256:
                self._refuse("bad_fields", name)
        if body["instance_nonce"] != self.instance_nonce:
            self._refuse("wrong_instance")
        issued, expires = body["issued_at"], body["expires_at"]
        if not isinstance(issued, int) or not isinstance(expires, int) \
                or expires <= issued or expires - issued > MAX_VALIDITY_SECONDS:
            self._refuse("bad_validity")
        if now > expires or now < issued - CLOCK_TOLERANCE_SECONDS:
            self._refuse("expired")
        signed = envelope("admin_command", body["instance_nonce"],
                          body["command_id"], body)
        if not self._operator.verify(signed, env["signature"]):
            self._refuse("bad_signature")

        digest = command_hash(body)
        store = IdempotencyStore(self.home)
        existing = store.get("admin:" + body["actor"], body["command_id"])
        if existing is not None:
            if existing["outcome"] != digest:
                self._refuse("command_id_conflict")
            return existing

        self._dispatch(body, now=now)
        entry = self.kernel._log("admin_" + body["command"], {
            "actor": body["actor"], "reason": body["reason"],
            "command_id": body["command_id"], "command_sha256": digest,
        }, now)
        return store.record("admin:" + body["actor"], body["command_id"],
                            outcome=digest, ledger_seq=entry["seq"],
                            entry_hash=entry["entry_hash"], ts=now)

    def _dispatch(self, body: Dict[str, Any], *, now: int) -> None:
        cmd, p, k = body["command"], body["params"], self.kernel
        if cmd == "register":
            node = p["node"]
            if not isinstance(node, dict) or not set(node) <= _NODE_FIELDS \
                    or not {"node_id", "endpoint", "provenance",
                            "claimed_function"} <= set(node):
                self._refuse("bad_params", "node")
            try:
                k.register(Node(
                    node_id=node["node_id"], endpoint=node["endpoint"],
                    provenance=Provenance[node["provenance"]],
                    claimed_function=Function(node["claimed_function"]),
                    licence_ref=node.get("licence_ref"), via=node.get("via"),
                    data_classes=tuple(node.get("data_classes", ())),
                    personal_data=bool(node.get("personal_data", False)),
                    gdpr_basis=node.get("gdpr_basis"),
                    attested=bool(node.get("attested", False)),
                    observed_function=(Function(node["observed_function"])
                                       if node.get("observed_function") else None),
                ), now=now)
            except (KeyError, ValueError, TypeError) as exc:
                self._refuse("bad_params", str(exc))
            if node.get("identity"):
                ident = node["identity"]
                if not isinstance(ident, dict) or set(ident) != {
                        "public_key", "valid_until"}:
                    self._refuse("bad_params", "identity")
                k.register_identity(node["node_id"], ident, now=now)
        elif cmd == "admit":
            try:
                function = Function(p["function"])
            except ValueError:
                self._refuse("bad_params", "function")
            k.admit(p["node_id"], function, int(p["depth"]), now=now)
        elif cmd == "quarantine":
            k.quarantine(p["node_id"], body["reason"], now=now)
        elif cmd == "revoke":
            k.revoke(p["node_id"], body["reason"], now=now)
        elif cmd == "record_anomaly":
            k.record_anomaly(p["node_id"], p["anomaly_reason"], now=now)
        elif cmd == "release_self":
            rec = p["new_record"]
            if not isinstance(rec, dict) or set(rec) != {
                    "system_id", "version", "body_schema", "policy_hash"}:
                self._refuse("bad_params", "new_record")
            k.release_self(SelfRecord(**rec), p["root_signature"], now=now)
        elif cmd == "governance_approve":
            k.governance_approve(p["delta_id"], p["root_signature"], now=now)
        elif cmd == "observe_function":
            try:
                observed = Function(p["observed_function"])
            except ValueError:
                self._refuse("bad_params", "observed_function")
            if not isinstance(p["evidence"], dict):
                self._refuse("bad_params", "evidence")
            k.observe_function(p["node_id"], observed, p["evidence"], now=now)
        elif cmd == "rotate_node_key":
            ident = k.node_identities.get(p["node_id"])
            if ident is None:
                self._refuse("no_identity")
            signed = envelope("node_key_rotation", self.instance_nonce,
                              p["node_id"],
                              {"node_id": p["node_id"],
                               "new_public_key": p["new_public_key"],
                               "key_epoch": ident["key_epoch"] + 1})
            if not Ed25519Root(bytes.fromhex(ident["public_key"])).verify(
                    signed, p["old_signature"]):
                self._refuse("bad_old_signature")
            k.rotate_node_key(p["node_id"], p["new_public_key"], now=now)
        elif cmd == "renew_capability":
            if "depth" in p:
                self._refuse("bad_params", "depth")
            k.renew_capability(p["node_id"], now=now)
        elif cmd == "checkpoint":
            self._checkpoint(p, now=now)
        elif cmd == "rotate_instance_key":
            self._rotate_instance_key(p, now=now)
        elif cmd == "revoke_instance_cert":
            self._revoke_instance_cert(p, now=now)
        elif cmd == "resume_after_halt":
            if not body["reason"]:
                self._refuse("reason_required")
            k.resume_after_halt(body["reason"], now=now)

    def _checkpoint(self, params, *, now):
        # signing_key_ref names a test key held by the caller-registered
        # checkpoint signer; production custody is F4-C/F5.
        signer = getattr(self, "checkpoint_signer", None)
        if signer is None or params["signing_key_ref"] != "instance-test":
            self._refuse("no_checkpoint_signer")
        entries = self.kernel.ledger.entries()
        body = {"format": "sik-ledger-checkpoint/1",
                "instance_nonce": self.instance_nonce,
                "ledger_seq": len(entries) - 1,
                "ledger_head": entries[-1]["entry_hash"], "ts": now}
        from sik.crypto import ed25519_sign
        signed = envelope("ledger_checkpoint", self.instance_nonce,
                          str(body["ledger_seq"]), body)
        record = {**body, "signature": ed25519_sign(signer, signed)}
        import json as _json
        import os as _os
        path = self.home / "checkpoint.json"
        tmp = self.home / ".checkpoint.json.tmp"
        tmp.write_text(_json.dumps(record, sort_keys=True), encoding="utf-8")
        _os.chmod(tmp, 0o600)
        _os.rename(tmp, path)


    # F4-C certificate commands (founder_public_key set by caller)
    def _rotate_instance_key(self, params, *, now):
        from sik.persistence import (
            _current_cert, _load_certs, store_instance_cert,
            verify_instance_cert, RestoreError)
        founder_pub = getattr(self, "founder_public_key", None)
        profile = getattr(self, "profile_sha256", None)
        if founder_pub is None or profile is None:
            self._refuse("no_founder_key")
        certs = _load_certs(self.home)
        if not certs:
            self._refuse("no_certificate")
        current = certs[-1]
        new_cert = params["new_cert"]
        try:
            verify_instance_cert(new_cert, founder_public_key=founder_pub,
                                 instance_nonce=self.instance_nonce,
                                 profile_sha256=profile, now=now)
        except RestoreError as exc:
            self._refuse("bad_new_cert", str(exc))
        if new_cert["key_epoch"] != current["key_epoch"] + 1:
            self._refuse("bad_epoch")
        signed = envelope("instance_key_rotation", self.instance_nonce,
                          str(new_cert["key_epoch"]),
                          {"new_public_key": new_cert["public_key"],
                           "key_epoch": new_cert["key_epoch"]})
        if not Ed25519Root(bytes.fromhex(current["public_key"])).verify(
                signed, params["old_signature"]):
            self._refuse("bad_old_signature")
        store_instance_cert(self.home, new_cert)
        self.kernel._log("instance_key_rotated",
                         {"key_epoch": new_cert["key_epoch"],
                          "public_key": new_cert["public_key"]}, now)

    def _revoke_instance_cert(self, params, *, now):
        import json as _json
        from sik.persistence import _atomic_write, _load_certs
        certs = _load_certs(self.home)
        if not any(c["key_epoch"] == params["key_epoch"] for c in certs):
            self._refuse("no_certificate")
        _atomic_write(self.home / f"instance-cert-revoked-{params['key_epoch']}.json",
                      _json.dumps({"key_epoch": params["key_epoch"],
                                   "revoked_at": now}, sort_keys=True).encode())
        self.kernel._log("instance_cert_revoked",
                         {"key_epoch": params["key_epoch"]}, now)
