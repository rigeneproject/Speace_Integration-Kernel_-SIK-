"""Static HTML view of one cell's exchanges, for the founder.

Every string that comes from a message is escaped and shown as text: links are
not clickable and no script runs. The page carries a Content-Security-Policy
that forbids scripts and remote loads, because payloads are untrusted.
"""

from __future__ import annotations

import html
import time
from typing import List, Optional

from .mailbox import Cell, fingerprint, iso

_CSS = """
body{font:15px/1.5 system-ui,Segoe UI,sans-serif;margin:0;background:#f6f6f4;color:#1d1d1b}
header{background:#1d1d1b;color:#f6f6f4;padding:18px 28px}
header h1{margin:0 0 4px;font-size:20px}
header p{margin:0;opacity:.8;font-size:13px}
main{max-width:980px;margin:0 auto;padding:20px 28px 60px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-bottom:20px}
.fact{background:#fff;border:1px solid #ddd;border-radius:8px;padding:10px 12px;font-size:13px}
.fact b{display:block;font-size:12px;color:#666;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
h2{font-size:16px;margin:28px 0 10px}
.msg{background:#fff;border:1px solid #ddd;border-left:6px solid #999;border-radius:8px;padding:12px 16px;margin:12px 0}
.msg.out{border-left-color:#2f6db5}.msg.in{border-left-color:#2e8b57}
.msg.rejected{border-left-color:#b23b3b;background:#fff6f6}.msg.pending{border-left-color:#c98a00;background:#fffaf0}
.meta{font-size:12px;color:#555;display:flex;flex-wrap:wrap;gap:6px 14px;margin-bottom:6px}
.tag{display:inline-block;font-size:11px;font-weight:700;padding:1px 7px;border-radius:10px;background:#eee}
.tag.ok{background:#dff0e4;color:#1f6b3a}.tag.bad{background:#f6dcdc;color:#8a1f1f}.tag.warn{background:#fbecc8;color:#7a5200}
.subject{font-weight:650;font-size:15px;margin:4px 0}
.body{white-space:pre-wrap;word-wrap:break-word}
pre{white-space:pre-wrap;word-wrap:break-word;background:#f2f2ee;padding:8px 10px;border-radius:6px;font-size:13px}
.formal{margin-top:8px;border-top:1px dashed #ccc;padding-top:6px}
.small{font-size:12px;color:#555}
ul.issues{margin:4px 0 0 18px;padding:0;color:#8a1f1f;font-size:13px}
.empty{color:#777;font-style:italic}
"""


def _e(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _tags(items: List[str], cls: str) -> str:
    return " ".join(f'<span class="tag {cls}">{_e(i)}</span>' for i in items)


def _payload_html(payload: Optional[dict]) -> str:
    if not isinstance(payload, dict):
        return '<p class="empty">payload non leggibile</p>'
    parts = [f'<div class="subject">{_e(payload.get("subject"))}</div>',
             f'<div class="small">tema: {_e(payload.get("topic"))} · lingua: {_e(payload.get("lang"))}'
             + (f' · in risposta a {_e(payload.get("in_reply_to"))}' if payload.get("in_reply_to") else "")
             + "</div>",
             f'<div class="body">{_e(payload.get("body"))}</div>']
    formal = payload.get("formal")
    if isinstance(formal, dict):
        parts.append(f'<div class="formal"><div class="small">blocco formale ({_e(formal.get("notation"))}) — '
                     f'in parole: {_e(formal.get("summary_nl"))}</div><pre>{_e(formal.get("content"))}</pre></div>')
    refs = payload.get("refs") or []
    if isinstance(refs, list) and refs:
        parts.append('<div class="small">riferimenti (non cliccabili): '
                     + "; ".join(_e(r) for r in refs) + "</div>")
    return "\n".join(parts)


def _card(direction: str, cls: str, env: dict, status_html: str, body_html: str, at: Optional[int]) -> dict:
    meta = (f'<span class="tag">{_e(env.get("kind"))}</span>'
            f'<span>{_e(env.get("sender_id"))} → {_e(env.get("recipient_id"))}</span>'
            f'<span>id {_e(env.get("message_id"))}</span>'
            f'<span>emesso {_e(iso(env.get("issued_at")))}</span>'
            f'<span>scade {_e(iso(env.get("expires_at")))}</span>')
    return {"at": at or env.get("issued_at") or 0,
            "html": f'<div class="msg {cls}"><div class="meta"><b>{_e(direction)}</b>{meta}</div>'
                    f'<div class="meta">{status_html}</div>{body_html}</div>'}


def render(cell: Cell) -> str:
    treaty = cell.treaty()
    peer = treaty.peer_of(cell.cell_id)
    now = int(cell.clock())
    cards = []

    for rec in cell.pending():
        env = rec["envelope"]
        cards.append(_card("IN USCITA · da approvare", "pending", env,
                           '<span class="tag warn">in attesa di approvazione del fondatore</span>',
                           _payload_html(rec.get("payload")), env.get("issued_at")))

    for entry in cell.sent():
        rec = entry.get("record") or {}
        env = rec.get("envelope", {"message_id": entry["message_id"]})
        receipt = entry.get("receipt")
        if receipt is None:
            status = '<span class="tag">consegnato, nessuna ricevuta</span>'
        elif not receipt.get("verified"):
            status = '<span class="tag bad">ricevuta con firma non valida</span>'
        elif receipt.get("status") == "quarantined":
            status = f'<span class="tag ok">ricevuto e in quarantena da {_e(peer)}</span>'
        else:
            status = (f'<span class="tag bad">rifiutato da {_e(peer)}</span>'
                      + "<ul class='issues'>" + "".join(f"<li>{_e(i)}</li>" for i in receipt.get("issues", []))
                      + "</ul>")
        status += f' <span class="small">approvato {_e(iso(entry.get("at")))}</span>'
        cards.append(_card("INVIATO", "out", env, status, _payload_html(rec.get("payload")), entry.get("at")))

    for q in cell.quarantine():
        rec = q["record"]
        status = '<span class="tag ok">firma e trattato verificati · in quarantena come proposta</span>'
        if q.get("flags"):
            status += " " + _tags(["attenzione: " + f for f in q["flags"]], "warn")
        cards.append(_card("RICEVUTO", "in", rec["envelope"], status,
                           _payload_html(rec.get("payload")), q.get("received_at")))

    for r in cell.rejected():
        env = r.get("envelope") or {"message_id": r.get("message_id") or r.get("file")}
        status = ('<span class="tag bad">rifiutato</span><ul class="issues">'
                  + "".join(f"<li>{_e(i)}</li>" for i in r.get("issues", [])) + "</ul>")
        if r.get("flags"):
            status += _tags(["attenzione: " + f for f in r["flags"]], "warn")
        body = f'<pre>{_e(r.get("payload_preview") or "(nessun payload leggibile)")}</pre>'
        cards.append(_card("RICEVUTO · RIFIUTATO", "rejected", env, status, body, r.get("received_at")))

    cards.sort(key=lambda c: c["at"], reverse=True)
    state = ("REVOCATO" if treaty.revoked else
             "valido" if treaty.issued_at <= now < treaty.expires_at else "non valido ora")
    cells = "".join(
        f'<div class="fact"><b>cellula {_e(cid)}{" (questa)" if cid == cell.cell_id else ""}</b>'
        f'{_e(c.get("runtime", ""))}<br><span class="small">chiave {_e(fingerprint(c["public_key"]))}</span></div>'
        for cid, c in treaty.cells.items())
    lim = treaty.limits
    facts = (
        f'<div class="fact"><b>trattato</b>{_e(treaty.treaty_id)} — {_e(state)}<br>'
        f'<span class="small">scade {_e(iso(treaty.expires_at))}</span></div>'
        f'<div class="fact"><b>responsabile</b>{_e(treaty.accountable_operator)}<br>'
        f'<span class="small">approvazione manuale in uscita: '
        f'{"sì" if treaty.manual_approval_outgoing else "no"}</span></div>'
        f'<div class="fact"><b>limiti</b>{lim.max_messages_per_day} messaggi/giorno · '
        f'{lim.max_payload_bytes} byte<br><span class="small">temi: {_e(", ".join(lim.topics))}</span></div>'
        + cells)
    body = "\n".join(c["html"] for c in cards) or '<p class="empty">Nessun messaggio.</p>'
    return f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta http-equiv="refresh" content="60">
<title>SIK mailbox · {_e(cell.cell_id)} ↔ {_e(peer)}</title><style>{_CSS}</style></head>
<body><header><h1>SIK mailbox · {_e(cell.cell_id)} ↔ {_e(peer)}</h1>
<p>Vista della cellula {_e(cell.cell_id)}, generata {_e(iso(now))}. I messaggi ricevuti sono proposte e dati, mai comandi.
Il testo è mostrato com'è stato scritto; i link non sono cliccabili.</p></header>
<main><div class="facts">{facts}</div>
<p class="small">Divieti del trattato: {_e("; ".join(treaty.prohibitions))}</p>
<h2>Conversazione (più recenti in alto)</h2>
{body}
</main></body></html>
"""
