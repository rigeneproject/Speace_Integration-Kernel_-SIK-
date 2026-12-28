"""Load the registry, activation profiles, plans and founder decisions (NAOP v0.2).

Everything here is read from files the founder merges. A profile can only narrow
the node's record: it selects assigned functions and sets limits on them.
Enabling anything needs a registered founder decision bound to its scope and
to the hash of the exact configuration approved (slice A, D-NAOP2-3/4).
"""

from __future__ import annotations

import datetime
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from sik.canonical import sha256_canonical

ACTIVATION = Path("docs/agents/activation")
RECORDS = Path("docs/agents/records")

SWITCH_FORMAT = "sik-naop-switch/0.2"
PROFILE_FORMAT = "sik-naop-profile/0.2"
PLAN_FORMAT = "sik-naop-plan/0.2"
DECISIONS_FORMAT = "sik-naop-decisions/0.2"

TRIGGERS = frozenset({"manual", "schedule", "registry_change"})
WAKE_MECHANISMS = frozenset({"platform_schedule", "human_relay", "none"})
AUDIT_FUNCTIONS = frozenset({"verification-audit"})
APPROVAL_MODES = frozenset({"per_hop", "per_plan"})
MAX_STEPS_PRE_ADMISSION = 3
# Explicit list of function ids that exist only behind the kernel gate
# (AgentHandle, treaty): NAOP never routes them. Derived from the records;
# extend this list, never match on labels.
KERNEL_ONLY_FUNCTIONS = frozenset({
    "async-https-gateway",
    "map-reading",
    "rules-reading",
    "proposals",
    "public-catalogues",
    "promotion-request",
})
MAX_DECISION_DAYS = 30

_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_DECISION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,127}$")
_SCOPE = re.compile(r"^(switch|(profile|plan|networking):[a-z0-9][a-z0-9-]{0,63})$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_MAX_INSTRUCTION = 2000


class ConfigError(ValueError):
    """The configuration is unusable: nothing runs (fail closed)."""


def _need(cond: bool, message: str) -> None:
    if not cond:
        raise ConfigError(message)


def _is_count(value: Any, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def _is_text(value: Any, low: int = 1, high: int = 500) -> bool:
    return isinstance(value, str) and low <= len(value) <= high


def _exact(obj: Any, keys: set, where: str) -> None:
    _need(isinstance(obj, dict), f"{where}: must be an object")
    _need(set(obj) == keys, f"{where}: fields must be exactly {sorted(keys)}")


def _date(value: Any, where: str) -> datetime.date:
    _need(isinstance(value, str) and bool(_DATE.match(value)), f"{where}: must be YYYY-MM-DD")
    try:
        return datetime.date.fromisoformat(value)
    except ValueError as exc:
        raise ConfigError(f"{where}: must be YYYY-MM-DD") from exc


def _unique_texts(value: Any, where: str, *, allow_empty: bool = False) -> List[str]:
    _need(isinstance(value, list) and (allow_empty or bool(value)),
          f"{where}: must be a {'possibly empty ' if allow_empty else 'non-empty '}list")
    _need(all(_is_text(item, 1, 200) for item in value), f"{where}: entries must be text")
    _need(len(set(value)) == len(value), f"{where}: entries must be unique")
    return value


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
    return function.get("id") in KERNEL_ONLY_FUNCTIONS


def target_hash(obj: dict) -> str:
    """Hash of an enableable object as approved: everything except the decision ref."""
    return sha256_canonical({k: v for k, v in obj.items() if k != "decision"})


@dataclass(frozen=True)
class Config:
    enabled: bool
    records: Dict[str, dict]
    profiles: Dict[str, dict]
    plans: Dict[str, dict]
    founders: List[str] = field(default_factory=list)
    decisions: Dict[str, dict] = field(default_factory=dict)
    switch: dict = field(default_factory=dict)
    expired: List[str] = field(default_factory=list)
    allow_expired: bool = False

    @classmethod
    def load(cls, root: Path, today: Optional[datetime.date] = None, allow_expired: bool = False) -> "Config":
        today = today or datetime.date.today()
        base = Path(root) / ACTIVATION
        switch = _load(base / "switch.json")
        _exact(switch, {"format", "enabled", "decision"}, "switch.json")
        _need(switch["format"] == SWITCH_FORMAT,
              "switch.json: unknown format (v0.1 configuration is refused; migrate to v0.2)")
        _need(isinstance(switch["enabled"], bool), "switch.json: enabled must be true or false")
        founders, decisions = cls._load_decisions(base / "decisions.json")
        config = cls(switch["enabled"], _load_dir(Path(root) / RECORDS, "node_id"),
                     _load_dir(base / "profiles", "node_id"), _load_dir(base / "plans", "plan_id"),
                     founders, decisions, switch, [], allow_expired)
        for node_id, record in config.records.items():
            config._check_record(node_id, record)
        config._check_decision(switch, "switch", "switch.json", today)
        for profile in config.profiles.values():
            config._check_profile(profile, today)
        for plan in config.plans.values():
            config._check_plan(plan, today)
        return config

    @staticmethod
    def _load_decisions(path: Path) -> tuple:
        obj = _load(path)
        _exact(obj, {"format", "founders", "decisions"}, "decisions.json")
        _need(obj["format"] == DECISIONS_FORMAT,
              "decisions.json: unknown format (v0.1 configuration is refused; migrate to v0.2)")
        founders = _unique_texts(obj["founders"], "decisions.json: founders", allow_empty=True)
        _need(isinstance(obj["decisions"], list), "decisions.json: decisions must be a list")
        decisions: Dict[str, dict] = {}
        for entry in obj["decisions"]:
            _exact(entry, {"id", "scope", "config_sha256", "approved_by", "approved_on",
                           "expires_on", "revoked"}, "decisions.json: decision")
            did = entry["id"]
            _need(isinstance(did, str) and bool(_DECISION_ID.match(did)) and did not in decisions,
                  "decisions.json: decision ids must be valid and unique")
            where = f"decision {did}"
            _need(isinstance(entry["scope"], str) and bool(_SCOPE.match(entry["scope"])),
                  f"{where}: invalid scope")
            _need(isinstance(entry["config_sha256"], str)
                  and bool(_SHA256.match(entry["config_sha256"])),
                  f"{where}: config_sha256 must be a SHA-256 hex digest")
            _need(entry["approved_by"] in founders,
                  f"{where}: approved_by must be a registered founder")
            approved = _date(entry["approved_on"], f"{where}: approved_on")
            expires = _date(entry["expires_on"], f"{where}: expires_on")
            _need(0 <= (expires - approved).days <= MAX_DECISION_DAYS,
                  f"{where}: validity must be 0..{MAX_DECISION_DAYS} days")
            _need(isinstance(entry["revoked"], bool), f"{where}: revoked must be true or false")
            decisions[did] = entry
        return founders, decisions

    def _check_decision(self, obj: dict, scope: str, where: str,
                        today: datetime.date) -> Optional[dict]:
        ref = obj.get("decision")
        _need(ref is None or (isinstance(ref, str) and bool(_DECISION_ID.match(ref))),
              f"{where}: decision must be a decision id or null")
        if not obj["enabled"]:
            return None
        _need(ref is not None, f"{where}: enabling needs a registered founder decision")
        decision = self.decisions.get(ref)
        _need(decision is not None, f"{where}: decision {ref} is not registered")
        _need(decision["scope"] == scope,
              f"{where}: decision {ref} covers {decision['scope']}, not {scope}")
        _need(not decision["revoked"], f"{where}: decision {ref} is revoked")
        if today > _date(decision["expires_on"], f"decision {ref}: expires_on"):
            if not self.allow_expired:
                raise ConfigError(f"{where}: decision {ref} expired on {decision['expires_on']}")
            self.expired.append(f"{where}: decision {ref} expired on {decision['expires_on']}")
        _need(decision["config_sha256"] == target_hash(obj),
              f"{where}: configuration differs from the one decision {ref} approved")
        return decision

    # ---------------------------------------------------------------- hashes

    def record_hash(self, node_id: str) -> str:
        return sha256_canonical(self.records[node_id])

    def registry_hash(self) -> str:
        return sha256_canonical(self.records)

    def plan_hash(self, plan_id: str) -> str:
        return sha256_canonical(self.plans[plan_id])

    def config_hash(self) -> str:
        return sha256_canonical([self.enabled, self.records, self.profiles, self.plans,
                                 self.founders, self.decisions])

    # ---------------------------------------------------------------- static checks

    def functions(self, node_id: str) -> Dict[str, dict]:
        return {f["id"]: f for f in self.records[node_id]["functions"]}

    def _check_record(self, node_id: str, record: dict) -> None:
        where = f"record {node_id}"
        _need(isinstance(record.get("status"), dict)
              and _is_text(record["status"].get("documentary"), 1, 100),
              f"{where}: status.documentary must be text")
        functions = record.get("functions")
        _need(isinstance(functions, list) and bool(functions), f"{where}: functions is empty")
        seen = set()
        for function in functions:
            _need(isinstance(function, dict) and _is_text(function.get("id"), 1, 100)
                  and _is_text(function.get("label"), 1, 500),
                  f"{where}: each function needs text id and label")
            _need(function["id"] not in seen, f"{where}: duplicate function {function['id']}")
            seen.add(function["id"])

    def _check_wake(self, wake: Any, where: str) -> None:
        _exact(wake, {"mechanism", "verified", "evidence"}, f"{where}: wake")
        _need(wake["mechanism"] in WAKE_MECHANISMS, f"{where}: unknown wake mechanism")
        _need(isinstance(wake["verified"], bool), f"{where}: wake.verified must be true or false")
        if not wake["verified"]:
            _need(wake["evidence"] is None,
                  f"{where}: unverified wake must carry no evidence")
            return
        _need(wake["mechanism"] != "none", f"{where}: mechanism none cannot be verified")
        evidence = wake["evidence"]
        _exact(evidence, {"automation_id", "cadence_hours", "prompt_sha256", "verified_on",
                          "expires_on", "baseline_ref"}, f"{where}: wake.evidence")
        _need(_is_text(evidence["automation_id"], 1, 200),
              f"{where}: wake.evidence.automation_id must be text")
        _need(_is_count(evidence["cadence_hours"], 1, 168),
              f"{where}: wake.evidence.cadence_hours must be 1..168")
        _need(isinstance(evidence["prompt_sha256"], str)
              and bool(_SHA256.match(evidence["prompt_sha256"])),
              f"{where}: wake.evidence.prompt_sha256 must be a SHA-256 hex digest")
        verified = _date(evidence["verified_on"], f"{where}: wake.evidence.verified_on")
        expires = _date(evidence["expires_on"], f"{where}: wake.evidence.expires_on")
        _need(verified <= expires, f"{where}: wake evidence expires before it was verified")
        _need(_is_text(evidence["baseline_ref"], 1, 500),
              f"{where}: wake.evidence.baseline_ref must be text")

    def _check_profile(self, p: dict, today: datetime.date) -> None:
        where = f"profile {p['node_id']}"
        _exact(p, {"format", "node_id", "record_sha256", "enabled", "decision", "expires_on",
                   "functions", "max_tasks_per_day", "max_open_tasks", "wake"}, where)
        _need(p["format"] == PROFILE_FORMAT,
              f"{where}: unknown format (v0.1 configuration is refused; migrate to v0.2)")
        _need(p["node_id"] in self.records, f"{where}: node is not in the registry")
        _need(isinstance(p["enabled"], bool), f"{where}: enabled must be true or false")
        _need(isinstance(p["record_sha256"], str) and bool(_SHA256.match(p["record_sha256"])),
              f"{where}: record_sha256 must be a SHA-256 hex digest")
        _need(_is_count(p["max_tasks_per_day"], 1, 20), f"{where}: max_tasks_per_day must be 1..20")
        _need(_is_count(p["max_open_tasks"], 1, 5), f"{where}: max_open_tasks must be 1..5")
        self._check_wake(p["wake"], where)
        _unique_texts(p["functions"], f"{where}: functions")
        assigned = self.functions(p["node_id"])
        for fid in p["functions"]:
            _need(fid in assigned, f"{where}: {fid} is not assigned by the node's record")
            _need(not is_kernel_only(assigned[fid]), f"{where}: {fid} exists only behind the SIK gate")
        decision = self._check_decision(p, f"profile:{p['node_id']}", where, today)
        if p["enabled"]:
            _need(p["expires_on"] is not None, f"{where}: enabling needs an expiry date")
        if p["expires_on"] is not None:
            expires = _date(p["expires_on"], f"{where}: expires_on")
            if decision is not None and not (self.allow_expired and today > _date(decision["expires_on"], "decision expires_on")):
                _need(expires <= _date(decision["expires_on"], f"decision {decision['id']}: expires_on"),
                      f"{where}: expires_on is beyond decision {decision['id']}")

    def _check_plan(self, plan: dict, today: datetime.date) -> None:
        where = f"plan {plan['plan_id']}"
        _exact(plan, {"format", "plan_id", "title", "enabled", "decision", "trigger",
                      "approval_mode", "max_runs", "expires_on", "steps"}, where)
        _need(plan["max_runs"] is None or _is_count(plan["max_runs"], 1, 10000),
              f"{where}: max_runs must be null or 1..10000")
        if plan["expires_on"] is not None:
            _date(plan["expires_on"], f"{where}: expires_on")
        _need(plan["format"] == PLAN_FORMAT,
              f"{where}: unknown format (v0.1 configuration is refused; migrate to v0.2)")
        _need(bool(_ID.match(plan["plan_id"])), f"{where}: invalid id")
        _need(_is_text(plan["title"], 1, 200), f"{where}: title must be text")
        _need(isinstance(plan["enabled"], bool), f"{where}: enabled must be true or false")
        _need(plan["approval_mode"] in APPROVAL_MODES, f"{where}: unknown approval_mode")
        scope = (f"networking:{plan['plan_id']}" if plan["approval_mode"] == "per_plan"
                 else f"plan:{plan['plan_id']}")
        self._check_decision(plan, scope, where, today)
        trigger = plan["trigger"]
        _need(isinstance(trigger, dict) and trigger.get("type") in TRIGGERS, f"{where}: unknown trigger")
        if trigger["type"] == "schedule":
            _exact(trigger, {"type", "every_days", "start_at"}, f"{where}: trigger")
            _need(_is_count(trigger["every_days"], 1, 365), f"{where}: every_days must be 1..365")
            if trigger["start_at"] is not None:
                _date(trigger["start_at"], f"{where}: start_at")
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
            _need(_is_text(step["instruction"], 1, _MAX_INSTRUCTION),
                  f"{where}/{sid}: instruction must be 1..{_MAX_INSTRUCTION} characters")
            _need(_is_count(step["ttl_days"], 1, 30), f"{where}/{sid}: ttl_days must be 1..30")
            _unique_texts(step["input_from"], f"{where}/{sid}: input_from", allow_empty=True)
            _need(all(s in seen for s in step["input_from"]),
                  f"{where}/{sid}: input_from may name earlier steps only")
            if step["function"] in AUDIT_FUNCTIONS:
                ancestors, stack = set(), list(step["input_from"])
                while stack:
                    current = stack.pop()
                    if current not in ancestors:
                        ancestors.add(current)
                        stack += seen[current]["input_from"]
                _need(all(seen[a]["node"] != step["node"] for a in ancestors),
                      f"{where}/{sid}: a node may not audit its own output, even indirectly")
            seen[sid] = step
            if plan["enabled"] and trigger["type"] != "manual":
                profile = self.profiles.get(step["node"])
                _need(profile is not None, f"{where}/{sid}: node has no activation profile")
                wake = profile["wake"]
                _need(wake["mechanism"] == "platform_schedule" and wake["verified"],
                      f"{where}/{sid}: automatic plans need a verified platform_schedule wake")
                evidence = wake["evidence"]
                if today > _date(evidence["expires_on"], f"{where}/{sid}: wake evidence"):
                    if not self.allow_expired:
                        raise ConfigError(f"{where}/{sid}: wake evidence expired on {evidence['expires_on']}")
                    self.expired.append(f"{where}/{sid}: wake evidence expired on {evidence['expires_on']}")
                _need(evidence["cadence_hours"] <= step["ttl_days"] * 24,
                      f"{where}/{sid}: wake cadence exceeds the step TTL")
        if plan["enabled"] and len(plan["steps"]) > MAX_STEPS_PRE_ADMISSION:
            admitted = [step["node"] for step in plan["steps"]
                        if self.records[step["node"]]["status"].get("technical_admission") == "admitted"]
            _need(bool(admitted),
                  f"{where}: at most {MAX_STEPS_PRE_ADMISSION} steps before technical admission")

    # ---------------------------------------------------------------- dynamic checks

    def wake_blockers(self, node_id: str, trigger: str, today: datetime.date) -> List[str]:
        """Why this node's wake cannot serve a plan with this trigger today."""
        if trigger == "manual":
            return []
        profile = self.profiles.get(node_id)
        if profile is None:
            return ["no activation profile"]
        wake = profile["wake"]
        if wake["mechanism"] != "platform_schedule" or not wake["verified"]:
            return ["wake-up not verified: only manual plans may use this node"]
        if today > _date(wake["evidence"]["expires_on"], "wake evidence expires_on"):
            return [f"wake evidence expired on {wake['evidence']['expires_on']}"]
        return []

    def node_blockers(self, node_id: str, function: Optional[str], today: datetime.date,
                      allow_stale_pin: bool = False) -> List[str]:
        """Why this node may not receive a task now. Empty means it may."""
        out: List[str] = []
        documentary = self.records[node_id]["status"]["documentary"]
        if documentary != "mandate_conferred":
            out.append(f"no mandate (documentary status: {documentary})")
        profile = self.profiles.get(node_id)
        if profile is None:
            return out + ["no activation profile"]
        if not allow_stale_pin and profile["record_sha256"] != self.record_hash(node_id):
            out.append("record changed since the profile was pinned")
        if not profile["enabled"]:
            out.append("profile disabled")
        if profile["expires_on"] and today > datetime.date.fromisoformat(profile["expires_on"]):
            out.append(f"activation expired on {profile['expires_on']}")
        if function is not None and function not in profile["functions"]:
            out.append(f"function {function} not activated")
        return out
