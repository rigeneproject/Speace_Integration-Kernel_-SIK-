"""SIK-ACHAN F2-B test client helpers: sign session and request bodies.

Test/reference client only. The private key stays in the caller process;
nothing here opens a socket (filesystem transport is F2-E).
"""

from __future__ import annotations

from typing import Any, Dict

from sik.crypto import ed25519_sign, envelope
from transport.agent_channel import SESSION_FORMAT


def sign_session(
    private_key: bytes,
    *,
    system_id: str,
    hello: Dict[str, Any],
    challenge: Dict[str, Any],
    channel_binding: str,
) -> Dict[str, Any]:
    body = {
        "node_id": hello["node_id"],
        "key_epoch": hello["key_epoch"],
        "client_nonce": hello["client_nonce"],
        "server_nonce": challenge["server_nonce"],
        "kernel_instance_id": challenge["kernel_instance_id"],
        "profile_sha256": challenge["profile_sha256"],
        "ledger_head": challenge["ledger_head"],
        "expires_at": challenge["expires_at"],
        "channel_binding": channel_binding,
    }
    obj = {"format": SESSION_FORMAT, "session_id": challenge["session_id"], **body}
    obj["signature"] = ed25519_sign(
        private_key, envelope("agent_session", system_id, challenge["session_id"], body)
    )
    return obj


def sign_request(
    private_key: bytes, *, system_id: str, request: Dict[str, Any]
) -> Dict[str, Any]:
    obj = dict(request)
    body = {k: v for k, v in obj.items() if k != "signature"}
    obj["signature"] = ed25519_sign(
        private_key, envelope("agent_request", system_id, obj["session_id"], body)
    )
    return obj
