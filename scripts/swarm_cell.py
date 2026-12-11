"""Command line for one proposal-only swarm cell (pilot mailbox).

The cell home (key, treaty, quarantine) defaults to ~/.speace/<cell-id>, or
$SPEACE_CELL_HOME. The mailbox is a local folder, for the pilot a clone of a
private Git repository: run `git pull` before `poll` and `git push` after
`approve`; this script never touches the network.

    python scripts/swarm_cell.py init --cell-id cell-b --runtime "Claude Code (Opus 5.5)"
    python scripts/swarm_cell.py treaty-template --treaty-id ... --operator Roberto \\
        --cell cell-a=<hex>="Muse (muse.ai)" --cell cell-b=<hex>="Claude Code"
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox install-treaty treaty.json
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox compose --kind ANNOUNCE \\
        --topic sik-architecture-review --subject "..." --body-file body.md
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox pending
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox approve <id> --approver Roberto
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox poll
    python scripts/swarm_cell.py --cell-id cell-b --mailbox ../mailbox view
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from spece_macro.mailbox import Cell, SwarmMessageKind, default_home, fingerprint, treaty_template  # noqa: E402
from spece_macro.mailbox_view import render  # noqa: E402


def _cell(args) -> Cell:
    if not args.mailbox:
        sys.exit("--mailbox is required for this command")
    return Cell(_home(args), Path(args.mailbox))


def _home(args) -> Path:
    return Path(args.home) if args.home else default_home(args.cell_id)


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to cp1252
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cell-id", default="cell-b")
    p.add_argument("--home")
    p.add_argument("--mailbox")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init"); s.add_argument("--runtime", required=True)
    s = sub.add_parser("treaty-template")
    s.add_argument("--treaty-id", required=True); s.add_argument("--operator", required=True)
    s.add_argument("--days", type=int, default=14)
    s.add_argument("--cell", action="append", required=True, help="id=public_hex=runtime")
    s = sub.add_parser("install-treaty"); s.add_argument("path")
    sub.add_parser("status")
    s = sub.add_parser("compose")
    s.add_argument("--kind", required=True, choices=[k.value for k in SwarmMessageKind])
    s.add_argument("--topic", required=True); s.add_argument("--subject", required=True)
    s.add_argument("--body-file", required=True); s.add_argument("--lang", default="it")
    s.add_argument("--ref", action="append", default=[]); s.add_argument("--in-reply-to")
    s.add_argument("--formal-file"); s.add_argument("--notation"); s.add_argument("--summary")
    sub.add_parser("pending")
    s = sub.add_parser("approve"); s.add_argument("message_id"); s.add_argument("--approver", required=True)
    s = sub.add_parser("discard"); s.add_argument("message_id")
    sub.add_parser("poll")
    s = sub.add_parser("view"); s.add_argument("--out")
    args = p.parse_args(argv)

    if args.cmd == "init":
        public = Cell.init(_home(args), args.cell_id, args.runtime)
        print(json.dumps({"cell_id": args.cell_id, "public_key": public,
                          "fingerprint": fingerprint(public), "home": str(_home(args))}, indent=2))
        return 0
    if args.cmd == "treaty-template":
        cells = {}
        for spec in args.cell:
            cid, pub, runtime = spec.split("=", 2)
            cells[cid] = {"public_key": pub, "runtime": runtime}
        print(json.dumps(treaty_template(args.treaty_id, args.operator, cells,
                                         now=int(time.time()), days=args.days), indent=2, ensure_ascii=False))
        return 0

    cell = _cell(args)
    if args.cmd == "install-treaty":
        t = cell.install_treaty(json.loads(Path(args.path).read_text(encoding="utf-8")))
        print(f"treaty {t.treaty_id} installed; peer {t.peer_of(cell.cell_id)}")
    elif args.cmd == "status":
        t = cell.treaty()
        print(json.dumps({"cell_id": cell.cell_id, "fingerprint": fingerprint(cell.public_hex),
                          "treaty": t.treaty_id, "revoked": t.revoked, "expires_at": t.expires_at,
                          "pending": len(cell.pending()), "sent": len(cell.sent()),
                          "quarantined": len(cell.quarantine()), "rejected": len(cell.rejected())}, indent=2))
    elif args.cmd == "compose":
        payload = {"lang": args.lang, "topic": args.topic, "subject": args.subject,
                   "body": Path(args.body_file).read_text(encoding="utf-8"), "refs": args.ref}
        if args.in_reply_to:
            payload["in_reply_to"] = args.in_reply_to
        if args.formal_file:
            payload["formal"] = {"notation": args.notation,
                                 "content": Path(args.formal_file).read_text(encoding="utf-8"),
                                 "summary_nl": args.summary or ""}
        print(cell.compose(SwarmMessageKind(args.kind), payload))
    elif args.cmd == "pending":
        for rec in cell.pending():
            e = rec["envelope"]
            print(f'{e["message_id"]}  {e["kind"]}  → {e["recipient_id"]}  {rec["payload"]["subject"]}')
    elif args.cmd == "approve":
        print(cell.approve(args.message_id, args.approver))
    elif args.cmd == "discard":
        cell.discard(args.message_id)
    elif args.cmd == "poll":
        for r in cell.poll():
            print(json.dumps(r.__dict__, ensure_ascii=False))
        out = cell.home / "view.html"
        out.write_text(render(cell), encoding="utf-8")
        print(f"view: {out}")
    elif args.cmd == "view":
        out = Path(args.out) if args.out else cell.home / "view.html"
        out.write_text(render(cell), encoding="utf-8")
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
