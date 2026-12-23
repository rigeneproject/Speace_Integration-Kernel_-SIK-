#!/usr/bin/env python3
"""SIK-NAOP command line. Reads and writes files only; it never touches the network or Git.

    python scripts/naop.py check                      validate switch, profiles and plans
    python scripts/naop.py status                     who is operational, and what blocks the others
    python scripts/naop.py tick                       one engine pass (does nothing while switched off)
    python scripts/naop.py start PLAN --approver NAME     start a plan by hand
    python scripts/naop.py release TASK --approver NAME   let a held result continue the chain
    python scripts/naop.py close RUN --approver NAME      stop a run
    python scripts/naop.py resume NODE --approver NAME    resume a paused node
    python scripts/naop.py pin NODE                   re-pin a profile to its record, and disable it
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
    for name in ("start", "release", "close", "resume"):
        s = sub.add_parser(name)
        s.add_argument("target")
        s.add_argument("--approver", required=True)
    sub.add_parser("pin").add_argument("target")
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
        elif args.cmd == "simulate":
            out = simulate(args.root)
        else:
            engine = Engine(args.root)
            if args.cmd == "status":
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
