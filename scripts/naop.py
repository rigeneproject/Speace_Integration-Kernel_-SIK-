#!/usr/bin/env python3
"""SIK-NAOP command line. Reads and writes files only; it never touches the network or Git.

    python scripts/naop.py check                      validate switch, profiles and plans
    python scripts/naop.py status                     who is operational, and what blocks the others
    python scripts/naop.py tick                       one engine pass (fail-closed reload/lock even while switched off)
    python scripts/naop.py start PLAN --approver NAME     start a plan by hand
    python scripts/naop.py approve TASK --approver NAME   approve one proposed hop
    python scripts/naop.py release TASK --approver NAME   let a held result continue the chain
    python scripts/naop.py close RUN --approver NAME      stop a run
    python scripts/naop.py resume NODE --approver NAME    resume a paused node
    python scripts/naop.py provenance TASK --pr N --commit SHA --merged-at ISO --approver NAME
                                                          record merged-PR provenance of a result
                                                          (--merged-at needs a timezone, e.g. Z;
                                                          --result-sha256 optional if the result
                                                          file is already on disk)
    python scripts/naop.py stop --approver NAME [--node NODE | --plan PLAN]
                                                          close runs and empty inboxes, also while off
    python scripts/naop.py pin NODE                   re-pin a profile to its record, and disable it
    python scripts/naop.py checkpoint-migrate --approver NAME
                                                          one-time legacy run-ledger checkpoint baseline
    python scripts/naop.py simulate                   offline simulation with synthetic nodes
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sik.canonical import sha256_canonical  # noqa: E402
from sik_naop.config import ACTIVATION, RECORDS, Config, ConfigError  # noqa: E402
from sik_naop.engine import Engine  # noqa: E402
from sik_naop.simulator import simulate  # noqa: E402


def parse_merged_at(value: str) -> int:
    """ISO 8601 merge time to epoch seconds; a timezone is mandatory.

    A naive timestamp would silently be read in the operator's local zone,
    so it is refused instead of guessed.
    """
    import datetime
    try:
        merged = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ConfigError(f"--merged-at is not ISO 8601: {value!r}") from exc
    if merged.tzinfo is None or merged.utcoffset() is None:
        raise ConfigError("--merged-at must carry a timezone (e.g. 2026-12-24T10:00:00Z)")
    try:
        return int(merged.timestamp())
    except (OverflowError, OSError, ValueError) as exc:
        raise ConfigError(f"--merged-at is out of range: {value!r}") from exc


def pin(root: Path, node_id: str) -> None:
    path = root / ACTIVATION / "profiles" / f"{node_id}.json"
    if not path.exists():
        raise ConfigError(f"no profile for {node_id}")
    profile = json.loads(path.read_text(encoding="utf-8"))
    record = json.loads((root / RECORDS / f"{node_id}.json").read_text(encoding="utf-8"))
    profile.update(record_sha256=sha256_canonical(record), enabled=False, decision=None, expires_on=None)
    path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to cp1252
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=ROOT)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "status", "tick"):
        sub.add_parser(name)
    for name in ("start", "approve", "release", "close", "resume"):
        s = sub.add_parser(name)
        s.add_argument("target")
        s.add_argument("--approver", required=True)
    prov = sub.add_parser("provenance")
    prov.add_argument("target")
    prov.add_argument("--pr", type=int, required=True)
    prov.add_argument("--commit", required=True)
    prov.add_argument("--merged-at", required=True,
                      help="ISO 8601 with timezone, e.g. 2026-12-24T10:00:00Z")
    prov.add_argument("--result-sha256",
                      help="SHA-256 of the merged result bytes; computed from the "
                           "result file when omitted and the file is on disk")
    prov.add_argument("--approver", required=True)
    stop = sub.add_parser("stop")
    stop.add_argument("--approver", required=True)
    stop.add_argument("--node")
    stop.add_argument("--plan")
    sub.add_parser("pin").add_argument("target")
    cm=sub.add_parser("checkpoint-migrate"); cm.add_argument("--approver", required=True); cm.add_argument("--expected-ledger-sha256", default="")
    sub.add_parser("simulate")
    args = p.parse_args(argv)
    now = int(time.time())
    try:
        if args.cmd == "check":
            config = Config.load(args.root)
            out = {"ok": True, "enabled": config.enabled, "profiles": len(config.profiles),
                   "plans": len(config.plans)}
        elif args.cmd == "pin":
            pin(args.root, args.target)
            out = {"pinned": args.target, "enabled": False}
        elif args.cmd == "checkpoint-migrate":
            out = Engine.migrate_checkpoint(args.root, args.approver, args.expected_ledger_sha256)
        elif args.cmd == "simulate":
            out = simulate(args.root)
        else:
            engine = Engine(args.root, allow_expired=args.cmd in {"status", "stop"})
            if args.cmd == "provenance":
                merged = parse_merged_at(args.merged_at)
                engine.record_provenance(args.target, args.pr, args.commit, merged,
                                         args.approver, now,
                                         result_sha256=args.result_sha256)
                out = engine.tick(now)
            elif args.cmd == "stop":
                out = engine.stop(args.approver, now, node=args.node, plan=args.plan)
            elif args.cmd == "status":
                out = engine.status(now)
            elif args.cmd == "tick":
                out = engine.tick(now)
            else:
                getattr(engine, args.cmd)(args.target, args.approver, now)
                out = engine.tick(now)
    except (ConfigError, OSError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
