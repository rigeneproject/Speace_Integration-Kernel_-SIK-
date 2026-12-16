# SIK-REL — Specifica offline del grafo relazioni tra dialoghi/cellule

Stato: proposta documentale, non implementata  
Data: 2026-12-16  
Riferimento esterno: `draft-manyfolks-agentproto-arch-01` (proposta IETF individuale, non adottata)  
Ambito: offline/proposal-only; nessun contatto, capability, memoria condivisa o esecuzione

## 1. Obiettivo

Conservare una memoria verificabile delle relazioni tra attività, dialoghi,
envelope e cellule SIK senza fondere memorie cognitive, autorità o contenuti.
Il grafo risponde a: chi ha proposto cosa, in continuazione/sostituzione/
aggregazione di cosa, sotto quale trattato, con quali ricevute, revoche ed esiti.

Principio centrale: **relazione ≠ autorità, correlazione ≠ accesso,
provenienza ≠ verità, aggregazione ≠ consenso**.

## 2. Invarianti

1. Ogni cellula conserva operatore, identità, memoria, gate, ledger,
   quarantena, budget e veto propri.
2. Un arco non concede lettura del dialogo referenziato, tool, capability,
   ammissione, pagamento o esecuzione.
3. `delegated-from` è un'asserzione da verificare contro trattato/grant/
   ancestry; da solo non prova delega.
4. Trattati non transitivi: archi A→B e B→C non creano autorità A→C.
5. Nessun contesto condiviso multiparte di default; eventuali estratti sono
   envelope proposal-only minimizzati, classificati e approvati.
6. Revoca, scadenza, kill switch e veto locale prevalgono su archi e code.
7. Aggregazione conserva provenienza e dissenso; nessuna maggioranza crea
   verità, trust scalare o autorizzazione.
8. Dati personali e contenuti sensibili restano fuori dal grafo federato;
   solo ID opachi, hash, tipi, stati e metadati necessari.

## 3. Nodi

Tipi proposti:

- `cell`, `operator`, `treaty`, `dialog`, `envelope`, `proposal`,
  `receipt`, `claim`, `evidence`, `decision`, `revocation`, `checkpoint`.

Campi minimi nodo:

- `node_id` opaco stabile, `node_type`, `owner_cell_id`;
- `created_at`, `expires_at` quando applicabile;
- `content_hash` sui byte originali o canonici dichiarati;
- `treaty_id`, `profile_hash`, `classification`;
- `status`: `proposed|quarantined|accepted_proposal|rejected|expired|revoked|superseded`;
- firma della cellula proprietaria; controfirma operatore/fondatore se richiesta.

Il contenuto resta nella cellula proprietaria. Il grafo federato contiene solo
riferimenti e hash, salvo envelope esplicitamente approvati per condivisione.

## 4. Archi tipizzati

Arco minimo:

- `edge_id`, `from_node`, `to_node`, `relation_type`;
- `asserted_by_cell`, `asserted_at`, `treaty_id`;
- `evidence_hashes`, `grant_id`/`ancestry_hash` quando rilevante;
- `visibility`: `local|treaty_peers|public_metadata`;
- `status`: `asserted|corroborated|contested|retracted|expired|revoked`;
- firma asserente; firma corroborante opzionale della controparte;
- `authorises_execution=false`, `grants_access=false`.

Relazioni iniziali:

| Tipo | Semantica SIK | Non implica |
|---|---|---|
| `delegated-from` | dialogo/envelope asserito come originato da delega precedente | delega valida o autorità |
| `continuation-of` | attività continua lavoro precedente, anche dopo handoff | terminazione o trasferimento memoria |
| `replaces` | nuovo nodo sostituisce scopo del precedente | cancellazione storia o revoca automatica |
| `aggregated-from` | sintesi combina risultati di più nodi | consenso, verità o voto |
| `responds-to` | risposta proposal-only a request/provide | accettazione |
| `receipt-for` | ricevuta firmata per envelope/relazione | approvazione contenuto |
| `contests` | contestazione puntuale con evidenze | falsificazione definitiva |
| `revokes` | revoca firmata secondo trattato | autorità oltre scope revocante |
| `derived-from` | claim/documento derivato da evidenza | validità scientifica |

Estensioni solo versionate, con semantica, direzione, cardinalità, privacy e
test negativi dichiarati.

## 5. Livelli di evidenza dell'arco

- R0: asserzione locale non firmata — solo debug locale.
- R1: asserzione firmata dalla cellula asserente.
- R2: corroborazione firmata della controparte o ricevuta `/2` coerente.
- R3: verifica indipendente contro trattato, grant, ancestry, hash e ledger.
- R4: replica/audit indipendente su fixture o record reali approvati.

Il livello descrive evidenza della relazione, non fiducia nella cellula né
verità del contenuto.

## 6. Verifica e accettazione

Al sink/gate, prima di registrare un arco come corroborato:

1. formato canonico, limiti dimensione/profondità/fan-out;
2. firme, identità, incarnazioni e trattato attivo;
3. hash nodi e binding a envelope/payload;
4. grant/ancestry/revoca secondo SIK-REV quando vi è delega;
5. direzione e cardinalità del tipo relazione;
6. cicli: vietati per `delegated-from`, `continuation-of`, `replaces`;
   `aggregated-from` deve essere DAG;
7. timestamp/sequenze monotone e replay;
8. classificazione dati e minimizzazione;
9. veto locale e budget;
10. esito e motivi registrati nel ledger.

Esiti: `record_asserted`, `record_corroborated`, `quarantine`, `contest`,
`reject`, `expired`, `revoked`, `cycle_detected`, `ancestry_mismatch`.

## 7. Query consentite

Solo su metadati visibili al richiedente:

- lineage di un envelope/proposta;
- discendenti aggregati e fonti;
- archi contestati/revocati;
- ricevute mancanti;
- attività sostituite ma ancora referenziate;
- conflitti di provenienza;
- checkpoint e divergenze tra grafi locali.

Query vietate di default: ricostruzione memoria cognitiva altrui, profilazione
operatore, inferenza dati personali, trust/fitness scalare, ranking globale
cellule, accesso contenuto tramite arco.

## 8. Sincronizzazione federata futura

Solo sotto trattato separato:

- scambio append-only di archi firmati proposal-only;
- checkpoint con root hash del sotto-grafo visibile;
- anti-rollback con sequenze per cellula;
- divergenze conservate come `contested`, mai fuse automaticamente;
- ritrattazioni e revoche propagate con priorità;
- retention e cancellazione metadati secondo classificazione e legge;
- nessun relay può ammettere archi, stabilire verità o concedere accesso.

## 9. Integrazione concettuale SIK

- Mailbox: envelope `ANNOUNCE/REQUEST/PROVIDE`, pending, ricevute `/2` e
  quarantena diventano nodi; risposte e ricevute archi tipizzati.
- EXP-AGENT-02: baseline, critica, revisione e valutazione collegabili senza
  condividere contenuti prima delle fasi previste.
- SIK-REV: `delegated-from` valido solo con grant/ancestry/revoca verificati.
- SIK-OSM/SEM: memoria esperienziale e genealogia semantica restano locali;
  nel grafo solo hash, relazioni e stati claim.
- Federazione simbiotica: mappa collaborazioni tra mini-sistemi senza fusione
  memoria/autorità; blocchi FED-MAP restano separati.
- Profili di dominio SIK-IND 6.0: delega intra-organizzazione, handoff di
  turno, sostituzione asset, aggregazione multi-impianto; invarianti IND
  (fail-safe locale, T0/T1 locali) restano fuori dal grafo.

## 10. Matrice test offline proposta

Positivi: lineage lineare; handoff continuation; replaces con storia conservata;
aggregazione DAG con dissenso; ricevuta corroborante; checkpoint coerente.

Negativi obbligatori:

1. arco che tenta concedere accesso/esecuzione;
2. `delegated-from` senza grant o con antenato revocato;
3. ciclo delega/continuazione/sostituzione;
4. aggregazione ciclica o fonte mancante;
5. firma asserente/controparte alterata;
6. hash nodo o payload diverso;
7. trattato scaduto/revocato o non transitivo;
8. replay arco/checkpoint e rollback;
9. contesto condiviso con dati personali non classificati;
10. maggioranza che tenta promuovere claim/autorizzazione;
11. query che ricostruisce memoria altrui;
12. fan-out/profondità oltre limiti;
13. relazione sconosciuta o semantica cambiata senza versione;
14. ritrattazione ignorata da peer;
15. divergenza grafi fusa automaticamente;
16. arco pubblico con metadati sensibili.

Metriche: falsi corroborati = 0 nei negativi; precisione lineage; archi
contestati; ricevute mancanti; dimensione metadati; tempo verifica; divergenze
rilevate; zero accessi/capability/contatti indotti dal grafo.

## 11. Decisioni aperte

- formato ID dialogo compatibile ADID o ID SIK separato;
- serializzazione canonica e root hash checkpoint;
- visibilità default e retention;
- autorità di ritrattazione/revoca per tipo arco;
- limiti profondità/fan-out per profilo;
- relazione con AgentBridge/A2A/SLIM e DID;
- criteri per simulatore offline e fixture sintetiche;
- verifica licenza/termini prima di adozione esterna.

## 12. Non-obiettivi

Nessuna implementazione, modifica kernel/charter/profili/trattati, contatto
AgentProto/AGNTCY, registrazione directory, memoria condivisa, delega reale,
pagamento, attuazione o ammissione automatica deriva da questo documento.
