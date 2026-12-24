#!/usr/bin/env python3
"""Validate SIK documentary device/asset records and render their index.

Standard library only. A merged record is documentary registration, never
technical admission, connection or operation: those belong to the SIK gate,
its ledger, the operator and any applicable treaty (SIK-IOTREG).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "docs" / "devices" / "records"
INDEX = ROOT / "docs" / "devices" / "README.md"

DOMAINS = {
    "environment", "smart_city", "mobility", "energy_grid", "industry",
    "robotics", "smart_home", "building", "infrastructure", "logistics",
    "agriculture", "water", "waste", "healthcare", "research_lab",
    "public_service",
}
RECORD_KINDS = {
    "catalogue_source_aggregate", "device", "sensor_node", "machine",
    "robot", "vehicle", "charging_site", "charging_point", "station",
    "building_system", "infrastructure_asset", "production_line",
    "gateway", "edge_computer", "fleet_or_network_aggregate",
}
DEVICE_TYPES = {
    "environmental_sensor", "air_quality_sensor", "weather_station",
    "road_weather_station", "water_sensor", "traffic_sensor",
    "energy_meter", "industrial_sensor", "industrial_machine",
    "cnc_machine", "production_line", "plc_controller",
    "industrial_gateway", "quality_inspection_system", "industrial_robot",
    "collaborative_robot", "mobile_robot", "service_robot", "drone",
    "robotic_actuator", "vehicle", "ev_charging_site",
    "ev_charging_point", "battery_storage", "inverter", "grid_sensor",
    "smart_meter", "building_controller", "hvac_system",
    "lighting_controller", "waste_sensor", "parking_sensor", "gateway",
    "edge_computer", "actuator", "camera_restricted",
    "audio_device_restricted", "laboratory_instrument",
    "scientific_station",
}
ROLES = {"afferent", "efferent", "associative", "regulatory", "transport", "audit"}
FUNCTIONS = {
    "discover_candidates", "report_telemetry", "report_environmental_state",
    "report_infrastructure_state", "report_energy_state",
    "report_machine_state", "report_robot_state", "forecast",
    "detect_anomaly", "propose_maintenance", "propose_schedule",
    "propose_setpoint", "reserve_capacity", "coordinate_flexibility",
    "enforce_local_limits", "report_safety_state", "support_audit",
    "verify_evidence", "transport_proposals", "transport_receipts",
    "actuate_via_local_controller",
}
FUNCTION_LABELS = {
    "discover_candidates": "Scoperta candidate da catalogo",
    "report_telemetry": "Report telemetria",
    "report_environmental_state": "Report stato ambientale",
    "report_infrastructure_state": "Report stato infrastruttura",
    "report_energy_state": "Report stato energetico",
    "report_machine_state": "Report stato macchina",
    "report_robot_state": "Report stato robot",
    "forecast": "Previsione",
    "detect_anomaly": "Rilevamento anomalie",
    "propose_maintenance": "Proposta manutenzione",
    "propose_schedule": "Proposta scheduling",
    "propose_setpoint": "Proposta setpoint",
    "reserve_capacity": "Proposta riserva capacità",
    "coordinate_flexibility": "Coordinamento flessibilità",
    "enforce_local_limits": "Applicazione limiti locali",
    "report_safety_state": "Report stato sicurezza",
    "support_audit": "Supporto audit",
    "verify_evidence": "Verifica evidenze",
    "transport_proposals": "Trasporto proposte",
    "transport_receipts": "Trasporto ricevute",
    "actuate_via_local_controller": "Attuazione solo via controllore locale",
}
DOMAIN_LABELS = {
    "environment": "ambiente",
    "smart_city": "smart city",
    "mobility": "mobilità",
    "energy_grid": "energia/rete",
    "industry": "industria",
    "robotics": "robotica",
    "smart_home": "smart home",
    "building": "edifici",
    "infrastructure": "infrastruttura",
    "logistics": "logistica",
    "agriculture": "agricoltura",
    "water": "acqua",
    "waste": "rifiuti",
    "healthcare": "sanità",
    "research_lab": "laboratorio",
    "public_service": "servizio pubblico",
}
EMPTY_COVERAGE_DOMAINS = ["industry", "robotics", "smart_home", "logistics", "building"]
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S{8,}"),
]
FORBIDDEN_KEYS = {"candidate_id", "latitude", "longitude", "endpoint", "coordinates"}
REQUIRED = {
    "schema_version", "record_id", "display_name", "record_kind",
    "description", "primary_domain", "secondary_domains", "device_types",
    "operator", "operator_function", "sik", "status", "provenance",
    "licence", "evidence", "record", "review", "prohibitions",
}


def _forbidden_keys(value: object) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                found.add(str(key).lower())
            found.update(_forbidden_keys(item))
    elif isinstance(value, list):
        for item in value:
            found.update(_forbidden_keys(item))
    return found


def validate(record: dict, source: str) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED - record.keys()
    if missing:
        return [f"{source}: missing fields {sorted(missing)}"]
    if record["schema_version"] != "sik-device-record/0.1":
        errors.append(f"{source}: unknown schema_version")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,95}", record["record_id"]):
        errors.append(f"{source}: invalid record_id")
    if Path(source).stem != record["record_id"]:
        errors.append(f"{source}: filename must be <record_id>.json")
    if record["record_kind"] not in RECORD_KINDS:
        errors.append(f"{source}: unknown record_kind")
    domains = [record["primary_domain"], *record["secondary_domains"]]
    if any(domain not in DOMAINS for domain in domains):
        errors.append(f"{source}: unknown domain")
    if len(domains) != len(set(domains)):
        errors.append(f"{source}: duplicate domain")
    if not record["device_types"] or any(
        item not in DEVICE_TYPES for item in record["device_types"]
    ):
        errors.append(f"{source}: unknown or empty device_types")
    sik = record["sik"]
    if any(role not in ROLES for role in sik["roles"]):
        errors.append(f"{source}: unknown SIK role")
    for field in ("current_functions", "potential_functions"):
        if any(function not in FUNCTIONS for function in sik[field]):
            errors.append(f"{source}: unknown SIK function in {field}")
    if set(sik["current_functions"]) & set(sik["potential_functions"]):
        errors.append(f"{source}: current and potential functions overlap")

    status = record["status"]
    if status["technical_admission"] == "not_admitted":
        if status["operating_for_sik"]:
            errors.append(f"{source}: operating_for_sik requires technical admission")
        if status["depth_granted"] is not None:
            errors.append(f"{source}: depth_granted must be null while not_admitted")
        if status["capabilities_granted"]:
            errors.append(f"{source}: capabilities must be empty while not_admitted")
    if status["operating_for_sik"] and status["technical_admission"] != "admitted":
        errors.append(f"{source}: operating_for_sik requires admitted state")
    if record["record_kind"].endswith("_aggregate"):
        if status["operating_for_sik"] or status["technical_admission"] == "admitted":
            errors.append(f"{source}: aggregate records cannot be admitted or operating")
    if record["record_kind"] in {"gateway", "edge_computer"} and status["operating_for_sik"]:
        errors.append(f"{source}: related infrastructure is not an operating device")
    if status["documentary"] == "documentary_registered":
        rec = record["record"]
        if not rec["pull_request"] or not rec["merge_commit"] or not rec["registered_on"]:
            errors.append(f"{source}: registered record needs PR, merge commit and date")
    if record["provenance"] == "X":
        errors.append(f"{source}: provenance X is never admitted")
    if record["provenance"] == "P1" and not str(record["licence"]).strip():
        errors.append(f"{source}: P1 record needs licence/terms")
    aggregate = record.get("aggregate")
    if record["record_kind"] == "catalogue_source_aggregate" and not aggregate:
        errors.append(f"{source}: catalogue source aggregate needs aggregate counts")
    if aggregate:
        if aggregate["entries"] < 0 or aggregate["proposals"] < 0:
            errors.append(f"{source}: aggregate counts cannot be negative")
        if aggregate["proposals"] > aggregate["entries"] and aggregate["entries"] != 0:
            errors.append(f"{source}: proposals cannot exceed entries")
    forbidden = _forbidden_keys(record)
    if forbidden:
        errors.append(f"{source}: forbidden public keys {sorted(forbidden)}")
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
        if record.get("record_id") in seen:
            errors.append(f"{path.name}: duplicate record_id")
        seen.add(record.get("record_id"))
        records.append(record)
    return records, errors


def _functions(record: dict) -> str:
    return "; ".join(
        FUNCTION_LABELS[function] for function in record["sik"]["current_functions"]
    ) or "—"


def _domains(record: dict) -> str:
    domains = [record["primary_domain"], *record["secondary_domains"]]
    return ", ".join(DOMAIN_LABELS[domain] for domain in domains)


def render_index(records: list[dict]) -> str:
    ordered = sorted(records, key=lambda item: item["record_id"])
    operating = [r for r in ordered if r["status"]["operating_for_sik"]]
    sources = [r for r in ordered if r["record_kind"] == "catalogue_source_aggregate"]
    related = [r for r in ordered if r["record_kind"] in {"gateway", "edge_computer"}]
    devices = [
        r for r in ordered
        if r not in sources and r not in related
    ]
    lines = [
        "# SIK — Registro documentale dei dispositivi IoT e asset connessi",
        "",
        "Elenco generato da `scripts/validate_device_registry.py --write-index` dai record in",
        "`records/`. Non modificare le tabelle a mano.",
        "",
        "**Confine:** la registrazione documentale (PR mergiata) non è ammissione tecnica,",
        "non collega un dispositivo, non concede depth o capability e non lo rende operante",
        "per il SIK. Connessione, ammissione e operatività richiedono gate/ledger, operatore",
        "responsabile, licenza/termini ed eventuale trattato, con decisioni separate",
        "(SIK-IOTREG). Procedura: [REGISTRATION.md](REGISTRATION.md). Specifica:",
        "[SIK-IOTREG](../spece-macro/sik-iotreg-device-asset-registry-offline-spec.md).",
        "",
        "## Sintesi",
        "",
        f"- Dispositivi/asset ammessi e operanti per il SIK: **{len(operating)}**.",
        f"- Fonti catalogo aggregate lette in sola lettura: **{len(sources)}**.",
        f"- Record individuali di dispositivi/asset: **{len(devices)}**.",
        f"- Infrastruttura correlata (gateway/edge, non dispositivi operanti): **{len(related)}**.",
        "",
        "## Dispositivi e asset ammessi/operanti per il SIK",
        "",
    ]
    if operating:
        lines.extend([
            "| Record | Tipo | Dominio | Funzione operatore | Funzione corrente SIK | Connessione | Ammissione | Depth | Scheda |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ])
        for r in operating:
            depth = r["status"]["depth_granted"]
            lines.append(
                f"| `{r['record_id']}` ({r['display_name']}) | {', '.join(r['device_types'])} | "
                f"{_domains(r)} | {r['operator_function']} | {_functions(r)} | "
                f"{r['status']['sik_connection_state']} | {r['status']['technical_admission']} | "
                f"{'—' if depth is None else 'd' + str(depth)} | [record](records/{r['record_id']}.json) |"
            )
    else:
        lines.append("Nessun dispositivo o asset risulta ammesso e operante per il SIK.")
    lines.extend([
        "",
        "## Fonti catalogo e asset catalogati (aggregati)",
        "",
        "Le entry seguenti sono conteggi da query predefinite su cataloghi dichiarati aperti.",
        "I singoli dispositivi non sono stati contattati, adottati o ammessi.",
        "",
        "| Fonte / asset aggregato | Tipo | Dominio | Funzione operatore | Funzione corrente SIK | Connessione fonte | Dispositivi | Ammissione | Entry / proposte | Freschezza | Record |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |",
    ])
    for r in sources:
        aggregate = r["aggregate"]
        lines.append(
            f"| `{r['record_id']}` ({r['display_name']}) | {', '.join(r['device_types'])} | "
            f"{_domains(r)} | {r['operator_function']} | {_functions(r)} | "
            f"{r['status']['sik_connection_state']} | {r['status']['device_sik_connection_state']} | "
            f"{r['status']['technical_admission']} | {aggregate['entries']} / {aggregate['proposals']} | "
            f"{aggregate['freshness']} | [record](records/{r['record_id']}.json) |"
        )
    lines.extend([
        "",
        "## Record individuali non operanti",
        "",
    ])
    if devices:
        lines.extend([
            "| Record | Tipo | Dominio | Funzione operatore | Funzione corrente SIK | Connessione | Ammissione | Stato documentale | Scheda |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ])
        for r in devices:
            lines.append(
                f"| `{r['record_id']}` ({r['display_name']}) | {', '.join(r['device_types'])} | "
                f"{_domains(r)} | {r['operator_function']} | {_functions(r)} | "
                f"{r['status']['sik_connection_state']} | {r['status']['technical_admission']} | "
                f"{r['status']['documentary']} | [record](records/{r['record_id']}.json) |"
            )
    else:
        lines.append("Nessun record individuale di dispositivo o asset è presente.")
    lines.extend([
        "",
        "## Infrastruttura correlata",
        "",
        "Gateway ed edge computer sono elencati per contesto operativo, ma non sono",
        "conteggiati come dispositivi IoT operanti e non rendono operanti gli apparati",
        "eventualmente raggiungibili dietro di essi.",
        "",
        "| Record | Tipo | Dominio | Funzione corrente SIK | Stato esterno | Connessione SIK | Ammissione | Record |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ])
    for r in related:
        lines.append(
            f"| `{r['record_id']}` ({r['display_name']}) | {', '.join(r['device_types'])} | "
            f"{_domains(r)} | {_functions(r)} | {r['status']['external_operational_state']} | "
            f"{r['status']['sik_connection_state']} | {r['status']['technical_admission']} | "
            f"[record](records/{r['record_id']}.json) |"
        )
    lines.extend([
        "",
        "## Copertura vuota esplicita",
        "",
        "Domini senza dispositivi/asset ammessi e operanti per il SIK:",
        "",
    ])
    for domain in EMPTY_COVERAGE_DOMAINS:
        count = sum(
            1 for r in operating
            if domain in [r["primary_domain"], *r["secondary_domains"]]
        )
        lines.append(f"- {DOMAIN_LABELS[domain]}: **{count}** ammessi/operanti.")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-index", action="store_true", help="regenerate docs/devices/README.md")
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
            print(
                "index stale: run scripts/validate_device_registry.py --write-index",
                file=sys.stderr,
            )
            return 1
        print(f"ok: {len(records)} record(s), index current")
    else:
        print(f"ok: {len(records)} record(s) valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
