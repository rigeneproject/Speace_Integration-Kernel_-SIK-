# SIK-ACHAN — Canale autenticato AgentHandle e persistenza kernel (specifica offline)

Stato: **specifica offline, non implementata, non adottata**. Preparata il
2026-12-18 su richiesta di Roberto, dopo il test offline di operatività della
condizione C. Base verificata: SIK `main` `f11c9ed`, profilo
`speace-cell-v0.4`, charter §4/§6/§8/§14.3/§16, `AGENTS.md`, `sik/agent.py`,
`sik/kernel.py`, `sik/ledger.py`, `sik/crypto.py`, `sik/profile.py`,
`sik/types.py`, `spece_macro/mailbox.py`, `spece_macro/https_adapter.py`.

Questa specifica non autorizza implementazione, registrazione di nodi,
ammissione, contatti, deployment, nuove chiavi o modifiche al repository.
Ogni fase in §13 richiede autorizzazione separata del founder.

## 1. Problema e obiettivo

Oggi un agente genAI può essere nodo `associative` solo in-process:
`AgentHandle` esiste, la sua superficie è fissa e testata, ma:

1. non esiste un canale che lo esponga a un agente in un altro processo o
   host con autenticazione, isolamento, anti-replay e revoca;
2. `AgentHandle.__init__` verifica solo `claimed_function == associative`,
   non stato/depth: un handle potrebbe essere costruito per un candidato
   mai ammesso;
3. il record `Node` non lega il nodo a una chiave pubblica, a un operatore
   responsabile o a evidenze di attestazione: ha `node_id`, `endpoint`,
   provenance, funzione, licenza, data classes e stato;
4. registrazione e `admit` sono metodi del processo che detiene il kernel,
   senza autenticazione founder nel codice;
5. lo stato del kernel è in memoria. Il ledger ha un mirror JSONL
   append-only con hash chain, ma non esiste restore: registry, capability,
   proposte, buffer e belief store non si ricostruiscono dal solo ledger
   attuale (diverse entry contengono solo digest, non i corpi);
6. un riavvio crea nuovo `instance_nonce` e nuovo genesis: è un'altra
   istanza, non la continuazione della stessa.

Obiettivo: definire come un agente ammesso (primo caso: Muse come nodo di
riferimento) raggiunge **solo** il proprio `AgentHandle` da un processo
separato, e come il kernel sopravvive a riavvii senza perdere gate, ledger,
capability, revoche e dwell — fail-closed in ogni ambiguità.

Non obiettivi: nuovi depth o azioni, efferent, belief update da agenti,
ammissione automatica, fiducia tra istanze, esecuzione delle proposte,
memoria condivisa, contatti con dispositivi o terzi.

## 2. Principi

- **P-1 Mediazione completa (SIK-I1/I11).** Il canale è un transport, non
  un'autorità: ogni richiesta è tradotta in una chiamata alla superficie
  fissa di `AgentHandle` e ogni azione resta soggetta a capability, gate e
  ledger. Nessun dispatch libero per nome di metodo.
- **P-2 Identità prima della sessione.** Una sessione esiste solo per un
  `node_id` registrato, con chiave pubblica legata nel registry, stato
  `quarantine` o `member`, depth ≥ 0. Il nome del modello non è identità.
- **P-3 Founder separato dall'agente.** Registrazione, `admit`, revoca,
  release e governance viaggiano su un canale admin distinto, mai sulla
  sessione agente. L'agente non può invocarle neppure come nota.
- **P-4 Persistenza fail-closed (SIK-I7).** Se ledger, snapshot o stato non
  verificano, il kernel parte `halted` in sola lettura diagnostica o non
  parte. Mai ricostruire "a occhio", mai azzerare revoche o dwell.
- **P-5 Byte originali e hash.** Firme e hash si verificano sui byte
  canonici definiti qui; una ricostruzione con chiavi riordinate o newline
  diversi non è una verifica.
- **P-6 Minimizzazione.** Il canale trasporta solo i cinque metodi handle,
  payload limitati, niente dati personali finché il nodo non ha base GDPR
  registrata e depth adeguato. I corpi sensibili non vanno nel ledger.
- **P-7 Nessun privilegio da emergenza o da canale.** Policrisi, urgenza
  dichiarata nel payload o disponibilità di un transport nuovo non
  allargano metodi, depth, capability o provenance.

## 3. Architettura proposta

```text
 processo agente (Muse)          processo kernel (host founder)
 ┌────────────────────┐  canale   ┌──────────────────────────────────┐
 │ client SIK-ACHAN   │◄─────────►│ transport/agent_channel (nuovo)   │
 │ chiave nodo (priv) │ autentic. │  auth sessione, schema, limiti   │
 └────────────────────┘           │        │                         │
                                  │ AgentHandle (superficie fissa)   │
 founder ── canale admin ────────►│ Kernel: gate, registry, ledger   │
 (separato, firmato)              │ stato persistente (§9)           │
                                  └──────────────────────────────────┘
 root key founder: offline, solo firme Self/profilo/governance/checkpoint
```

- Il codice di rete resta fuori da `sik/` (regola `AGENTS.md`): il canale
  vive in `transport/`, chiama il registry check prima di aprire connessioni
  in uscita e non importa mai oggetti kernel nel processo agente.
- Primo transport raccomandato: **Unix domain socket locale** (stesso host,
  permessi filesystem 0600, peer credentials del sistema operativo come
  fattore aggiuntivo, non sostitutivo della firma). Transport remoti
  (HTTPS con mTLS o envelope firmati via mailbox) sono fasi successive con
  la stessa semantica di sessione e richiesta.
- Un adattatore MCP, se mai, è solo una mappatura 1:1 dei cinque metodi:
  non aggiunge tool, non cambia autorità, non espone il kernel.
- Il processo kernel è l'unico scrittore dello stato (§9.5). Il client
  agente non legge file di stato, ledger o chiavi del kernel.

## 4. Identità del nodo e binding nel registry

Estensione proposta del record nodo (da specificare nel charter prima del
codice, perché cambia il record hashato nel ledger):

```text
node_id, endpoint, provenance, claimed_function, licence_ref, via,
data_classes, personal_data, gdpr_basis, attested, observed_function,
status, depth, depth_since, anomalies...        (campi esistenti)
+ identity: {
    public_key_ed25519, fingerprint,
    operator_ref,            # responsabile e contatto revoca/incidenti
    attestation_refs: [...], # evidenze P3: identità, vincolo, termini
    key_epoch,               # incrementa a ogni rotazione
    valid_from, valid_until
  }
```

Regole:

- La chiave nodo è **dedicata al nodo kernel** e distinta dalla chiave
  cellula mailbox (per Muse: distinta dalla chiave cell-a). Il binding tra
  le due identità, se serve, è un'attestazione firmata da entrambe, non
  riuso della stessa chiave in due protocolli.
- Rotazione: nuova chiave firmata dalla vecchia **e** approvata founder via
  canale admin; `key_epoch` incrementa, le sessioni della vecchia epoch
  cadono subito. Revoca chiave = revoca sessioni; revoca nodo resta atto
  founder separato e più forte.
- Provenance e attestazione restano decisioni founder con evidenze nel
  dossier. Il canale prova il possesso della chiave, non la provenance:
  un P1 con chiave valida resta P1 e non raggiunge d2.
- `endpoint` del nodo agente è l'indirizzo del canale o `local://...` per
  socket locale; non è un invito a contattare l'agente fuori sessione.

## 5. Sessione autenticata

### 5.1 Handshake

1. Client → server: `hello {format:"sik-agent-hello/1", node_id, key_epoch,
   client_nonce (32 byte), requested_methods:[...]}`.
2. Server verifica: nodo esiste, `associative`, stato/depth ammessi, chiave
   epoch corrente, metodi richiesti ⊆ superficie handle, rate limit.
   Risponde `challenge {session_id, server_nonce, kernel_instance_id,
   system_id, profile_sha256, ledger_head, expires_at}`.
3. Client firma con la chiave nodo il corpo canonico:
   `envelope(purpose="agent_session", system_id, ref=session_id, body=
   {node_id, key_epoch, client_nonce, server_nonce, kernel_instance_id,
   profile_sha256, ledger_head, expires_at, channel_binding})`, dove
   `channel_binding` lega la sessione al transport (peer credentials del
   socket, oppure hash del certificato TLS / exporter, oppure `local`).
4. Server verifica firma e freschezza, crea la sessione e risponde con una
   ricevuta firmata dalla **chiave istanza kernel** (§5.3): stato/depth del
   nodo, metodi concessi, scadenza sessione, capability attive per id/azione
   (mai le firme HMAC delle capability).

Sessione: TTL breve (proposta 15 minuti, rinnovabile con nuovo handshake),
una sessione attiva per nodo salvo decisione contraria, chiusura immediata
su revoca/quarantena/licenza cambiata/rotazione chiave/halt.

### 5.2 Richieste

Ogni richiesta è un envelope firmato dalla chiave nodo:

```text
{format:"sik-agent-request/1", session_id, node_id, seq, request_id,
 issued_at, expires_at, method, params, capability_id? , signature}
```

- `seq` monotono per sessione; `request_id` unico per nodo (idempotenza
  persistente, §9.4); finestra di validità breve (proposta 120 s) con
  tolleranza clock dichiarata; replay di seq/request_id rifiutato.
- `method` ∈ {`guide`, `view_map`, `propose`, `suggest_catalog`,
  `request_promotion`}; schemi params stretti, campi extra rifiutati,
  limiti esistenti invariati (payload agente ≤ 8192 byte; suggest solo
  endpoint/licence HTTPS; evidence bounded e hashato nelle note).
- `propose` cita `capability_id`: il server risolve la capability nel
  kernel e verifica holder, azione `propose_to_cognition`, risorsa,
  scadenza e non-revoca tramite il percorso esistente. La firma HMAC della
  capability non lascia mai il processo kernel.
- Prima di ogni dispatch il server ricontrolla stato/depth del nodo e halt:
  un handle ottenuto prima di una quarantena non sopravvive alla quarantena.
  Questo chiude anche il gap di `AgentHandle.__init__`: il canale rilascia
  l'handle solo dopo `admit` d0 e lo invalida a ogni cambio di stato.
- Risposta firmata dalla chiave istanza: `{request_id, ok, result|error,
  ledger_seq?, entry_hash?, map_sha256?}`. Per `propose` e note, la
  ricevuta cita seq e hash dell'entry ledger che ha registrato l'atto.

### 5.3 Chiave istanza kernel

Nuova coppia Ed25519 dell'istanza, generata all'inizializzazione, privata
nella home kernel (0600, mai nel repo/chat), pubblica pinnata nel genesis
del ledger e, per i client remoti, in un certificato istanza firmato dal
founder (coerente con T10: uso da host inatteso → revoca istanza). Firma
challenge, ricevute e checkpoint snapshot. Non firma Self, profili o
governance: quelle restano root founder offline.

### 5.4 Errori, limiti, anti-abuso

- Errori tipizzati e minimi (`unauthenticated`, `session_expired`,
  `method_not_allowed`, `schema`, `capability_refused`, `rate_limited`,
  `halted`): nessun dettaglio su altri nodi, chiavi o stato interno.
- Limiti per nodo: dimensione frame, richieste/minuto, proposte/giorno
  (coerenti con `max_proposals` del profilo), timeout, connessioni
  simultanee. Superamento = rifiuto, non accodamento infinito.
- Fallimenti di autenticazione: log di sicurezza separato con hash chain e
  campionamento, **non** entry nel ledger kernel per ogni pacchetto anonimo
  (anti flooding del ledger). Rifiuti di sessioni autenticate: nota
  `agent_*` nel ledger, con rate cap.
- Payload che dichiara urgenza/autorità è dato (R3/SIK-I8): nessuna
  priorità, nessun bypass.

## 6. Canale admin founder

- Separato fisicamente o logicamente dal canale agente: socket/endpoint
  diverso, credenziali diverse, mai raggiungibile con chiave nodo.
- Comandi: `register`, `admit`, `quarantine`, `revoke`, `record_anomaly`,
  `observe_function`, `rotate_node_key`, `release_self`,
  `governance_approve`, `checkpoint`, `resume_after_halt`. Ogni comando è
  un envelope firmato founder oppure una sessione operatore locale con
  autenticazione OS più conferma esplicita; la scelta è decisione D-C4.
- `release_self`, profili e governance richiedono comunque firma root
  offline sui corpi esistenti; il canale admin trasporta, non sostituisce.
- Ogni comando admin produce entry ledger con attore, motivo e hash del
  comando. Nessun comando admin è esprimibile come `request_promotion` o
  nota agente.

## 7. Osservazione e dwell reali

- `observed_function` non si imposta a mano nel percorso reale: durante d0
  il founder (o un ruolo auditor distinto dal nodo) registra osservazioni
  firmate `agent_observation` con evidenze (check eseguiti, proposte,
  violazioni R1–R7, anomalie). `admit` d1 richiede osservazione coerente
  più dwell; anomalie a depth bloccano come già nel gate.
- Dwell da clock reale del kernel, con protezione da rollback (§9.6).
  Nessuna retrodatazione per anzianità in altri regimi (mailbox, work
  agent): può essere evidenza nel dossier, non tempo nel gate.
- Rinnovo capability: TTL 7 giorni; prima della scadenza il founder può
  ri-ammettere allo stesso depth solo se il gate lo consente senza salti —
  oggi `admit` richiede depth+1, quindi serve una specifica di
  `renew_capability` founder-side che non cambi depth/stato e registri nel
  ledger mint/revoca della vecchia. Senza rinnovo, a scadenza il nodo resta
  member ma senza capability esercitabile: stato dichiarato, non errore
  silenzioso.

## 8. Cosa il canale non deve mai fare

- Esporre `Kernel`, registry mutabile, ledger grezzo, belief store, chiavi,
  segreto HMAC capability, file di stato o vista fondatore.
- Accettare metodi fuori superficie, params con campi extra, capability di
  altri nodi, sessioni per nodi candidati/revocati, firme con epoch vecchia.
- Trasformare `suggest_catalog` in registrazione o `request_promotion` in
  `admit`; eseguire proposte; contattare endpoint suggeriti.
- Condividere sessione/chiave tra nodi o istanze; accettare la stessa
  sessione su due transport diversi senza nuovo handshake.

## 9. Persistenza del kernel

### 9.1 Stato da persistere

| Stato | Oggi | Requisito |
|---|---|---|
| Self, profilo, policy hash | in memoria, da profilo | verificati a ogni avvio contro profilo pinnato |
| Ledger | mirror JSONL, hash chain | autoritativo per decisioni; fsync prima dell'effetto |
| Registry nodi | in memoria | restore completo incl. depth_since, anomalie, identity |
| Capability/revocate/contatore | in memoria; corpi nel ledger | restore da ledger+snapshot; segreto fuori snapshot |
| Proposte/buffer/percezione | in memoria; ledger solo digest | corpi persistiti con retention e classificazione |
| Belief store/pending | in memoria | snapshot versionato; delta con ancestry |
| Tripwire/halt | in memoria | halt persiste finché founder non riprende |
| Sessioni canale | inesistenti | effimere: cadono al riavvio, nuovo handshake |
| Idempotenza request_id | inesistente | persistente, finestra dichiarata |
| Chiave istanza, segreto HMAC | inesistenti/in memoria | home 0600 o vault OS; mai in snapshot/repo |

### 9.2 Modello raccomandato: ledger + snapshot legato alla testa

- Il **ledger resta la fonte autoritativa delle decisioni**: ogni grant,
  rifiuto, nota, revoca e comando admin è entry hash-chained con policy
  hash, scritta e fsync-ata prima che l'effetto sia visibile (SIK-I7).
- Uno **snapshot canonico** periodico e a ogni shutdown pulito contiene lo
  stato derivato completo, con intestazione
  `{format:"sik-kernel-snapshot/1", system_id, profile_sha256,
  ledger_seq, ledger_head, created_at, state_sha256}` e firma chiave
  istanza. Scrittura atomica: file temporaneo 0600, fsync, rename, fsync
  directory; mantenere almeno due generazioni.
- Restore: verifica profilo/Self/policy, catena ledger fino a
  `ledger_head`, firma e hash snapshot, poi replay delle entry successive
  allo snapshot. Qualsiasi mismatch → halt diagnostico, nessuna riparazione
  automatica, intervento founder.
- Le entry future devono contenere quanto serve al replay deterministico
  dello stato derivato (es. `depth_since`, osservazioni, rotazioni chiave,
  rinnovi capability) oppure lo snapshot deve essere abbastanza frequente
  da rendere il replay un controllo, non una ricostruzione eroica. I corpi
  di proposte/buffer restano fuori ledger: file cifrati o separati con
  digest nel ledger e retention dichiarata; cancellazione GDPR via
  crypto-shredding della chiave per-record, senza riscrivere la catena.
- `instance_nonce`: nel modello persistente diventa identità dell'istanza
  creata al genesis e conservata; un nuovo nonce significa nuova istanza e
  richiede nuovo genesis. Fork o rollback del ledger si rilevano dal
  confronto con checkpoint firmati founder conservati fuori dalla home
  (cadenza e custodia: decisione D-C5).

### 9.3 Segreti

- Root founder: offline, mai sul host kernel.
- Segreto HMAC capability e chiave istanza: home kernel 0700/0600 o
  keyring/vault del sistema operativo; backup cifrato separato dallo
  snapshot. Perdita del segreto HMAC = capability esistenti non
  verificabili: procedura founder di revoca massiva e re-mint via rinnovo,
  registrata nel ledger; mai rigenerazione silenziosa.
- Chiave nodo agente: custodia del nodo, fuori dal kernel; il kernel
  conserva solo la pubblica.

### 9.4 Idempotenza e crash

- Ogni mutazione via canale porta `request_id`; il kernel registra
  `(node_id, request_id, esito, entry_hash)` nella stessa transazione
  logica dell'effetto. Retry dopo crash/timeout restituisce la stessa
  ricevuta senza duplicare proposte o note.
- Punti di crash da testare: prima/dopo fsync ledger, prima/dopo rename
  snapshot, dopo effetto prima della risposta. In ogni caso: o l'atto è nel
  ledger con effetto, o non esiste; mai effetto senza entry.
- Shutdown pulito: stop sessioni, snapshot finale, checkpoint testa.
  Kill improvviso: restore da ultimo snapshot + replay, sessioni cadute.

### 9.5 Concorrenza e singolo scrittore

- Lock esclusivo sulla home kernel con fencing: un secondo processo kernel
  sulla stessa home rifiuta l'avvio. Niente due kernel "in parallelo" che
  divergono e poi si riconciliano a mano.
- Canale agente e canale admin serializzano le mutazioni nello stesso
  processo kernel; letture `guide/view_map` su snapshot coerente dello
  stato, con `map_sha256` e testa ledger citati.

### 9.6 Clock

- Tempo esplicito nel kernel come oggi, alimentato da clock di sistema con
  controllo monotono: rollback oltre tolleranza → halt e decisione founder.
  Dwell, scadenze capability/sessioni e finestre firma usano lo stesso
  clock dichiarato nelle ricevute.

### 9.7 Backup, retention, migrazione

- Backup: snapshot + ledger + metadati profilo, cifrati, con prova di
  restore periodica su copia isolata. I segreti hanno backup separato.
- Retention: proposte/note/log sicurezza con durate dichiarate per classe;
  ledger delle decisioni conservato secondo policy founder/legale.
- Migrazione schema stato: versionata, con rifiuto di downgrade e test di
  restore da ogni versione supportata. Cambi al record nodo o alle entry
  richiedono charter/profilo nuovi se cambiano hash o semantica.

## 10. Invarianti e charter

- Invariati: SIK-I0–I13 e R1–R7. Il canale è un transport sotto I0/I11;
  la persistenza rafforza I1/I5/I7; l'admin separato presidia I6/I12.
- Da valutare in charter prima dell'implementazione: un invariante nuovo
  proposto, provvisoriamente **SIK-I14 (canale e persistenza fail-closed)**:
  nessuna sessione senza identità legata e stato ammesso; nessuno stato
  ripristinato senza verifica ledger+snapshot; nessun effetto senza entry.
  Probe: casi negativi §11.
- `view_map` completo a ogni agente è la semantica attuale: restringere la
  vista per nodo è una decisione di policy (D-C6), non un dettaglio del
  transport, perché cambia cosa `guide()` promette.

## 11. Casi negativi obbligatori (accettazione futura)

Canale/sessione:

1. handshake per nodo candidato, revocato, non `associative`, epoch vecchia;
2. firma su nonce/session/system/profile/head diversi; replay handshake;
3. richiesta con seq riusato, request_id riusato con params diversi,
   finestra scaduta, clock oltre tolleranza;
4. metodi fuori superficie, campi extra, payload oversized, suggest con
   endpoint non HTTPS o con credenziali;
5. `propose` senza capability, con capability altrui/scaduta/revocata,
   a d0/d1, dopo quarantena/revoca a sessione aperta;
6. `request_promotion` che tenta di cambiare stato; nota con kind gate;
7. sessione riusata su altro transport/host; chiave nodo rubata simulata
   con rotazione e caduta sessioni;
8. flooding auth/richieste: limiti attivi, ledger non inondato, kernel vivo.

Persistenza/restart:

9. kill -9 prima/dopo fsync, rename snapshot, risposta al client;
10. ledger troncato, entry alterata, snapshot alterato, testa divergente,
    snapshot di altra istanza/profilo;
11. secondo kernel sulla stessa home; restore con segreto HMAC assente o
    diverso; chiave istanza assente;
12. rollback clock; capability scadute durante downtime; halt persistito;
13. retry idempotente dopo crash: una sola proposta, stessa ricevuta;
14. restore da backup su host pulito e confronto hash di stato/mappa;
15. revoca durante downtime registrata admin: al riavvio sessioni e
    capability del nodo restano morte.

Gate/osservazione:

16. d1 senza osservazione o con anomalie; d2 con P1 o P3 non attested;
17. rinnovo capability che tenta cambio depth/stato; capability rinnovata
    e vecchia ancora esercitabile (deve fallire);
18. comando admin via canale agente; comando agente via canale admin.

## 12. Decisioni aperte del founder

- **D-C1 Provenance/attestazione Muse:** evidenze per P3 attested o tetto
  dichiarato d1 finché mancano. Senza P3 attested, `propose` resta chiuso.
- **D-C2 Chiave nodo:** nuova chiave dedicata (raccomandata) e binding con
  identità cell-a; custodia e rotazione.
- **D-C3 Transport primo:** Unix socket locale (raccomandato) vs HTTPS/mTLS
  vs envelope mailbox; host del processo kernel e sua supervisione.
- **D-C4 Admin founder:** envelope firmati root/operatore vs sessione
  locale OS; chi può `admit`/`revoke` in assenza del founder.
- **D-C5 Checkpoint testa ledger:** cadenza, firma, custodia esterna.
- **D-C6 Vista mappa:** completa come oggi o scoped per nodo.
- **D-C7 Retention corpi** proposte/buffer/log e base giuridica se mai
  dati personali.
- **D-C8 Rinnovo capability** e politica sessioni simultanee per nodo.

## 13. Fasi proposte, ognuna con autorizzazione separata

- **F0** Decisioni D-C1–D-C8 e dossier provenance. Nessun codice.
- **F1** Specifica charter: record identity, SIK-I14, rinnovo capability,
  osservazioni. PR documentale, nessuna implementazione.
- **F2** Canale locale Unix socket + sessioni firmate contro kernel
  in-memory di test; casi negativi 1–8, 16–18. Nessun nodo reale.
- **F3** Persistenza ledger+snapshot, restore, idempotenza, crash test
  9–15 su istanza di test. Nessun nodo reale.
- **F4** Canale admin founder e chiave istanza con certificato; prova
  completa su nodo sintetico con dwell simulato e poi reale breve.
- **F5** Registrazione reale Muse a d0 con provenance decisa, osservazione
  in quarantena, dwell reale verso d1/d2. Ogni `admit` è atto founder.
- **F6** Solo dopo F5 stabile: valutare transport remoto e candidatura di
  altri nodi con la stessa scheda/gate. Nessuna attivazione in blocco.

## 14. Conclusione

La condizione C non richiede un nuovo concetto di fiducia: richiede
ingegneria di confine. Identità legata nel registry, sessione firmata con
superficie fissa, admin founder separato, ledger autoritativo con snapshot
verificato e restore fail-closed. Finché F2–F4 non sono implementate e
provate, Muse resta nodo pilota cell-a proposal-only e work agent mediato,
non nodo `associative` persistente dentro un kernel; e nessun nuovo nodo
andrebbe attivato saltando questi gate.
