"""Check a result file returned by a node. A valid result is data, not a truth claim or a command."""

from __future__ import annotations

import json
import re
from typing import Any, List, Tuple

# Quarantine patterns, versioned with NAOP (slice D): copied from the mailbox
# rules so a change there cannot silently alter NAOP result handling.
_FORBIDDEN = (
    ("PEM block or private key", re.compile(r"-----BEGIN [A-Z ]+-----|PRIVATE KEY", re.I)),
    ("GitHub token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{30,}")),
    ("e-mail address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("phone number", re.compile(r"(?<![\w.])\+\d{1,3}[ .-]?\d{2,4}[ .-]?\d{3,4}[ .-]?\d{3,4}\b")),
)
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
LINK_FLAG = "link outside github.com"

RESULT_FORMAT = "sik-naop-result/0.1"
STATUSES = frozenset({"done", "nothing_new", "refused", "failed"})
MAX_BYTES = 32768
_FIELDS = {"format", "task_id", "node_id", "status", "summary", "sources", "limits", "proposed_tasks"}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
# Links are what a research result is made of: they are reported to the founder
# as notices, everything else flagged holds the chain.
_HOLDING_FLAGS = tuple((n, rx) for n, rx in _FLAGS if n != LINK_FLAG)


def template(task: dict) -> dict:
    return {"format": RESULT_FORMAT, "task_id": task["task_id"], "node_id": task["node"],
            "status": "done", "summary": "...",
            "sources": [{"ref": "https://...", "sha256": None}],
            "limits": "...", "proposed_tasks": []}


def _text(value: Any, limit: int, *, empty: bool = False) -> bool:
    return isinstance(value, str) and len(value) <= limit and (empty or bool(value.strip()))


def check(raw: bytes, task: dict) -> Tuple[Any, List[str], List[str]]:
    """Return (result, issues, flags). Any issue refuses the file; any flag holds the chain."""
    if len(raw) > MAX_BYTES:
        return None, [f"larger than {MAX_BYTES} bytes"], []
    try:
        obj = json.loads(raw.decode("utf-8"))
        json.dumps(obj, ensure_ascii=False).encode("utf-8")  # lone surrogates cannot be recorded
    except (ValueError, RecursionError):
        return None, ["not valid UTF-8 JSON"], []
    if not isinstance(obj, dict) or set(obj) != _FIELDS:
        return None, [f"fields must be exactly {sorted(_FIELDS)}"], []
    issues: List[str] = []
    if obj["format"] != RESULT_FORMAT:
        issues.append("unknown format")
    if obj["task_id"] != task["task_id"]:
        issues.append("task_id does not match the file name")
    if obj["node_id"] != task["node"]:
        issues.append("node_id is not the node the task was issued to")
    if not isinstance(obj["status"], str) or obj["status"] not in STATUSES:
        issues.append(f"status must be one of {sorted(STATUSES)}")
    if not _text(obj["summary"], 8000):
        issues.append("summary must be 1..8000 characters")
    if not _text(obj["limits"], 2000):
        issues.append("limits must be 1..2000 characters: state what was not verified")
    sources = obj["sources"]
    if not isinstance(sources, list) or len(sources) > 32 or not all(
            isinstance(s, dict) and set(s) == {"ref", "sha256"} and _text(s["ref"], 500)
            and (s["sha256"] is None or (isinstance(s["sha256"], str) and _SHA256.match(s["sha256"])))
            for s in sources):
        issues.append("sources must be up to 32 objects {ref, sha256|null}")
    elif obj["status"] == "done" and not sources:
        issues.append("a done result needs at least one source")
    proposed = obj["proposed_tasks"]
    if not isinstance(proposed, list) or len(proposed) > 5 or not all(_text(p, 500) for p in proposed):
        issues.append("proposed_tasks must be up to 5 short texts")
    text = json.dumps(obj, ensure_ascii=False)
    issues += [f"contains {name}" for name, rx in _FORBIDDEN if rx.search(text)]
    flags = [name for name, rx in _HOLDING_FLAGS if rx.search(text)]
    return obj, issues, flags
