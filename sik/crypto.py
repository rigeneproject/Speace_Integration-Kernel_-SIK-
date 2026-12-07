"""Signing helpers.

Zero-dependency stand-in: HMAC-SHA256 over canonical JSON. A shared secret is enough for
capabilities (the kernel both mints and checks them). For founder signatures on `Self`
releases and for instance certificates an asymmetric scheme (Ed25519) is the target; it will
replace `sign`/`verify` behind the same interface when an optional backend is added.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sign(key: bytes, obj: Any) -> str:
    return hmac.new(key, _canonical_bytes(obj), hashlib.sha256).hexdigest()


def verify(key: bytes, obj: Any, signature: str) -> bool:
    return hmac.compare_digest(sign(key, obj), signature or "")
