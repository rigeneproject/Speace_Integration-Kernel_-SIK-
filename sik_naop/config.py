"""Load the registry, activation profiles and plans, and decide what may be issued.

Everything here is read from files the founder merges. A profile can only narrow
the node's record: it selects assigned functions and sets limits on them.
"""

from __future__ import annotations

import datetime
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from sik.canonical import sha256_canonical

ACTIVATION = Path("docs/agents/activation")
RECORDS = Path("docs/agents/records")

SWITCH_FORMAT = "sik-naop-switch/0.1"
PROFILE_FORMAT = "sik-naop-profile/0.1"
PLAN_FORMAT = "sik-naop-plan/0.1"

TRIGGERS = frozenset({"manual", "schedule", "registry_change"})
WAKE_MECHANISMS = frozenset({"platform_schedule", "human_relay"})
AUDIT_FUNCTIONS = frozenset({"verification-audit"})
# These exist only behind the kernel gate (AgentHandle, treaty): NAOP never routes them.
KERNEL_ONLY_FUNCTIONS = frozenset({"async-https-gateway"})

_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_MAX_INSTRUCTION = 2000


class ConfigError(ValueError):
    """The configuration is unusable: nothing runs (fail closed)."""


def _need(cond: bool, message: str) -> None:
    if not cond:
        raise ConfigError(message)


def _is_count(value: Any, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def _exact(obj: Any, keys: set, where: str) -> None:
    _need(isinstance(obj, dict), f"{where}: must be an object")
    _need(set(obj) == keys, f"{where}: fields must be exactly {sorted(keys)}")


def _load_dir(path: Path, id_field: str) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for file in sorted(path.glob("*.json")):
        obj = _load(file)
        _need(isinstance(obj, dict) and obj.get(id_field) == file.stem,
              f"{file.name}: {id_field} must match the file name")
        out[file.stem] = obj
    return out


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConfigError(f"{path.name}: unreadable ({exc})") from exc


def is_kernel_only(function: dict) -> bool:
    return function["id"] in KERNEL_ONLY_FUNCTIONS or "AgentHandle" in function["label"]


@dataclass(frozen=True)
class Config:
    enabled: bool
    records: Dict[str, dict]
    profiles: Dict[str, dict]
    plans: Dict[str, dict]

    @classmethod
    def load(cls, root: Path) -> "Config":
        base = Path(root) / ACTIVATION
        switch = _load(base / "switch.json")
        _exact(switch, {"format", "enabled", "decision"}, "switch.json")
        _need(switch["format"] == SWITCH_FORMAT, "switch.json: unknown format")
        _need(isinstance(switch["enabled"], bool), "switch.json: enabled must be true or false")
        _need(not switch["enabled"] or bool(switch["decision"]),
              "switch.json: enabling needs a founder decision reference")
        config = cls(switch["enabled"], _load_dir(Path(root) / RECORDS, "node_id"),
                     _load_dir(base / "profiles", "node_id"), _load_dir(base / "plans", "plan_id"))
        for profile in config.profiles.values():
            config._check_profile(profile)
        for plan in config.plans.values():
            config._check_plan(plan)
        return config

    # ---------------------------------------------------------------- hashes

    def record_hash(self, node_id: str) -> str:
        return sha256_canonical(self.records[node_id])

    def registry_hash(self) -> str:
        return sha256_canonical(self.records)

    def plan_hash(self, plan_id: str) -> str:
        return sha256_canonical(self.plans[plan_id])

    def config_hash(self) -> str:
        return sha256_canonical([self.enabled, self.records, self.profiles, self.plans])

    # ---------------------------------------------------------------- static checks

    def functions(self, node_id: str) -> Dict[str, dict]:
        return {f["id"]: f for f in self.records[node_id]["functions"]}

    def _check_profile(self, p: dict) -> None:
        where = f"profile {p['node_id']}"
        _exact(p, {"format", "node_id", "record_sha256", "enabled", "decision", "expires_on",
                   "functions", "max_tasks_per_day", "max_open_tasks", "wake"}, where)
        _need(p["format"] == PROFILE_FORMAT, f"{where}: unknown format")
        _need(p["node_id"] in self.records, f"{where}: node is not in the registry")
        _need(isinstance(p["enabled"], bool), f"{where}: enabled must be true or false")
        _need(_is_count(p["max_tasks_per_day"], 1, 20), f"{where}: max_tasks_per_day must be 1..20")
        _need(_is_count(p["max_open_tasks"], 1, 5), f"{where}: max_open_tasks must be 1..5")
        _exact(p["wake"], {"mechanism", "verified", "evidence"}, f"{where}: wake")
        _need(p["wake"]["mechanism"] in WAKE_MECHANISMS, f"{where}: unknown wake mechanism")
        _need(isinstance(p["wake"]["verified"], bool), f"{where}: wake.verified must be true or false")
        _need(not p["wake"]["verified"] or bool(p["wake"]["evidence"]),
              f"{where}: a verified wake needs evidence")
        _need(isinstance(p["functions"], list) and p["functions"], f"{where}: functions is empty")
        assigned = self.functions(p["node_id"])
        for fid in p["functions"]:
            _need(fid in assigned, f"{where}: {fid} is not assigned by the node's record")
            _need(not is_kernel_only(assigned[fid]), f"{where}: {fid} exists only behind the SIK gate")
        if p["enabled"]:
            _need(bool(p["decision"]), f"{where}: enabling needs a founder decision reference")
            _need(p["expires_on"] is not None, f"{where}: enabling needs an expiry date")
        if p["expires_on"] is not None:
            try:
                datetime.date.fromisoformat(p["expires_on"])
            except (TypeError, ValueError) as exc:
                raise ConfigError(f"{where}: expires_on must be YYYY-MM-DD") from exc

    def _check_plan(self, plan: dict) -> None:
        where = f"plan {plan['plan_id']}"
        _exact(plan, {"format", "plan_id", "title", "enabled", "decision", "trigger", "steps"}, where)
        _need(plan["format"] == PLAN_FORMAT, f"{where}: unknown format")
        _need(bool(_ID.match(plan["plan_id"])), f"{where}: invalid id")
        _need(isinstance(plan["enabled"], bool), f"{where}: enabled must be true or false")
        _need(not plan["enabled"] or bool(plan["decision"]),
              f"{where}: enabling needs a founder decision reference")
        trigger = plan["trigger"]
        _need(isinstance(trigger, dict) and trigger.get("type") in TRIGGERS, f"{where}: unknown trigger")
        if trigger["type"] == "schedule":
            _exact(trigger, {"type", "every_days"}, f"{where}: trigger")
            _need(_is_count(trigger["every_days"], 1, 365), f"{where}: every_days must be 1..365")
        else:
            _exact(trigger, {"type"}, f"{where}: trigger")
        _need(isinstance(plan["steps"], list) and 1 <= len(plan["steps"]) <= 8, f"{where}: needs 1..8 steps")
        seen: Dict[str, dict] = {}
        for step in plan["steps"]:
            _exact(step, {"id", "node", "function", "instruction", "input_from", "ttl_days"},
                   f"{where}: step")
            sid = step["id"]
            _need(isinstance(sid, str) and bool(_ID.match(sid)) and sid not in seen,
                  f"{where}: step ids must be valid and unique")
            _need(step["node"] in self.records, f"{where}/{sid}: unknown node")
            assigned = self.functions(step["node"])
            _need(step["function"] in assigned,
                  f"{where}/{sid}: {step['function']} is not assigned to {step['node']}")
            _need(not is_kernel_only(assigned[step["function"]]),
                  f"{where}/{sid}: {step['function']} exists only behind the SIK gate")
            _need(isinstance(step["instruction"], str) and 0 < len(step["instruction"]) <= _MAX_INSTRUCTION,
                  f"{where}/{sid}: instruction must be 1..{_MAX_INSTRUCTION} characters")
            _need(_is_count(step["ttl_days"], 1, 30), f"{where}/{sid}: ttl_days must be 1..30")
            _need(isinstance(step["input_from"], list) and all(s in seen for s in step["input_from"]),
                  f"{where}/{sid}: input_from may name earlier steps only")
            if step["function"] in AUDIT_FUNCTIONS:
                _need(all(seen[s]["node"] != step["node"] for s in step["input_from"]),
                      f"{where}/{sid}: a node may not audit its own output")
            seen[sid] = step

    # ---------------------------------------------------------------- dynamic checks

    def node_blockers(self, node_id: str, function: Optional[str], today: datetime.date) -> List[str]:
        """Why this node may not receive a task now. Empty means it may."""
        out: List[str] = []
        documentary = self.records[node_id]["status"]["documentary"]
        if documentary != "mandate_conferred":
            out.append(f"no mandate (documentary status: {documentary})")
        profile = self.profiles.get(node_id)
        if profile is None:
            return out + ["no activation profile"]
        if profile["record_sha256"] != self.record_hash(node_id):
            out.append("record changed since the profile was pinned")
        if not profile["enabled"]:
            out.append("profile disabled")
        if profile["expires_on"] and today > datetime.date.fromisoformat(profile["expires_on"]):
            out.append(f"activation expired on {profile['expires_on']}")
        if function is not None and function not in profile["functions"]:
            out.append(f"function {function} not activated")
        return out
