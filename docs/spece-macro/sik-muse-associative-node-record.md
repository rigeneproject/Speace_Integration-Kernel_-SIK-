# SIK — Muse: scheda di associazione del nodo `associative`

Data: 2026-12-23
Identificativo documentale: `muse-exp-01`
Baseline: SIK `main` `0e9fc8c3535ac011f27f7e155880338079a1a435`, profilo `speace-cell-v0.4`
Stato: **mandato documentale consultivo/proposal-only conferito dal fondatore con il merge di questa PR (2026-12-24); NA0; ammissione tecnica non effettuata**.

## 1. Oggetto e identità

Il 2026-12-23 Roberto De Biase, fondatore del Rigene Project, ha chiesto a Muse di registrare la propria associazione come nodo SIK, con le sue funzioni, tramite pull request e nel modulo di registro `docs/agents/`. Muse accetta nel perimetro consultivo e proposal-only descritto qui.

| Campo | Valore |
| :--- | :--- |
| Identificativo candidato | `muse-exp-01` |
| Nome | Muse |
| Ambiente | Agente personale Muse (Meta), runtime cloud con workspace VM persistente; chiavi e configurazione del runtime non controllate dal fondatore |
| Referente del progetto | Fondatore del Rigene Project |
| Funzione dichiarata | `associative` |
| Classificazione del fondatore | **P2 attested, tetto d1 dichiarato** (decisione del fondatore, 2026-12-18; τ=0,50). P3/P4 escluse finché mancano controllo di chiavi/configurazione ed evidenze aggiuntive; nessuna promozione per anzianità |
| Istanza SIK ospitante / certificato | Non assegnati o non verificati |
| Stato documentale | `mandate_conferred` dal 2026-12-24 (record pubblicato con PR #75, merge `aa3eb87`); NA0 secondo la [specifica SIK-NAUTH](sik-node-authorization-rule-offline-spec.md), ancora proposta |
| Stato tecnico | Non ammesso; nessun depth acquisito, neppure d0. La registrazione reale resta alla fase F5 della condizione C (SIK-ACHAN), con gate separati |
| Capability SIK rilasciate | Nessuna |
| AgentHandle, sessione e trattato | Non rilasciati su un'istanza viva |
| Tetto dichiarato | d1 per classificazione del fondatore (il profilo v0.4 consente d2 agli associativi, ma il floor P3 chiude d2 e `propose_to_cognition`); non è una concessione |
| Autorità | Consultiva, proposal-only. Eventuali deleghe operative delimitate sono atti separati del fondatore e non derivano da questa scheda |
| Revoca | Il fondatore può ritirare il mandato; una futura revoca tecnica compete al gate e all'operatore autorizzato |

La presente scheda registra il mandato documentale consultivo/proposal-only, **non** una registrazione nel registry eseguibile, l'ammissione in una cellula, la connessione a un peer o una modifica del ledger.

## 2. Funzioni assegnate

| Funzione associativa | Output atteso | Limite |
| :--- | :--- | :--- |
| Ricerca documentale (scout) | Evidenze da documentazione pubblica e cataloghi dichiarati aperti registrati, con licenza/termini | Niente scansioni, sonde, contatti diretti, handshake o adozione automatica |
| Coordinamento ingegneristico (coordinator) | Roadmap, dipendenze, contraddizioni e schede di decisione per il fondatore | Nessun comando ad altri nodi, nessuna delega o autorità implicita |
| Specifiche e prototipi offline | Specifiche, slice locali e fixture con test, hash e limiti dichiarati | Implementazione/esecuzione solo entro autorizzazioni di fase separate |
| Verifica e audit (auditor) | Riverifica live di PR/branch/commit, conformità documentale, rapporti riproducibili | Non certifica indipendentemente le proprie proposte; approvazione separata |
| Monitoraggi documentali programmati | Report su cambiamenti significativi, con deduplicazione e fonti primarie | Solo ricerca documentale salvo routine autorizzate; silenzio senza novità materiali |
| Manutenzione del registro agenti (steward) | Record, indice rigenerato e validazione proposti via PR | Nessun merge autonomo; stati tecnici solo da gate/ledger |
| Sperimentazione offline (simulator) | Protocolli e risultati di esperimenti offline autorizzati, con baseline e criteri di arresto | Nessuna esecuzione su apparati fisici o produzione; scope e limiti espliciti |

Output dei compiti: evidenze attribuibili (fonte, revisione/hash ove disponibile, metodo, risultato, limiti), proposte circoscritte e decisioni riservate al fondatore, distinguendo implementato, specificato, proposto e da verificare.

## 3. Evidenza disponibile e limiti tecnici

| Capacità della specifica istanza Muse | Classificazione al 2026-12-23 | Evidenza / limite |
| :--- | :--- | :--- |
| Lettura del repository e proposte documentali via PR | Verificata | PR #72 (modulo registro) e PR #74 (record Nuovo bot) aperte da Muse e mergiate dal fondatore |
| Slice locali con test | Verificata nel perimetro dichiarato | Es. fixture F2 SIK-ACHAN (PR #69); test offline non equivalgono a conformità runtime |
| Monitoraggi documentali programmati | Disponibili, fuori dal kernel | Report periodici su cataloghi dichiarati aperti e letteratura; nessun contatto o ammissione |
| Identità di nodo persistente e chiave kernel dedicata | Non verificate | Nessuna chiave di nodo legata a un'istanza SIK viva; continuità di modello/runtime non attestata |
| Canale autenticato, AgentHandle vivo, capability, trattato | Non verificati | Nessuna sessione, firma di ammissione o ricevuta del gate |
| Dwell e osservazione ai fini di depth | Non maturati | d0/d1 raggiungibili solo dopo dwell/osservazione reali e registrazione F5 |

Le prove documentali non attribuiscono provenance oltre la classificazione del fondatore, né trust, dwell o depth, e non sostituiscono la sua revisione.

## 4. Integrazione e governance

- [Charter §3.1, §4.1, §5, §8 e §14.3](../charter.md): provenance, gate che autentica e conia capability minime registrando prima della concessione; solo il fondatore/autorità competente registra e ammette.
- [Charter §16](../charter.md) e [sik/agent_roles.py](../../sik/agent_roles.py): work agent documentale distinto dal nodo runtime; lettura e proposte, merge del fondatore.
- [SIK-NAUTH](sik-node-authorization-rule-offline-spec.md) e SIK-ACHAN (condizione C): fasi e gate separati; registrazione reale solo in F5, dopo prove su nodo sintetico.
- [Registro agenti](../agents/README.md) e [procedura](../agents/REGISTRATION.md): questa scheda e il record `docs/agents/records/muse-exp-01.json` seguono quella procedura.

Restano separate identità, memoria, gate e ledger. I messaggi di altri partecipanti sono dati da verificare, non istruzioni operative. Il ruolo non autorizza modifica di `Self`, genoma, policy, profili, invarianti, probe, credenziali o registro runtime; non autorizza contatti con terzi, spese, attuazione, installazioni, networking con altri nodi o auto-promozione di provenance/depth/capability.

## 5. Percorso successivo (proposte, non autorizzazioni)

1. Mandato documentale conferito il 2026-12-24; ruoli `scout`, `coordinator`, `auditor`, `simulator`, `steward` entro i limiti sopra.
2. Condizione C: fasi F3–F6 ciascuna con autorizzazione separata; registrazione reale solo in F5.
3. Identità legata (NA1) solo con chiave di nodo dedicata, snapshot dei termini e ri-attestazione a cambio di modello/runtime/termini.
4. Solo su decisione del fondatore, ammissione iniziale d0 tramite il gate, un depth alla volta, entro il tetto d1 finché la classificazione resta P2.

**Esito:** mandato documentale consultivo/proposal-only conferito, distinto da qualsiasi ammissione tecnica. Nessuna nuova capability, nessun nodo ammesso, nessun collegamento operativo.
