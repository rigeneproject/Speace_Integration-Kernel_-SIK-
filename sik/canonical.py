"""Canonical JSON hashing shared by the ledger, policy, profiles and discovery.

Byte-identical to `lab.record_store.sha256_canonical` in genAI_lab_brain, so hashes recorded
there (policy hashes, prereg hashes, ledger heads) verify here unchanged.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any


def sha256_canonical(obj: Any) -> str:
    # PROFILE-NONFINITE-02: allow_nan=False, so a non-finite value raises instead of
    # being emitted as the non-standard NaN/Infinity token and hashed as if valid.
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
