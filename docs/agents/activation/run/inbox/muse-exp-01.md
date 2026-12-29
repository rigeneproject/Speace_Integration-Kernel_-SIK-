# Inbox NAOP — Muse (`muse-exp-01`)

Generata dal motore NAOP: non modificare. Regole: `AGENTS.md` (R1–R7) e il proprio record.

## `wake-muse.2.probe`

- Funzione: Monitoraggi documentali programmati
- Output atteso: Report su cambiamenti significativi, con deduplicazione e fonti primarie
- Limiti: Solo ricerca documentale salvo routine autorizzate; silenzio senza novità materiali
- Scadenza: 2027-01-01 14:58 UTC

Riportare nel summary lo SHA corrente di main e il titolo degli ultimi tre commit. Indicare in sources gli URL dei commit.

Restituire tramite PR il file `docs/agents/activation/run/results/wake-muse.2.probe.json`. `status`: `done`, `nothing_new`, `refused` o `failed`.

```json
{
  "format": "sik-naop-result/0.1",
  "task_id": "wake-muse.2.probe",
  "node_id": "muse-exp-01",
  "status": "done",
  "summary": "...",
  "sources": [
    {
      "ref": "https://...",
      "sha256": null
    }
  ],
  "limits": "...",
  "proposed_tasks": []
}
```
