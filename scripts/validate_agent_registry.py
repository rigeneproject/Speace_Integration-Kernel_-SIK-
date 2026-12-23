#!/usr/bin/env python3
"""Validate SIK agentic-node documentary records and render their index.

Standard library only. A merged record is documentary registration, never
technical admission: admission, depth and capabilities belong to the gate
and its ledger (Charter §4.1, SIK-NAUTH).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "docs" / "agents" / "records"
INDEX = ROOT / "docs" / "agents" / "README.md"
FUNCTIONS = {"afferent", "efferent", "associative", "regulatory"}
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S{8,}"),
]
REQUIRED = {"schema_version", "node_id", "display_name", "kind", "environment",
            "operator", "function", "roles", "functions", "authority",
            "status", "evidence", "record", "review", "prohibitions"}


def validate(record: dict, source: str) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED - record.keys()
    if missing:
        errors.append(f"{source}: missing fields {sorted(missing)}")
        return errors
    if record["schema_version"] != "sik-agent-node-record/0.1":
        errors.append(f"{source}: unknown schema_version")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", record["node_id"]):
        errors.append(f"{source}: invalid node_id")
    if Path(source).stem != record["node_id"]:
        errors.append(f"{source}: filename must be <node_id>.json")
    if record["function"] not in FUNCTIONS:
        errors.append(f"{source}: function not in profile enum")
    fn_ids = [f["id"] for f in record["functions"]]
    if len(fn_ids) != len(set(fn_ids)) or not fn_ids:
        errors.append(f"{source}: functions must be non-empty with unique ids")
    for f in record["functions"]:
        if not all(str(f[k]).strip() for k in ("id", "label", "output", "limits")):
            errors.append(f"{source}: function {f.get('id')} has an empty field")
    auth, status = record["authority"], record["status"]
    if status["technical_admission"] == "not_admitted":
        if auth["depth_granted"] is not None:
            errors.append(f"{source}: depth_granted must be null while not_admitted")
        if auth["capabilities_granted"]:
            errors.append(f"{source}: capabilities must be empty while not_admitted")
        if status["agent_handle"] or status["session"]:
            errors.append(f"{source}: handle/session must be null while not_admitted")
    if auth["depth_granted"] is not None and auth["depth_granted"] > auth["depth_ceiling"]:
        errors.append(f"{source}: depth_granted exceeds depth_ceiling")
    if status["documentary"] in ("documentary_registered", "mandate_conferred"):
        rec = record["record"]
        if not rec["pull_request"] or not rec["merge_commit"] or not rec["registered_on"]:
            errors.append(f"{source}: registered record needs PR, merge commit and date")
    text = json.dumps(record, ensure_ascii=False)
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"{source}: possible secret material; records are public")
    return errors


def load_records(records_dir: Path = RECORDS) -> tuple[list[dict], list[str]]:
    records, errors, seen = [], [], set()
    for path in sorted(records_dir.glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: unreadable JSON ({exc})")
            continue
        errors.extend(validate(record, path.name))
        if record.get("node_id") in seen:
            errors.append(f"{path.name}: duplicate node_id")
        seen.add(record.get("node_id"))
        records.append(record)
    return records, errors


def render_index(records: list[dict]) -> str:
    lines = [
        "# SIK — Registro documentale delle istanze agentiche",
        "",
        "Elenco generato da `scripts/validate_agent_registry.py --write-index` dai record in",
        "`records/`. Non modificare la tabella a mano.",
        "",
        "**Confine:** la registrazione documentale (PR mergiata) non è ammissione tecnica,",
        "non concede depth né capability e non crea sessioni o trattati. Ammissione, depth e",
        "capability spettano solo al gate SIK e al suo ledger (Charter §4.1, SIK-NAUTH).",
        "Procedura per nuove istanze: [REGISTRATION.md](REGISTRATION.md).",
        "",
        "| Nodo | Funzione | Ruoli | Funzioni assegnate | Stato documentale | NAUTH | Ammissione tecnica | Depth concesso | Scheda |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in sorted(records, key=lambda x: x["node_id"]):
        functions = "; ".join(f["label"] for f in r["functions"])
        depth = r["authority"]["depth_granted"]
        lines.append(
            f"| `{r['node_id']}` ({r['display_name']}) | `{r['function']}` | "
            f"{', '.join(r['roles'])} | {functions} | {r['status']['documentary']} | "
            f"{r['status']['nauth_stage']} | {r['status']['technical_admission']} | "
            f"{'—' if depth is None else 'd' + str(depth)} | "
            f"[record](records/{r['node_id']}.json) · [scheda](../../{r['record']['path']}) |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-index", action="store_true", help="regenerate docs/agents/README.md")
    parser.add_argument("--check-index", action="store_true", help="fail if the index is stale")
    args = parser.parse_args(argv)
    records, errors = load_records()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    index = render_index(records)
    if args.write_index:
        INDEX.write_text(index, encoding="utf-8")
        print(f"index written: {len(records)} record(s)")
    elif args.check_index:
        if not INDEX.exists() or INDEX.read_text(encoding="utf-8") != index:
            print("index stale: run scripts/validate_agent_registry.py --write-index", file=sys.stderr)
            return 1
        print(f"ok: {len(records)} record(s), index current")
    else:
        print(f"ok: {len(records)} record(s) valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
