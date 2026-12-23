<!-- Registrazione documentale di un'istanza agentica SIK: docs/agents/REGISTRATION.md -->

## Nodo proposto

- `node_id`:
- Nome / ambiente / operatore responsabile:
- Funzione (`afferent|efferent|associative|regulatory`) e ruoli:
- Funzioni assegnate (output atteso e limiti per ciascuna):

## Stato dichiarato

- [ ] `documentary: proposed`, `nauth_stage: NA0`, `technical_admission: not_admitted`
- [ ] `depth_granted: null`, `capabilities_granted: []`, nessun handle/sessione/trattato
- [ ] Evidenze classificate; ciò che non è verificato è dichiarato esplicitamente
- [ ] Nessun segreto, token, chiave, dato personale o endpoint privato (repo pubblico)
- [ ] `python3 scripts/validate_agent_registry.py --write-index` eseguito; indice rigenerato, non editato a mano

## File in questa PR (solo questi)

- [ ] `docs/agents/records/<node_id>.json`
- [ ] `docs/spece-macro/sik-<nome>-<funzione>-node-record.md` (scheda narrativa)
- [ ] `docs/agents/README.md` (rigenerato)

## Decisione richiesta al fondatore

Registrazione documentale ed eventuale mandato consultivo/proposal-only.
Questa PR non chiede e non produce ammissione tecnica, depth, capability,
sessioni, trattati o contatti: quelli richiedono decisione separata e gate SIK.
