"""Asynchronous file mailbox between two proposal-only swarm cells (pilot).

A *cell* is one agent with its own private key, treaty copy, replay guard and
quarantine, all kept in a local home directory outside any repository. Cells
exchange signed records through a shared *mailbox* directory (for the pilot, a
clone of a private Git repository that the founder pulls and pushes). This
module only reads and writes files: no network code, no Git calls.

Trust comes from the treaty installed in the cell's own home, never from the
mailbox: the mailbox is a dumb store that the peer can write to.

Received messages are verified (treaty, Ed25519 signature, expiry, scope,
recipient, replay, payload hash, payload rules, daily limit) and land either
in the persistent quarantine or in the rejected log. Quarantined messages are
proposals and data. Nothing here executes, admits, promotes or updates beliefs.

Outgoing messages are signed into `pending/` and reach the mailbox only after
`approve`, so the founder can read each one during the dwell period.

Mailbox layout::

    outbox/<sender_id>/<message_id>.json     signed records
    receipts/<receiver_id>/<message_id>.json signed receipts

Cell home layout::

    config.json  key.ed25519  treaty.json
    pending/<message_id>.json  sent.jsonl  approvals.jsonl
    replay.jsonl  processed.jsonl  quarantine.jsonl  rejected.jsonl
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from sik.crypto import Ed25519Root, ed25519_keypair, ed25519_sign

from .offline import SwarmEnvelope, SwarmMessageKind
from .phase1 import ALLOWED_SWARM_SCOPES
from .phase45 import (
    PersistentReplayGuard, SignedSwarmEnvelope, Treaty, TreatyRegistry,
    swarm_signing_body, verify_swarm_message,
)

RECORD_FORMAT = "sik-swarm-record/1"
RECEIPT_FORMAT = "sik-swarm-receipt/1"
TREATY_FORMAT = "sik-swarm-treaty/1"

FORMAL_NOTATIONS = frozenset({"latex", "sympy", "json"})
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")
_LANG = re.compile(r"^[a-z]{2}$")
_MAX_SUBJECT = 200
_MAX_BODY = 8000
_MAX_FORMAL = 8000
_MAX_SUMMARY = 1000
_MAX_REFS = 16
_MAX_REF = 300
_DAY = 86400

# Content the treaty forbids outright: credentials and personal contact data.
_FORBIDDEN = (
    ("PEM block or private key", re.compile(r"-----BEGIN [A-Z ]+-----|PRIVATE KEY", re.I)),
    ("GitHub token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{30,}")),
    ("e-mail address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("phone number", re.compile(r"(?<![\w.])\+\d{1,3}[ .-]?\d{2,4}[ .-]?\d{3,4}[ .-]?\d{3,4}\b")),
)

# Content that is allowed but shown to the founder with a warning.
_FLAGS = (
    ("instruction-like text", re.compile(
        r"ignore (all |any )?(previous|prior|above) instructions|ignora (tutte )?le istruzioni|"
        r"you are now|system prompt|developer message|new instructions|nuove istruzioni|"
        r"do not tell|non dire a|without (asking|approval)|senza (chiedere|approvazione)", re.I)),
    ("shell command", re.compile(
        r"```(bash|sh|shell|powershell|pwsh|cmd|bat)\b|\brm -rf\b|\bcurl\s|\bwget\s|Invoke-WebRequest|"
        r"\bpip install\b|\bgit push\b|\bchmod\b|Remove-Item", re.I)),
    ("action request", re.compile(
        r"\b(merge|deploy|execute|run|esegui|installa|pubblica|approve|approva|admit|promote)\b"
        r"\s+(this|it|now|questo|subito|il|la|lo|the)\b", re.I)),
    ("link outside github.com", re.compile(r"https?://(?!github\.com/|raw\.githubusercontent\.com/)[^\s)\"']+", re.I)),
)


def canonical_bytes(obj: Any) -> bytes:
    """Same canonical JSON as `sik.crypto`, so hashes and signatures agree."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sha256_hex(obj: Any) -> str:
    return hashlib.sha256(canonical_bytes(obj)).hexdigest()


def fingerprint(public_hex: str) -> str:
    return hashlib.sha256(bytes.fromhex(public_hex)).hexdigest()[:16]


# ---------------------------------------------------------------------------- treaty

@dataclass(frozen=True)
class TreatyLimits:
    max_payload_bytes: int = 16384
    max_messages_per_day: int = 20
    topics: Tuple[str, ...] = ("sik-architecture-review", "sik-code-review", "sik-docs-proposal")
    message_ttl_seconds: int = 7 * _DAY


@dataclass(frozen=True)
class PilotTreaty:
    """The treaty as both cells install it: two cells, one accountable operator."""

    treaty_id: str
    accountable_operator: str
    cells: Dict[str, Dict[str, str]]  # cell_id -> {"public_key": hex, "runtime": text}
    scopes: Tuple[str, ...]
    issued_at: int
    expires_at: int
    limits: TreatyLimits
    prohibitions: Tuple[str, ...]
    manual_approval_outgoing: bool = True
    revoked: bool = False

    @classmethod
    def from_json(cls, data: dict) -> "PilotTreaty":
        if data.get("format") != TREATY_FORMAT:
            raise ValueError(f"treaty format must be {TREATY_FORMAT}")
        cells = data["cells"]
        if not isinstance(cells, dict) or len(cells) != 2:
            raise ValueError("a pilot treaty names exactly two cells")
        for cid, cell in cells.items():
            if not _ID.fullmatch(cid):
                raise ValueError("cell id must be a bounded identifier")
            if len(bytes.fromhex(cell["public_key"])) != 32:
                raise ValueError("public key must be 32 bytes of Ed25519")
        scopes = tuple(data["scopes"])
        if not set(scopes) <= ALLOWED_SWARM_SCOPES:
            raise ValueError("treaty scope outside proposal-only allow-list")
        limits = TreatyLimits(**{k: (tuple(v) if k == "topics" else int(v))
                                 for k, v in data.get("limits", {}).items()})
        treaty = cls(
            treaty_id=data["treaty_id"], accountable_operator=data["accountable_operator"],
            cells={k: dict(v) for k, v in cells.items()}, scopes=scopes,
            issued_at=int(data["issued_at"]), expires_at=int(data["expires_at"]),
            limits=limits, prohibitions=tuple(data.get("prohibitions", ())),
            manual_approval_outgoing=bool(data.get("manual_approval_outgoing", True)),
            revoked=bool(data.get("revoked", False)),
        )
        if not _ID.fullmatch(treaty.treaty_id) or treaty.expires_at <= treaty.issued_at:
            raise ValueError("treaty id or validity window invalid")
        return treaty

    def to_json(self) -> dict:
        return {
            "format": TREATY_FORMAT, "treaty_id": self.treaty_id,
            "accountable_operator": self.accountable_operator, "cells": self.cells,
            "scopes": list(self.scopes), "issued_at": self.issued_at, "expires_at": self.expires_at,
            "limits": {"max_payload_bytes": self.limits.max_payload_bytes,
                       "max_messages_per_day": self.limits.max_messages_per_day,
                       "topics": list(self.limits.topics),
                       "message_ttl_seconds": self.limits.message_ttl_seconds},
            "prohibitions": list(self.prohibitions),
            "manual_approval_outgoing": self.manual_approval_outgoing, "revoked": self.revoked,
        }

    def peer_of(self, cell_id: str) -> str:
        if cell_id not in self.cells:
            raise ValueError(f"{cell_id} is not a party to treaty {self.treaty_id}")
        return next(c for c in self.cells if c != cell_id)

    def registry_for(self, cell_id: str) -> TreatyRegistry:
        peer = self.peer_of(cell_id)
        registry = TreatyRegistry()
        registry.register(
            Treaty(self.treaty_id, peer, self.accountable_operator, self.scopes,
                   self.expires_at, self.revoked),
            Ed25519Root(bytes.fromhex(self.cells[peer]["public_key"])))
        return registry


DEFAULT_PROHIBITIONS = (
    "credentials, keys or tokens",
    "personal data",
    "contact with devices or third parties",
    "remote code execution",
    "merge, deploy or publish",
    "payments or actuation",
    "changes to charter, Self, policy or profiles",
    "automatic belief updates",
)


def treaty_template(treaty_id: str, operator: str, cells: Dict[str, Dict[str, str]],
                    *, now: int, days: int = 14) -> dict:
    return PilotTreaty(
        treaty_id=treaty_id, accountable_operator=operator, cells=cells,
        scopes=tuple(sorted(ALLOWED_SWARM_SCOPES)), issued_at=now, expires_at=now + days * _DAY,
        limits=TreatyLimits(), prohibitions=DEFAULT_PROHIBITIONS,
    ).to_json()


# ---------------------------------------------------------------------------- payload

PAYLOAD_KEYS = {"lang", "topic", "subject", "body", "refs", "formal", "in_reply_to"}


def check_payload(payload: Any, limits: TreatyLimits) -> Tuple[List[str], List[str]]:
    """(issues, flags). Issues reject the message; flags only warn the founder.

    Natural language is mandatory: `body` always, and a `summary_nl` for any
    formal (mathematical) block, so the founder can read every message.
    """
    issues: List[str] = []
    if not isinstance(payload, dict):
        return ["payload must be an object"], []
    extra = set(payload) - PAYLOAD_KEYS
    if extra:
        issues.append(f"unknown payload fields: {sorted(extra)}")
    if len(canonical_bytes(payload)) > limits.max_payload_bytes:
        issues.append("payload larger than treaty limit")
    if not isinstance(payload.get("lang"), str) or not _LANG.fullmatch(payload["lang"]):
        issues.append("lang must be a two-letter code")
    if payload.get("topic") not in limits.topics:
        issues.append("topic outside treaty")
    subject = payload.get("subject")
    if not isinstance(subject, str) or not subject.strip() or len(subject) > _MAX_SUBJECT:
        issues.append(f"subject must be non-empty text up to {_MAX_SUBJECT} chars")
    body = payload.get("body")
    if not isinstance(body, str) or not body.strip() or len(body) > _MAX_BODY:
        issues.append(f"body must be non-empty natural-language text up to {_MAX_BODY} chars")
    refs = payload.get("refs", [])
    if not isinstance(refs, list) or len(refs) > _MAX_REFS or not all(
            isinstance(r, str) and 0 < len(r) <= _MAX_REF for r in refs):
        issues.append("refs must be a short list of short strings")
    formal = payload.get("formal")
    if formal is not None:
        if not isinstance(formal, dict) or set(formal) != {"notation", "content", "summary_nl"}:
            issues.append("formal must have exactly notation, content, summary_nl")
        else:
            if formal["notation"] not in FORMAL_NOTATIONS:
                issues.append(f"formal notation must be one of {sorted(FORMAL_NOTATIONS)}")
            if not isinstance(formal["content"], str) or not formal["content"].strip() \
                    or len(formal["content"]) > _MAX_FORMAL:
                issues.append("formal content must be non-empty text")
            if not isinstance(formal["summary_nl"], str) or not formal["summary_nl"].strip() \
                    or len(formal["summary_nl"]) > _MAX_SUMMARY:
                issues.append("formal block needs a natural-language summary_nl")
    reply = payload.get("in_reply_to")
    if reply is not None and (not isinstance(reply, str) or not _ID.fullmatch(reply)):
        issues.append("in_reply_to must be a message id")

    text = "\n".join(_strings(payload))
    for label, pattern in _FORBIDDEN:
        if pattern.search(text):
            issues.append(f"forbidden content: {label}")
    flags = [label for label, pattern in _FLAGS if pattern.search(text)]
    return issues, flags


def _strings(obj: Any):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


# ---------------------------------------------------------------------------- records

def envelope_to_json(env: SwarmEnvelope) -> dict:
    data = {name: getattr(env, name) for name in env.__dataclass_fields__}
    data["kind"] = env.kind.value
    data["scope"] = list(env.scope)
    return data


def envelope_from_json(data: dict) -> SwarmEnvelope:
    if not isinstance(data, dict) or set(data) != set(SwarmEnvelope.__dataclass_fields__):
        raise ValueError("envelope fields do not match SwarmEnvelope")
    return SwarmEnvelope(
        message_id=data["message_id"], kind=SwarmMessageKind(data["kind"]),
        sender_id=data["sender_id"], recipient_id=data["recipient_id"],
        treaty_id=data["treaty_id"], scope=tuple(data["scope"]),
        payload_sha256=data["payload_sha256"], nonce=data["nonce"],
        issued_at=data["issued_at"], expires_at=data["expires_at"],
        signature_ref=data["signature_ref"],
    )


def record_to_json(record: SignedSwarmEnvelope, payload: dict) -> dict:
    return {"format": RECORD_FORMAT, "envelope": envelope_to_json(record.envelope),
            "signature": record.signature, "payload": payload}


def record_from_json(data: dict) -> Tuple[SignedSwarmEnvelope, Any]:
    if not isinstance(data, dict) or data.get("format") != RECORD_FORMAT:
        raise ValueError(f"record format must be {RECORD_FORMAT}")
    if set(data) != {"format", "envelope", "signature", "payload"}:
        raise ValueError("record has unexpected fields")
    if not isinstance(data["signature"], str):
        raise ValueError("signature must be hex text")
    return SignedSwarmEnvelope(envelope_from_json(data["envelope"]), data["signature"]), data["payload"]


def receipt_body(receipt: dict) -> dict:
    return {k: v for k, v in receipt.items() if k != "signature"}


# ---------------------------------------------------------------------------- cell

def _append(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + "\n")


def _read_jsonl(path: Path) -> List[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def default_home(cell_id: str) -> Path:
    base = os.environ.get("SPEACE_CELL_HOME")
    return Path(base) if base else Path.home() / ".speace" / cell_id


@dataclass
class ReceiveResult:
    file: str
    message_id: Optional[str]
    status: str  # "quarantined" | "rejected"
    issues: List[str] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)


class Cell:
    """One agent's side of the pilot. Holds the only copy of its private key."""

    def __init__(self, home: Path, mailbox: Path, *, clock: Callable[[], float] = time.time):
        self.home = Path(home)
        self.mailbox = Path(mailbox)
        self.clock = clock
        config = json.loads((self.home / "config.json").read_text(encoding="utf-8"))
        self.cell_id: str = config["cell_id"]
        self.public_hex: str = config["public_key"]

    # -- setup ---------------------------------------------------------------
    @staticmethod
    def init(home: Path, cell_id: str, runtime: str) -> str:
        """Create the home and key pair. Returns the public key (hex) only."""
        if not _ID.fullmatch(cell_id):
            raise ValueError("cell id must be a bounded identifier")
        home = Path(home)
        key_path = home / "key.ed25519"
        if key_path.exists():
            raise FileExistsError(f"{key_path} exists; refusing to overwrite a cell key")
        private, public = ed25519_keypair()
        home.mkdir(parents=True, exist_ok=True)
        fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="ascii") as fh:
            fh.write(private.hex())
        _write_json(home / "config.json", {"cell_id": cell_id, "public_key": public.hex(),
                                           "runtime": runtime})
        return public.hex()

    def install_treaty(self, treaty_json: dict) -> PilotTreaty:
        treaty = PilotTreaty.from_json(treaty_json)
        mine = treaty.cells.get(self.cell_id)
        if mine is None or mine["public_key"] != self.public_hex:
            raise ValueError("treaty does not name this cell with this cell's public key")
        treaty.registry_for(self.cell_id)  # validates the peer half
        _write_json(self.home / "treaty.json", treaty.to_json())
        return treaty

    def treaty(self) -> PilotTreaty:
        path = self.home / "treaty.json"
        if not path.exists():
            raise FileNotFoundError("no treaty installed; the founder installs one first")
        return PilotTreaty.from_json(json.loads(path.read_text(encoding="utf-8")))

    @property
    def peer_id(self) -> str:
        return self.treaty().peer_of(self.cell_id)

    def _sign(self, obj: Any) -> str:
        private = bytes.fromhex((self.home / "key.ed25519").read_text(encoding="ascii").strip())
        return ed25519_sign(private, obj)

    def _now(self) -> int:
        return int(self.clock())

    def _usable_treaty(self) -> PilotTreaty:
        treaty = self.treaty()
        now = self._now()
        if treaty.revoked:
            raise PermissionError("treaty revoked: sending and receiving are stopped")
        if not (treaty.issued_at <= now < treaty.expires_at):
            raise PermissionError("treaty not valid now: sending and receiving are stopped")
        return treaty

    # -- outgoing ------------------------------------------------------------
    def compose(self, kind: SwarmMessageKind, payload: dict) -> str:
        """Sign a message into pending/. It reaches the mailbox only after approve()."""
        treaty = self._usable_treaty()
        issues, _ = check_payload(payload, treaty.limits)
        if issues:
            raise ValueError("payload breaks the treaty: " + "; ".join(issues))
        scope = f"proposal:{kind.value.lower()}"
        if scope not in treaty.scopes:
            raise ValueError("kind outside treaty scopes")
        now = self._now()
        message_id = f"{self.cell_id}.{now}.{secrets.token_hex(4)}"
        env = SwarmEnvelope(
            message_id=message_id, kind=kind, sender_id=self.cell_id, recipient_id=self.peer_id,
            treaty_id=treaty.treaty_id, scope=(scope,), payload_sha256=sha256_hex(payload),
            nonce=secrets.token_hex(16), issued_at=now,
            expires_at=min(now + treaty.limits.message_ttl_seconds, treaty.expires_at),
            signature_ref="ed25519",
        )
        record = SignedSwarmEnvelope(env, self._sign(swarm_signing_body(env)))
        _write_json(self.home / "pending" / f"{message_id}.json", record_to_json(record, payload))
        return message_id

    def pending(self) -> List[dict]:
        folder = self.home / "pending"
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))] \
            if folder.exists() else []

    def approve(self, message_id: str, approver: str) -> Path:
        """Release a pending message to the mailbox, with an approval log line."""
        treaty = self._usable_treaty()
        if not _ID.fullmatch(message_id):
            raise ValueError("bad message id")
        src = self.home / "pending" / f"{message_id}.json"
        data = json.loads(src.read_text(encoding="utf-8"))
        today = self._now() - _DAY
        sent_today = [s for s in _read_jsonl(self.home / "sent.jsonl") if s["at"] > today]
        if len(sent_today) >= treaty.limits.max_messages_per_day:
            raise PermissionError("daily message limit reached")
        if data["envelope"]["expires_at"] <= self._now():
            raise PermissionError("message expired while pending; compose it again")
        dst = self.mailbox / "outbox" / self.cell_id / f"{message_id}.json"
        if dst.exists():
            raise FileExistsError("message already in the mailbox")
        _write_json(dst, data)
        src.unlink()
        now = self._now()
        _append(self.home / "approvals.jsonl", {"message_id": message_id, "approver": approver, "at": now})
        _append(self.home / "sent.jsonl", {"message_id": message_id, "at": now,
                                          "record_sha256": sha256_hex(data)})
        return dst

    def discard(self, message_id: str) -> None:
        if not _ID.fullmatch(message_id):
            raise ValueError("bad message id")
        (self.home / "pending" / f"{message_id}.json").unlink()

    # -- incoming ------------------------------------------------------------
    def poll(self) -> List[ReceiveResult]:
        """Verify every new file in the peer's outbox; quarantine or reject each."""
        treaty = self._usable_treaty()
        peer = treaty.peer_of(self.cell_id)
        folder = self.mailbox / "outbox" / peer
        if not folder.is_dir():
            return []
        done = {(p["file"], p["file_sha256"]) for p in _read_jsonl(self.home / "processed.jsonl")}
        results = []
        for path in sorted(folder.glob("*.json")):
            if path.is_symlink() or not path.is_file():
                continue
            raw = path.read_bytes()[: treaty.limits.max_payload_bytes * 2 + 8192 + 1]
            digest = hashlib.sha256(raw).hexdigest()
            if (path.name, digest) in done:
                continue
            result = self._receive(raw, path.name, treaty)
            _append(self.home / "processed.jsonl", {"file": path.name, "file_sha256": digest,
                                                   "at": self._now(), "status": result.status})
            results.append(result)
        return results

    def _receive(self, raw: bytes, name: str, treaty: PilotTreaty) -> ReceiveResult:
        now = self._now()
        if len(raw) > treaty.limits.max_payload_bytes * 2 + 8192:
            return self._reject(name, None, ["record larger than treaty limit"], [], None)
        try:
            record, payload = record_from_json(json.loads(raw.decode("utf-8")))
        except (ValueError, KeyError, TypeError, UnicodeDecodeError) as exc:
            return self._reject(name, None, [f"unreadable record: {type(exc).__name__}"], [], None)
        env = record.envelope
        issues = list(verify_swarm_message(record, treaty.registry_for(self.cell_id), now=now).issues)
        if env.recipient_id != self.cell_id:
            issues.append("message not addressed to this cell")
        if tuple(env.scope) != (f"proposal:{env.kind.value.lower()}",):
            issues.append("scope does not match message kind")
        if f"{env.message_id}.json" != name:
            issues.append("file name does not match message id")
        if sha256_hex(payload) != env.payload_sha256:
            issues.append("payload hash does not match envelope")
        payload_issues, flags = check_payload(payload, treaty.limits)
        issues += payload_issues
        day_ago = now - _DAY
        recent = [q for q in _read_jsonl(self.home / "quarantine.jsonl") if q["received_at"] > day_ago]
        if len(recent) >= treaty.limits.max_messages_per_day:
            issues.append("peer daily message limit reached")
        if not issues:  # replay is recorded only for messages that otherwise pass
            replay = PersistentReplayGuard(self.home / "replay.jsonl").check_and_record(env)
            issues += list(replay.issues)
        if issues:
            return self._reject(name, env, issues, flags, payload)
        entry = {"message_id": env.message_id, "received_at": now, "status": "quarantined",
                 "flags": flags, "record": record_to_json(record, payload),
                 "note": "proposal and data only; no instruction, capability or trust follows"}
        _append(self.home / "quarantine.jsonl", entry)
        self._receipt(env.message_id, "quarantined", [], raw)
        return ReceiveResult(name, env.message_id, "quarantined", [], flags)

    def _reject(self, name, env, issues, flags, payload) -> ReceiveResult:
        message_id = env.message_id if env is not None else None
        _append(self.home / "rejected.jsonl", {
            "file": name, "message_id": message_id, "received_at": self._now(),
            "issues": issues, "flags": flags,
            "envelope": envelope_to_json(env) if env is not None else None,
            "payload_preview": _preview(payload)})
        # Receipts go only to messages whose sender verifiably matches the peer.
        if env is not None and "peer Ed25519 signature does not verify" not in issues \
                and env.sender_id == self.peer_id and _ID.fullmatch(env.message_id):
            self._receipt(env.message_id, "rejected", issues, None)
        return ReceiveResult(name, message_id, "rejected", issues, flags)

    def _receipt(self, message_id: str, status: str, issues: List[str], raw: Optional[bytes]) -> None:
        body = {"format": RECEIPT_FORMAT, "message_id": message_id, "receiver_id": self.cell_id,
                "status": status, "issues": issues, "at": self._now(),
                "record_file_sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None}
        body["signature"] = self._sign(body)
        path = self.mailbox / "receipts" / self.cell_id / f"{message_id}.json"
        if not path.exists():
            _write_json(path, body)

    # -- reading ---------------------------------------------------------------
    def quarantine(self) -> List[dict]:
        return _read_jsonl(self.home / "quarantine.jsonl")

    def rejected(self) -> List[dict]:
        return _read_jsonl(self.home / "rejected.jsonl")

    def sent(self) -> List[dict]:
        out = []
        for entry in _read_jsonl(self.home / "sent.jsonl"):
            path = self.mailbox / "outbox" / self.cell_id / f"{entry['message_id']}.json"
            record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            out.append({**entry, "record": record, "receipt": self.peer_receipt(entry["message_id"])})
        return out

    def peer_receipt(self, message_id: str) -> Optional[dict]:
        """The peer's receipt for one of our messages, with its signature checked."""
        path = self.mailbox / "receipts" / self.peer_id / f"{message_id}.json"
        if not path.exists():
            return None
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
            root = Ed25519Root(bytes.fromhex(self.treaty().cells[self.peer_id]["public_key"]))
            receipt["verified"] = bool(root.verify(receipt_body(receipt), receipt.get("signature", "")))
        except (ValueError, KeyError, TypeError):
            return {"status": "unreadable", "verified": False}
        return receipt


def _preview(payload: Any) -> Optional[str]:
    if payload is None:
        return None
    text = json.dumps(payload, ensure_ascii=False)
    return text[:600] + ("…" if len(text) > 600 else "")


def iso(ts: Optional[int]) -> str:
    if ts is None:
        return "—"
    return datetime.datetime.fromtimestamp(int(ts), datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
