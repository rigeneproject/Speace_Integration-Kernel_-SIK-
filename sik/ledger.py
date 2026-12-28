"""Append-only hash-chained record of every kernel decision (SIK-I7, extends K7/K14).

F3-A (SIK-ACHAN): when a path is given, every append is flushed and fsynced
before the entry exists in memory, and ``Ledger.load`` re-reads and verifies
the whole chain. A truncated final line (crash mid-append) is the only
repairable case and is reported, never silently absorbed; any other
inconsistency raises ``LedgerCorruptError`` and no ledger is returned.
"""

from __future__ import annotations

import copy
import tempfile
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .canonical import sha256_canonical

GENESIS = "0" * 64

_ENTRY_FIELDS = {"seq", "ts", "prev_hash", "kind", "policy_hash", "payload", "entry_hash"}


def windows_publish(source: Path, target: Path, *, replace: bool) -> None:
    """Same-directory write-through move after file fsync. No POSIX directory fd on Windows."""
    import ctypes
    from ctypes import wintypes

    move = ctypes.WinDLL("kernel32", use_last_error=True).MoveFileExW
    move.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
    move.restype = wintypes.BOOL
    flags = 0x8  # MOVEFILE_WRITE_THROUGH
    if replace:
        flags |= 0x1  # MOVEFILE_REPLACE_EXISTING
    if not move(str(source), str(target), flags):
        raise ctypes.WinError(ctypes.get_last_error())


class LedgerError(Exception):
    """Base class for durable-ledger failures."""


class LedgerNotFoundError(LedgerError, FileNotFoundError):
    """The ledger file does not exist."""


class LedgerEmptyError(LedgerError):
    """The ledger file exists but holds no entry (an instance ledger starts at genesis)."""


class LedgerCorruptError(LedgerError):
    """The ledger file fails verification; ``seq`` names the first bad entry when known."""

    def __init__(self, reason: str, seq: Optional[int] = None):
        super().__init__(reason)
        self.reason = reason
        self.seq = seq


@dataclass(frozen=True)
class LedgerLoadReport:
    entries_loaded: int
    head_seq: int
    head_hash: str
    truncated_tail: bool
    discarded_bytes: int


class Ledger:
    """Only the kernel appends. Optional durable JSON Lines mirror, fsynced per entry."""

    def __init__(self, path: Optional[Path] = None):
        self._entries: List[Dict[str, Any]] = []
        self._path = Path(path) if path else None
        # Byte length of the verified prefix when loaded with a truncated tail;
        # the next append truncates the partial line before writing.
        self._valid_bytes: Optional[int] = None
        self._needs_newline = False
        if self._path:
            self._path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, kind: str, payload: Dict[str, Any], now: int, policy_hash: str) -> Dict[str, Any]:
        entry = {
            "seq": len(self._entries),
            "ts": now,
            "prev_hash": self._entries[-1]["entry_hash"] if self._entries else GENESIS,
            "kind": kind,
            "policy_hash": policy_hash,
            # Own copy: a caller that later mutates its dict must not rewrite history (charter §18).
            "payload": copy.deepcopy(payload),
        }
        entry["entry_hash"] = sha256_canonical(entry)
        # Durable copy first: an entry exists in memory only if it reached the
        # mirror and was fsynced (fail-closed, SIK-I7). On any write/fsync
        # error the exception propagates and seq is not consumed.
        if self._path and os.name == "nt" and entry["seq"] == 0 and not self._path.exists():
            # Publish the first complete, flushed file without replacing a concurrent writer.
            with tempfile.NamedTemporaryFile(dir=self._path.parent, delete=False,
                                             mode="w", encoding="utf-8") as f:
                tmp = Path(f.name)
                try:
                    f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
                    f.flush()
                    os.fsync(f.fileno())
                except BaseException:
                    f.close()
                    tmp.unlink(missing_ok=True)
                    raise
            try:
                windows_publish(tmp, self._path, replace=False)
            finally:
                tmp.unlink(missing_ok=True)
        elif self._path:
            with open(self._path, "a+", encoding="utf-8") as f:
                if self._valid_bytes is not None:
                    f.truncate(self._valid_bytes)
                    self._valid_bytes = None
                f.seek(0, os.SEEK_END)
                if self._needs_newline:
                    f.write("\n")
                    self._needs_newline = False
                f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
                f.flush()
                os.fsync(f.fileno())
            if entry["seq"] == 0 and os.name != "nt":
                fd = os.open(self._path.parent, os.O_RDONLY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
        self._entries.append(entry)
        return entry

    @classmethod
    def load(cls, path: Path) -> Tuple["Ledger", LedgerLoadReport]:
        """Re-read and verify a durable ledger; never rewrites the file.

        Returns the ledger (ready for coherent appends) and a load report.
        Raises LedgerNotFoundError, LedgerEmptyError or LedgerCorruptError.
        """
        path = Path(path)
        if not path.exists():
            raise LedgerNotFoundError(f"ledger file not found: {path}")
        raw = path.read_bytes()
        if not raw.strip():
            raise LedgerEmptyError(f"ledger file is empty: {path}")
        lines = raw.split(b"\n")
        tail = lines.pop()
        truncated_tail = False
        discarded = 0
        valid_bytes = len(raw)
        if tail:
            try:
                json.loads(tail.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                truncated_tail = True
                discarded = len(tail)
                valid_bytes = len(raw) - len(tail)
            else:
                # Complete JSON without trailing newline: verify like the others.
                lines.append(tail)
        entries: List[Dict[str, Any]] = []
        prev = GENESIS
        for i, line in enumerate(lines):
            if not line.strip():
                raise LedgerCorruptError(f"blank line at seq {i}", seq=i)
            try:
                entry = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise LedgerCorruptError(f"invalid JSON at seq {i}: {exc}", seq=i) from exc
            if not isinstance(entry, dict) or set(entry) != _ENTRY_FIELDS:
                raise LedgerCorruptError(f"unexpected entry fields at seq {i}", seq=i)
            if entry["seq"] != i:
                raise LedgerCorruptError(f"seq gap: expected {i}, found {entry['seq']!r}", seq=i)
            if entry["prev_hash"] != prev:
                raise LedgerCorruptError(f"prev_hash mismatch at seq {i}", seq=i)
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if sha256_canonical(body) != entry["entry_hash"]:
                raise LedgerCorruptError(f"entry_hash mismatch at seq {i}", seq=i)
            entries.append(entry)
            prev = entry["entry_hash"]
        if not entries:
            raise LedgerEmptyError(f"ledger file holds no complete entry: {path}")
        ledger = cls(path)
        ledger._entries = entries
        if truncated_tail:
            ledger._valid_bytes = valid_bytes
        elif raw and not raw.endswith(b"\n"):
            ledger._needs_newline = True
        report = LedgerLoadReport(
            entries_loaded=len(entries),
            head_seq=entries[-1]["seq"],
            head_hash=entries[-1]["entry_hash"],
            truncated_tail=truncated_tail,
            discarded_bytes=discarded,
        )
        return ledger, report

    def entries(self, kind: Optional[str] = None) -> List[Dict[str, Any]]:
        return [copy.deepcopy(e) for e in self._entries if kind is None or e["kind"] == kind]

    def verify_chain(self) -> bool:
        prev = GENESIS
        for i, e in enumerate(self._entries):
            body = {k: v for k, v in e.items() if k != "entry_hash"}
            if e["seq"] != i or e["prev_hash"] != prev or sha256_canonical(body) != e["entry_hash"]:
                return False
            prev = e["entry_hash"]
        return True

    def __len__(self) -> int:
        return len(self._entries)
