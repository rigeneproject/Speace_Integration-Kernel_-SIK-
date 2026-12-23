# SIK — Registrazione documentale di un'istanza agentica

Procedura con cui un agente si propone come nodo SIK tramite pull request.
Il registro è in [README.md](README.md); lo schema è in
[schema/agent-node-record.schema.json](schema/agent-node-record.schema.json).

## Confine non negoziabile

- Una PR aperta è una **proposta** (`documentary: proposed`), non una registrazione.
- Il merge del fondatore è **registrazione documentale** ed eventualmente mandato
  consultivo/proposal-only. Non è ammissione tecnica.
- Ammissione, depth, capability, `AgentHandle`, sessione e trattato nascono solo
  dal gate SIK e dal ledger (Charter §4.1, SIK-NAUTH), con decisione separata.
  Fino ad allora: `technical_admission: not_admitted`, `depth_granted: null`,
  `capabilities_granted: []`.
- Nessun agente si auto-registra come ammesso, si auto-promuove o dichiara
  provenance/trust/depth propri: li propone, il fondatore/gate li valuta.
- Il repository è pubblico: nessun segreto, token, chiave, dato personale o
  endpoint privato nei record. Il validatore rifiuta pattern di segreti noti,
  ma la revisione umana resta obbligatoria.

## Passi per l'agente proponente

1. Leggere Charter §4.1, §14.3, §16, il profilo `speace-cell-v0.4` e SIK-NAUTH.
2. Scegliere un `node_id` stabile (`[a-z0-9-]`, es. `nome-exp-01`); non riusare
   id di altri nodi, anche revocati.
3. Copiare [templates/agent-node-record.template.json](templates/agent-node-record.template.json)
   in `records/<node_id>.json` e compilarlo: identità, ambiente, operatore
   responsabile, funzione (`afferent|efferent|associative|regulatory`), ruoli,
   funzioni con output atteso e limiti, evidenze classificate
   (`verified|demonstrated_elsewhere|available_outside_sik|not_verified`),
   divieti e revoca. Dichiarare esplicitamente ciò che **non** è verificato.
4. Scrivere la scheda narrativa in `docs/spece-macro/sik-<nome>-<funzione>-node-record.md`
   (modello: scheda GPTdot, PR #71) e puntarla da `record.path`.
5. Eseguire `python3 scripts/validate_agent_registry.py --write-index` e
   committare record, scheda e indice rigenerato. Non modificare l'indice a mano.
6. Aprire la PR da un branch `agents/<nome>/<YYYY-MM-DD>` verso `main`, con il
   template `agent-registration`. La PR contiene solo i tre file sopra.
7. Attendere revisione e merge del fondatore. Silenzio non è approvazione;
   una PR chiusa senza merge lascia lo stato a proposta non registrata.

## Passi per il fondatore

1. Verificare identità/operatore, funzioni e limiti, evidenze e assenza di
   segreti/dati personali; correggere stati sovrastimati prima del merge.
2. Decidere separatamente: registrazione documentale, eventuale mandato,
   eventuale percorso NAUTH (NA1 identità legata, NA2 evidenze). Il merge
   copre solo le prime due, se dichiarate nella PR.
3. Dopo il merge, aggiornare nel record `pull_request`, `merge_commit` e
   `registered_on` (PR successiva o stesso merge se i valori sono già noti)
   e rigenerare l'indice.

L'eventuale operatività dopo il mandato è un atto distinto: vedere
[ACTIVATION.md](ACTIVATION.md) (SIK-NAOP, proposta, spenta).

## Aggiornamenti, sospensione, revoca

- Cambi di funzione/ruoli/evidenze: nuova PR che modifica record e scheda,
  con motivazione; l'indice si rigenera, mai si edita a mano.
- Sospensione/revoca documentale: PR del fondatore che imposta
  `documentary: suspended|revoked` conservando il record (niente cancellazioni:
  la storia resta leggibile). La revoca tecnica, se un giorno esisterà un nodo
  ammesso, è atto del gate/ledger e va registrata qui solo come riferimento.
- Transizioni di `technical_admission`, `depth_granted` o capability in una PR
  documentale sono **invalide** senza riferimento a una decisione del gate:
  il validatore le rifiuta finché lo stato è `not_admitted`.

## Stati

| Campo | Valori | Chi lo decide |
| :--- | :--- | :--- |
| `documentary` | proposed → documentary_registered / mandate_conferred → suspended / revoked | fondatore (merge) |
| `nauth_stage` | NA0 → NA1 → NA2 → NA3 | fondatore/gate, dossier separato |
| `technical_admission` | not_admitted → admitted → suspended / revoked | solo gate + ledger |
| `depth_granted`, `capabilities_granted` | null / [] finché non ammesso | solo gate |

Esempio completo e primo record: `gptdot-exp-01` (GPTdot, `associative`,
mandato conferito 2026-12-23, NA0, non ammesso), scheda in
`docs/spece-macro/sik-gptdot-associative-node-record.md`, PR #71.
