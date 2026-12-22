"""SIK-ACHAN F2-A: framing, schemas and typed errors for the agent channel.

Slice F2-A only (decisions D-F2-1-D-F2-5, accepted 2026-12-19): the wire
contract between an agent process and its own ``AgentHandle``. This module
opens no socket, verifies no signature and dispatches nothing; handshake,
sessions and dispatch are slices F2-B/F2-C, persistence F3, founder admin
F4, real registration F5. Implemented locally, not yet published.
"""

from __future__ import annotations

import json
from typing import Any, Dict
from urllib.parse import urlsplit

MAX_FRAME_BYTES = 65_536
MAX_AGENT_PAYLOAD_BYTES = 8_192
REQUEST_WINDOW_SECONDS = 120
SESSION_TTL_SECONDS = 900
HELLO_FORMAT = "sik-agent-hello/1"
REQUEST_FORMAT = "sik-agent-request/1"
AGENT_METHODS = frozenset(
    {"guide", "view_map", "propose", "suggest_catalog", "request_promotion"}
)

_ERROR_CODES = frozenset(
    {
        "unauthenticated",
        "session_expired",
        "method_not_allowed",
        "schema",
        "capability_refused",
        "rate_limited",
        "halted",
        "replay",
        "frame_too_large",
    }
)


class ChannelError(Exception):
    """Typed channel refusal; ``code`` is safe to return to the client."""

    def __init__(self, code: str, detail: str = "") -> None:
        if code not in _ERROR_CODES:
            raise ValueError(f"unknown channel error code: {code}")
        super().__init__(detail or code)
        self.code = code
        self.detail = detail


def canonical_bytes(obj: Any) -> bytes:
    """Canonical JSON bytes used for frames and, from F2-B, signatures."""
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")


def encode_frame(obj: Dict[str, Any]) -> bytes:
    """Length-prefixed frame: 4-byte big-endian length + canonical JSON."""
    body = canonical_bytes(obj)
    if len(body) > MAX_FRAME_BYTES:
        raise ChannelError("frame_too_large", f"frame above {MAX_FRAME_BYTES} bytes")
    return len(body).to_bytes(4, "big") + body


class FrameDecoder:
    """Incremental decoder; feed bytes, get complete frame objects."""

    def __init__(self) -> None:
        self._buffer = bytearray()

    def feed(self, data: bytes) -> list:
        self._buffer.extend(data)
        frames = []
        while len(self._buffer) >= 4:
            length = int.from_bytes(self._buffer[:4], "big")
            if length > MAX_FRAME_BYTES:
                raise ChannelError(
                    "frame_too_large", f"frame above {MAX_FRAME_BYTES} bytes"
                )
            if len(self._buffer) < 4 + length:
                break
            body = bytes(self._buffer[4 : 4 + length])
            del self._buffer[: 4 + length]
            frames.append(_decode_body(body))
        return frames


def _decode_body(body: bytes) -> Dict[str, Any]:
    try:
        obj = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ChannelError("schema", "frame body is not UTF-8 JSON") from None
    if not isinstance(obj, dict):
        raise ChannelError("schema", "frame body must be a JSON object")
    if canonical_bytes(obj) != body:
        raise ChannelError("schema", "frame body is not canonical JSON")
    return obj


def _check_fields(obj: Dict[str, Any], required: set, optional: set = frozenset()) -> None:
    keys = set(obj)
    if keys - required - set(optional):
        raise ChannelError("schema", f"unexpected fields: {sorted(keys - required - set(optional))}")
    if required - keys:
        raise ChannelError("schema", f"missing fields: {sorted(required - keys)}")


def _check_str(value: Any, name: str, max_len: int = 128) -> str:
    if not isinstance(value, str) or not value or len(value) > max_len:
        raise ChannelError("schema", f"{name} must be a string of 1-{max_len} chars")
    return value


def _check_int(value: Any, name: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ChannelError("schema", f"{name} must be an integer >= {minimum}")
    return value


def _check_bounded(value: Any, name: str) -> Any:
    if len(canonical_bytes(value)) > MAX_AGENT_PAYLOAD_BYTES:
        raise ChannelError(
            "schema", f"{name} above {MAX_AGENT_PAYLOAD_BYTES} bytes"
        )
    return value


def validate_hello(obj: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a ``sik-agent-hello/1`` object; no session is created."""
    _check_fields(obj, {"format", "node_id", "key_epoch", "client_nonce", "requested_methods"})
    if obj["format"] != HELLO_FORMAT:
        raise ChannelError("schema", f"format must be {HELLO_FORMAT}")
    _check_str(obj["node_id"], "node_id")
    _check_int(obj["key_epoch"], "key_epoch")
    nonce = _check_str(obj["client_nonce"], "client_nonce", 64)
    if len(nonce) != 64 or any(c not in "0123456789abcdef" for c in nonce):
        raise ChannelError("schema", "client_nonce must be 32 bytes hex")
    methods = obj["requested_methods"]
    if (
        not isinstance(methods, list)
        or not methods
        or len(set(methods)) != len(methods)
        or not set(methods) <= AGENT_METHODS
    ):
        raise ChannelError("method_not_allowed", "requested_methods outside agent surface")
    return obj


def _validate_params(method: str, params: Any) -> Dict[str, Any]:
    if not isinstance(params, dict):
        raise ChannelError("schema", "params must be an object")
    if method in ("guide", "view_map"):
        _check_fields(params, set())
    elif method == "propose":
        _check_fields(params, {"proposal"})
        _check_bounded(params["proposal"], "proposal")
    elif method == "suggest_catalog":
        _check_fields(params, {"endpoint", "licence_url"})
        for name in ("endpoint", "licence_url"):
            url = _check_str(params[name], name, 512)
            parts = urlsplit(url)
            if parts.scheme != "https" or parts.username or parts.password:
                raise ChannelError("schema", f"{name} must be plain https without credentials")
    elif method == "request_promotion":
        _check_fields(params, {"node_id", "function", "depth", "evidence"})
        _check_str(params["node_id"], "node_id")
        _check_str(params["function"], "function", 64)
        _check_int(params["depth"], "depth")
        _check_bounded(params["evidence"], "evidence")
    return params


def validate_request(obj: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a ``sik-agent-request/1`` object; signature checked in F2-B."""
    _check_fields(
        obj,
        {
            "format",
            "session_id",
            "node_id",
            "seq",
            "request_id",
            "issued_at",
            "expires_at",
            "method",
            "params",
            "signature",
        },
        {"capability_id"},
    )
    if obj["format"] != REQUEST_FORMAT:
        raise ChannelError("schema", f"format must be {REQUEST_FORMAT}")
    _check_str(obj["session_id"], "session_id")
    _check_str(obj["node_id"], "node_id")
    _check_int(obj["seq"], "seq", 1)
    _check_str(obj["request_id"], "request_id")
    issued = _check_int(obj["issued_at"], "issued_at")
    expires = _check_int(obj["expires_at"], "expires_at")
    if expires <= issued or expires - issued > REQUEST_WINDOW_SECONDS:
        raise ChannelError("schema", "request validity window outside limits")
    method = obj["method"]
    if method not in AGENT_METHODS:
        raise ChannelError("method_not_allowed", "method outside agent surface")
    _validate_params(method, obj["params"])
    if method == "propose":
        if "capability_id" not in obj:
            raise ChannelError("capability_refused", "propose requires capability_id")
        _check_str(obj["capability_id"], "capability_id")
    elif "capability_id" in obj:
        raise ChannelError("schema", "capability_id only allowed for propose")
    _check_str(obj["signature"], "signature", 256)
    return obj


# --------------------------------------------------------------------- F2-B
# Handshake, signed session and anti-replay on an in-memory fixture.
# No dispatch (F2-C), no filesystem socket (F2-E), no persistence (F3).

import secrets
from dataclasses import dataclass, field

from sik.crypto import Ed25519Root, ed25519_sign, envelope

CHALLENGE_TTL_SECONDS = 120
SESSION_FORMAT = "sik-agent-session/1"
RECEIPT_FORMAT = "sik-agent-session-receipt/1"


@dataclass
class FixtureNode:
    """Declared test fixture (D-F2-2), not a production identity record."""

    node_id: str
    public_key: bytes
    key_epoch: int = 0
    status: str = "member"  # candidate | quarantine | member | revoked
    depth: int = 0
    function: str = "associative"
    capability_ids: tuple = ()


@dataclass
class _Session:
    session_id: str
    node_id: str
    key_epoch: int
    methods: tuple
    expires_at: int
    next_seq: int = 1
    seen_requests: dict = field(default_factory=dict)


# --------------------------------------------------------------------- F2-D
# Rate limits (D-F2-3) and a security log separate from the kernel ledger.
# In-memory windows only; persistence is F3, socket timeout is F2-E.

import hashlib as _hashlib

HANDSHAKE_LIMIT_PER_MINUTE = 10
REQUEST_LIMIT_PER_MINUTE = 60
SECURITY_LOG_MAX_EVENTS = 1000
SECURITY_LOG_SAMPLE_PER_WINDOW = 20


class RateLimiter:
    """Sliding-window limiter with injected clock."""

    def __init__(self, limit: int, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window = window_seconds
        self._hits: Dict[str, list] = {}

    def allow(self, key: str, now: int) -> bool:
        hits = [t for t in self._hits.get(key, []) if now - t < self.window]
        if len(hits) >= self.limit:
            self._hits[key] = hits
            return False
        hits.append(now)
        self._hits[key] = hits
        return True


class SecurityLog:
    """Hash-chained, sampled, capped; never payloads, signatures or keys."""

    def __init__(self, max_events: int = SECURITY_LOG_MAX_EVENTS,
                 sample_per_window: int = SECURITY_LOG_SAMPLE_PER_WINDOW) -> None:
        self.max_events = max_events
        self.sample_per_window = sample_per_window
        self.events: list = []
        self.aggregated: Dict[str, int] = {}
        self.dropped = 0
        self._window_counts: Dict[tuple, int] = {}

    def record(self, kind: str, code: str, now: int, node_id: str = "") -> None:
        window = now // 60
        key = (kind, code, window)
        count = self._window_counts.get(key, 0) + 1
        self._window_counts[key] = count
        if count > self.sample_per_window or len(self.events) >= self.max_events:
            self.aggregated[f"{kind}:{code}"] = self.aggregated.get(f"{kind}:{code}", 0) + 1
            self.dropped += 1
            return
        entry = {
            "seq": len(self.events), "ts": now, "kind": kind, "code": code,
            "node_id": node_id,
            "prev_hash": self.events[-1]["entry_hash"] if self.events else "0" * 64,
        }
        entry["entry_hash"] = _hashlib.sha256(canonical_bytes(entry)).hexdigest()
        self.events.append(entry)

    def verify_chain(self) -> bool:
        prev = "0" * 64
        for i, entry in enumerate(self.events):
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if entry["seq"] != i or entry["prev_hash"] != prev:
                return False
            if _hashlib.sha256(canonical_bytes(body)).hexdigest() != entry["entry_hash"]:
                return False
            prev = entry["entry_hash"]
        return True



class SessionServer:
    """F2-B session authority over a fixture registry; test keys only."""

    def __init__(
        self,
        nodes: Dict[str, FixtureNode],
        *,
        system_id: str,
        profile_sha256: str,
        ledger_head: str,
        kernel_instance_id: str,
        instance_private_key: bytes,
        halted: bool = False,
    ) -> None:
        self._nodes = nodes
        self.system_id = system_id
        self.profile_sha256 = profile_sha256
        self.ledger_head = ledger_head
        self.kernel_instance_id = kernel_instance_id
        self._instance_private_key = instance_private_key
        self.halted = halted
        self._pending: Dict[str, dict] = {}
        self._sessions: Dict[str, _Session] = {}
        self._used_nonces: set = set()
        self.security_log = SecurityLog()
        self._handshake_limiter = RateLimiter(HANDSHAKE_LIMIT_PER_MINUTE)
        self._request_limiter = RateLimiter(REQUEST_LIMIT_PER_MINUTE)

    def _admissible(self, node_id: str, key_epoch: int) -> FixtureNode:
        node = self._nodes.get(node_id)
        if (
            node is None
            or node.function != "associative"
            or node.status not in ("quarantine", "member")
            or node.depth < 0
            or node.key_epoch != key_epoch
        ):
            raise ChannelError("unauthenticated", "node not admissible for a session")
        return node

    def hello(self, obj: Dict[str, Any], *, channel_binding: str, now: int) -> dict:
        if self.halted:
            raise ChannelError("halted", "kernel halted")
        validate_hello(obj)
        if not self._handshake_limiter.allow(f"peer:{channel_binding}", now) or \
                not self._handshake_limiter.allow(f"node:{obj['node_id']}", now):
            self.security_log.record("handshake", "rate_limited", now, obj["node_id"])
            raise ChannelError("rate_limited", "handshake rate limit")
        try:
            self._admissible(obj["node_id"], obj["key_epoch"])
        except ChannelError as exc:
            self.security_log.record("handshake", exc.code, now, obj["node_id"])
            raise
        if any(s.node_id == obj["node_id"] and s.expires_at > now for s in self._sessions.values()):
            raise ChannelError("rate_limited", "one active session per node")
        session_id = secrets.token_hex(16)
        challenge = {
            "format": "sik-agent-challenge/1",
            "session_id": session_id,
            "server_nonce": secrets.token_hex(32),
            "kernel_instance_id": self.kernel_instance_id,
            "system_id": self.system_id,
            "profile_sha256": self.profile_sha256,
            "ledger_head": self.ledger_head,
            "expires_at": now + CHALLENGE_TTL_SECONDS,
        }
        self._pending[session_id] = {
            "challenge": challenge,
            "hello": dict(obj),
            "channel_binding": channel_binding,
        }
        return challenge

    def authenticate(self, obj: Dict[str, Any], *, now: int) -> dict:
        if self.halted:
            raise ChannelError("halted", "kernel halted")
        _check_fields(
            obj,
            {
                "format", "session_id", "node_id", "key_epoch", "client_nonce",
                "server_nonce", "kernel_instance_id", "profile_sha256",
                "ledger_head", "expires_at", "channel_binding", "signature",
            },
        )
        if obj["format"] != SESSION_FORMAT:
            raise ChannelError("schema", f"format must be {SESSION_FORMAT}")
        pending = self._pending.pop(obj["session_id"], None)
        if pending is None:
            raise ChannelError("replay", "unknown or already used challenge")
        challenge, hello = pending["challenge"], pending["hello"]
        expected = {
            "node_id": hello["node_id"],
            "key_epoch": hello["key_epoch"],
            "client_nonce": hello["client_nonce"],
            "server_nonce": challenge["server_nonce"],
            "kernel_instance_id": self.kernel_instance_id,
            "profile_sha256": self.profile_sha256,
            "ledger_head": self.ledger_head,
            "expires_at": challenge["expires_at"],
            "channel_binding": pending["channel_binding"],
        }
        if now > challenge["expires_at"]:
            raise ChannelError("session_expired", "challenge expired")
        if any(obj[k] != v for k, v in expected.items()):
            raise ChannelError("unauthenticated", "session body outside challenge context")
        if obj["server_nonce"] in self._used_nonces:
            raise ChannelError("replay", "server nonce already used")
        node = self._admissible(obj["node_id"], obj["key_epoch"])
        body = {k: obj[k] for k in expected}
        signed = envelope("agent_session", self.system_id, obj["session_id"], body)
        if not Ed25519Root(node.public_key).verify(signed, obj["signature"]):
            raise ChannelError("unauthenticated", "invalid session signature")
        self._used_nonces.add(obj["server_nonce"])
        session = _Session(
            session_id=obj["session_id"],
            node_id=node.node_id,
            key_epoch=node.key_epoch,
            methods=tuple(hello["requested_methods"]),
            expires_at=now + SESSION_TTL_SECONDS,
        )
        self._sessions[session.session_id] = session
        receipt = {
            "format": RECEIPT_FORMAT,
            "session_id": session.session_id,
            "node_id": node.node_id,
            "status": node.status,
            "depth": node.depth,
            "methods": list(session.methods),
            "capability_ids": list(node.capability_ids),
            "expires_at": session.expires_at,
        }
        receipt["signature"] = ed25519_sign(
            self._instance_private_key,
            envelope("agent_session_receipt", self.system_id, session.session_id, receipt),
        )
        return receipt

    def verify_request(self, obj: Dict[str, Any], *, now: int) -> dict:
        """Anti-replay and signature check only; dispatch is F2-C."""
        if self.halted:
            raise ChannelError("halted", "kernel halted")
        validate_request(obj)
        session = self._sessions.get(obj["session_id"])
        if session is None or session.node_id != obj["node_id"]:
            raise ChannelError("unauthenticated", "unknown session")
        if now > session.expires_at or now > obj["expires_at"]:
            raise ChannelError("session_expired", "session or request expired")
        node = self._admissible(session.node_id, session.key_epoch)
        if obj["method"] not in session.methods:
            raise ChannelError("method_not_allowed", "method not granted in session")
        body = {k: v for k, v in obj.items() if k != "signature"}
        signed = envelope("agent_request", self.system_id, obj["session_id"], body)
        if not Ed25519Root(node.public_key).verify(signed, obj["signature"]):
            raise ChannelError("unauthenticated", "invalid request signature")
        if not self._request_limiter.allow(f"node:{session.node_id}", now):
            self.security_log.record("request", "rate_limited", now, session.node_id)
            raise ChannelError("rate_limited", "request rate limit")
        digest = canonical_bytes(body).hex()
        previous = session.seen_requests.get(obj["request_id"])
        if previous is not None:
            if previous == digest:
                raise ChannelError("replay", "request_id already used")
            raise ChannelError("replay", "request_id reused with different params")
        if obj["seq"] != session.next_seq:
            raise ChannelError("replay", "seq not monotonic for session")
        session.seen_requests[obj["request_id"]] = digest
        session.next_seq += 1
        return {"ok": True, "request_id": obj["request_id"], "seq": obj["seq"]}

    def invalidate_node(self, node_id: str) -> None:
        """Drop pending challenges and sessions after revoke/quarantine/rotation."""
        self._sessions = {k: s for k, s in self._sessions.items() if s.node_id != node_id}
        self._pending = {
            k: p for k, p in self._pending.items() if p["hello"]["node_id"] != node_id
        }


# --------------------------------------------------------------------- F2-C
# Fixed-table dispatch of the five AgentHandle methods behind a verified
# F2-B session, against an in-memory test kernel. No filesystem socket
# (F2-E), no persistence (F3), no founder admin channel (F4).

from sik.agent import AgentHandle
from sik.kernel import SIKError
from sik.types import NOT_ADMITTED, NodeStatus

RESPONSE_FORMAT = "sik-agent-response/1"


class DispatchServer:
    """Owns kernel-side capability objects; clients see ids only."""

    def __init__(self, sessions: SessionServer, kernel, capabilities) -> None:
        self._sessions = sessions
        self._kernel = kernel
        self._caps = {cap.cap_id: cap for cap in capabilities}

    def _recheck(self, node_id: str) -> None:
        if self._kernel.halted:
            raise ChannelError("halted", "kernel halted")
        node = self._kernel.registry.get(node_id)
        if node.status not in (NodeStatus.QUARANTINE, NodeStatus.MEMBER) or node.depth == NOT_ADMITTED:
            raise ChannelError("unauthenticated", "node not admitted in kernel")

    def dispatch(self, obj: Dict[str, Any], *, now: int) -> dict:
        self._sessions.verify_request(obj, now=now)
        self._recheck(obj["node_id"])
        handle = AgentHandle(self._kernel, obj["node_id"])
        params = obj["params"]
        before = len(self._kernel.ledger.entries())
        try:
            if obj["method"] == "guide":
                result = {"guide": handle.guide()}
            elif obj["method"] == "view_map":
                result = {"map": handle.view_map()}
            elif obj["method"] == "propose":
                cap = self._caps.get(obj["capability_id"])
                if cap is None or cap.holder != obj["node_id"] or cap.action != "propose_to_cognition":
                    raise ChannelError("capability_refused", "capability not held for propose")
                handle.propose(cap, params["proposal"], now)
                result = {"proposed": True}
            elif obj["method"] == "suggest_catalog":
                result = handle.suggest_catalog(params, now)
            elif obj["method"] == "request_promotion":
                handle.request_promotion(
                    params["node_id"], params["function"], params["depth"],
                    params["evidence"], now,
                )
                result = {"noted": True}
            else:  # unreachable after F2-A schema validation
                raise ChannelError("method_not_allowed", "method outside agent surface")
        except SIKError:
            raise ChannelError("capability_refused", "kernel refused the request") from None
        entries = self._kernel.ledger.entries()
        response = {
            "format": RESPONSE_FORMAT,
            "request_id": obj["request_id"],
            "ok": True,
            "result": result,
        }
        if len(entries) > before:
            response["ledger_seq"] = entries[-1]["seq"]
            response["entry_hash"] = entries[-1]["entry_hash"]
        if obj["method"] in ("guide", "view_map"):
            response["map_sha256"] = handle.view_map()["map_sha256"]
        response["signature"] = ed25519_sign(
            self._sessions._instance_private_key,
            envelope("agent_response", self._sessions.system_id, obj["session_id"], response),
        )
        return response


# --------------------------------------------------------------------- F2-E
# Two-process integration over a temporary Unix socket. Test fixture only:
# no persistence (F3), no founder admin (F4), no real registration (F5).

import os as _os
import socket as _socket
import struct as _struct
import time as _time

SOCKET_TIMEOUT_SECONDS = 5


def _recv_frame(conn, decoder: FrameDecoder):
    while True:
        chunk = conn.recv(65536)
        if not chunk:
            return None
        frames = decoder.feed(chunk)
        if frames:
            return frames[0]


def serve_connection(conn, sessions: SessionServer, dispatcher: DispatchServer,
                     *, channel_binding: str, timeout: float = SOCKET_TIMEOUT_SECONDS) -> None:
    """Serve one connection: hello, session, then dispatched requests."""
    conn.settimeout(timeout)
    try:
        creds = conn.getsockopt(_socket.SOL_SOCKET, _socket.SO_PEERCRED,
                                _struct.calcsize("3i"))
        pid, uid, _gid = _struct.unpack("3i", creds)
        sessions.security_log.record("peer", f"pid{pid}-uid{uid}", int(_time.time()))
    except OSError:
        pass
    decoder = FrameDecoder()
    try:
        hello_obj = _recv_frame(conn, decoder)
        if hello_obj is None:
            return
        challenge = sessions.hello(hello_obj, channel_binding=channel_binding,
                                   now=int(_time.time()))
        conn.sendall(encode_frame(challenge))
        session_obj = _recv_frame(conn, decoder)
        if session_obj is None:
            return
        receipt = sessions.authenticate(session_obj, now=int(_time.time()))
        conn.sendall(encode_frame(receipt))
        while True:
            request_obj = _recv_frame(conn, decoder)
            if request_obj is None:
                return
            try:
                response = dispatcher.dispatch(request_obj, now=int(_time.time()))
            except ChannelError as exc:
                response = {"format": "sik-agent-error/1", "ok": False,
                            "code": exc.code, "request_id": request_obj.get("request_id", "")}
            conn.sendall(encode_frame(response))
    except ChannelError as exc:
        try:
            conn.sendall(encode_frame({"format": "sik-agent-error/1", "ok": False,
                                       "code": exc.code}))
        except OSError:
            pass
    except (OSError, _socket.timeout):
        sessions.security_log.record("connection", "timeout_or_closed", int(_time.time()))
    finally:
        conn.close()


def serve_unix_socket(path: str, sessions: SessionServer, dispatcher: DispatchServer,
                      *, max_connections: int = 1,
                      timeout: float = SOCKET_TIMEOUT_SECONDS) -> None:
    """Bind a 0600 Unix socket at path and serve bounded connections."""
    import hashlib as _hl
    binding = "unix:" + _hl.sha256(path.encode()).hexdigest()[:16]
    server = _socket.socket(_socket.AF_UNIX, _socket.SOCK_STREAM)
    try:
        server.bind(path)
        _os.chmod(path, 0o600)
        server.listen(4)
        server.settimeout(timeout)
        for _ in range(max_connections):
            try:
                conn, _ = server.accept()
            except _socket.timeout:
                break
            serve_connection(conn, sessions, dispatcher,
                             channel_binding=binding, timeout=timeout)
    finally:
        server.close()
        try:
            _os.unlink(path)
        except OSError:
            pass
