# SIK-NAP v0.1 — Node Admission Protocol

Stato: **proposto `adopted_experimental`**, subordinato al merge del fondatore.
Validazione **parziale**: le fasi successive alla verifica wake non sono
ancora state validate end-to-end su un nodo reale. Questo documento non
autorizza alcuna fase operativa: il suo merge non abilita switch, profili,
piani, scheduler, chiavi, registrazioni reali o capability.

## 1. Scopo e ambito

SIK-NAP definisce la sequenza con cui un nodo genAI passa dalla
registrazione documentale all'eventuale ammissione tecnica e operatività
nel kernel SIK. L'architettura è generale per i nodi genAI SIK;
l'applicazione tecnica iniziale è limitata ai nodi `associative` in
condizione C. Le altre categorie richiedono estensioni dedicate.

## 2. Separazione delle autorità

| Potere | Titolare | Strumento |
| :--- | :--- | :--- |
| Registrazione, mandato, adozione di questo protocollo, ogni decisione di fase | fondatore (merge/decisione registrata) | `records/`, `activation/decisions.json` |
| Ammissione tecnica, depth, capability, revoca nel kernel | gate SIK e ledger | kernel (`sik/`) |
| Identità tecnica e autenticazione | SIK-NAUTH (NA1 chiave, NA2 evidenze) | canale autenticato |
| Attivazione funzionale e consegna compiti | SIK-NAOP | `activation/` |

Nessuno strato sostituisce l'altro: NAOP non conia capability, il gate non
assegna compiti, NAUTH non ammette, il fondatore non bypassa il gate.

## 3. Stati distinti

Registrazione documentale, presenza di un profilo NAOP, mandato, evidenza
di wake, identità tecnica, ammissione, dwell e operatività sono stati
distinti; nessuno implica il successivo. Sul `main` al 2026-12-31:
**8 record documentali** in `records/`, **7 profili NAOP** in
`activation/profiles/` — `dotsik-exp-01` ha un record e nessun profilo:
la distinzione è strutturale, non un'omissione. Tutti gli 8 record sono
`mandate_conferred`, NA0, `not_admitted`; nessun nodo ha depth,
capability, sessione o trattato.

Tre proprietà non vanno mai fuse: capacità dimostrata, disponibilità
corrente del canale/scheduler, ammissione operativa.

## 4. Fasi

| Fase | Contenuto | Gate |
| :--- | :--- | :--- |
| 0. Registrazione documentale | Record, classificazione di provenienza, tetto depth | Merge fondatore |
| 1. Mandato | Decisione del fondatore registrata nel record | Merge fondatore |
| 2. Evidenza wake | Prova singola con criteri prefissati (§5); `wake.verified` registrato con PR separata | Decisione + PR + merge fondatore |
| 3. Riconciliazione | Coerenza tra evidenze, autorizzazioni e scheduler esterni (§6) | Esito CONSISTENT per l'uso automatico |
| 4. Validazione sintetica | Ammissione, sessione minima, quarantena, revoca e persistenza su nodo sintetico | Test verdi sul percorso reale |
| 5. Identità tecnica | NA1 chiave dedicata, NA2 dossier evidenze | Custodia dichiarata, decisione fondatore |
| 6. Ammissione reale | Registrazione nel kernel vivo a d0 standard (`read_output_quarantine` sulla quarantena del nodo), sessione minima | Gate kernel + ledger, decisione fondatore |
| 7. Dwell | Osservazione a d0; minimo procedurale del fondatore 14 giorni (il default di policy verso d1 è 1 giorno) | Report periodici |
| 8. Transizione d1 | Solo su decisione separata, valutata sulla capability reale di d1 (`tool_call`) con perimetro strumenti dichiarato | Decisione fondatore su evidenze dwell |

La revoca è una **procedura trasversale**, disponibile in ogni fase del
ciclo di vita applicabile (§8), non una fase finale.

## 5. Evidenza wake

Obbligatoria per i piani automatici che dipendono dal meccanismo di wake.
Per i nodi esclusivamente manuali: classificazione procedurale
`NOT_APPLICABLE`, motivata nella decisione di fase e conservata nel
dossier di ammissione (NA2), senza impedire l'ammissione tecnica se gli
altri requisiti sono soddisfatti. `NOT_APPLICABLE` non è un valore del
profilo JSON: il profilo resta conforme allo schema vigente (meccanismo
`human_relay` o `none`, `verified: false`, `evidence: null`), perché il
validatore accetta solo i meccanismi dichiarati in `WAKE_MECHANISMS`
(SIK-NAP-ERRATA-01).

L'evidenza è strutturata (meccanismo, `automation_id`, cadenza,
`prompt_sha256` del corpo effettivo, `verified_on`, `expires_on`,
`baseline_ref`) e dichiara i propri limiti (numerosità, verifiche
indipendenti mancanti, attestazioni retrospettive). La pausa dello
scheduler conserva l'evidenza storica e ne sospende l'utilizzo operativo
fino a riverifica; la scadenza o il cambio di corpo/cadenza/consegna la
invalidano.

Precedenti: WAKE-MUSE-01 (INCONCLUSIVE, incompatibilità motore/Windows,
PR #110/#111) e WAKE-MUSE-02 (PASS sperimentale n=1, PR #119, #121,
chiusura #123/#124, evidenza registrata con PR #128).

## 6. Riconciliazione (NAOP-RECONCILE-01)

Stati: `CONSISTENT` (evidenze, autorizzazioni e stato esterno coerenti),
`SUSPENDED` (evidenza valida, scheduler intenzionalmente sospeso),
`STALE` (evidenza scaduta o da riverificare), `DIVERGENT` (configurazione
effettiva diversa dall'attestata), `ORPHAN` (scheduler attivo senza
autorizzazione corrispondente), `UNKNOWN` (stato esterno non verificabile).
**Solo `CONSISTENT` soddisfa il requisito di riconciliazione per
l'utilizzo automatico.** Lo spegnimento di una prova copre entrambi i
lati, repository e scheduler esterno (precedente: WAKE-MUSE-02, job
esterno attivo due giorni dopo la chiusura lato repository).

## 7. Livelli di maturità dell'evidenza

Specifica, implementazione, test sintetico, validazione sperimentale,
replicazione e validazione operativa sono livelli distinti e vanno
dichiarati come tali. A oggi: fasi 0–1 documentali complete; fase 2 a
validazione sperimentale su un nodo (n=1, nessuna replicazione); fasi 3–8
a livello di specifica/proposta, con test sintetici F4 esistenti per la
fase 4 ma percorso amministrativo reale non ancora dimostrato (in
particolare l'invalidazione delle sessioni a seguito di revoca senza
intervento supplementare dell'operatore).

## 8. Revoca

La revoca nel kernel è terminale per l'identità: `revoke()` imposta
`REVOKED` e `NOT_ADMITTED` e lo stesso identificativo non è
ri-registrabile. Perciò: prova di revoca preventiva su nodo sintetico;
revoca reale solo come atto conclusivo consapevole, oppure a fine vita
del nodo; una successiva ammissione richiede nuovo identificativo/nuova
epoca di chiave. La revoca documentale/NAOP (decisioni, profili, piani,
scheduler) resta distinta dalla revoca nel kernel e va eseguita su
entrambi i piani quando applicabile.

## 9. Affidabilità e revisione incrociata

L'affidabilità è valutata **per dimensione** (funzione, compito, contesto)
su evidenze registrate; nessun punteggio scalare unico riassume un nodo.

Le revisioni che fondano un gate dichiarano provenienza e grado effettivo
di indipendenza: stesso modello o stessa istanza non contano come
revisione indipendente; la revisione incrociata tra agenti eterogenei,
con supervisione del fondatore, è la forma adottata sperimentalmente in
WAKE-MUSE-02 e nella revisione F5/NA3 (correzioni reciproche documentate
tra il nodo proponente e GPTdot).
