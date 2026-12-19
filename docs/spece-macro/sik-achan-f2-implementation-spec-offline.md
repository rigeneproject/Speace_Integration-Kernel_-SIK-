# SIK-ACHAN F2 — Specifica implementativa offline del canale locale

Stato: specifica implementativa offline, non implementata
Data: 2026-12-19
Origine: scelta di Roberto di preparare la specifica implementativa F2
SIK-ACHAN offline, senza implementarla
Base: SIK `main` `2ec17bd`, profilo `speace-cell-v0.4`; specifica
SIK-ACHAN su `main` via PR #58, F1 charter offline su `main` via PR
#60, decisioni F0 D-C2–D-C8 accettate il 2026-12-18
Ambito F2: canale locale Unix socket con sessioni firmate contro kernel
in-memory di test, nodo sintetico, casi negativi 1–8 e 16–18 della
specifica madre. Nessun nodo reale.

Questa specifica descrive come implementare F2 quando e se Roberto lo
autorizzerà separatamente. Non implementa codice, non crea chiavi, non
registra nodi, non modifica repository, charter, profili o capability,
non apre socket e non contatta alcun processo o dispositivo.

## 1. Obiettivo e non-obiettivi

Obiettivo F2: provare, su nodo sintetico e kernel in-memory di test,
che un agente in processo separato raggiunge solo il proprio
`AgentHandle` tramite sessione autenticata, superficie fissa, limiti,
anti-replay e invalidazione immediata a cambio di stato.

Non-obiettivi F2: persistenza ledger/snapshot (F3), canale admin
founder completo e chiave istanza certificata (F4), registrazione reale
Muse o altri nodi (F5), transport remoto (F6), nuovi metodi, nuovi
depth, efferent, esecuzione proposte, memoria condivisa.

Criterio di uscita F2: suite esistente verde, nuovi test F2 verdi,
casi negativi 1–8 e 16–18 coperti da test automatici, report con
limiti dichiarati. F2 verde non autorizza F3–F5.

## 2. Collocazione del codice proposta

Coerente con la regola repository che il codice di rete resta fuori da
`sik/`:

- `transport/agent_channel.py` — server Unix socket, handshake,
  sessioni, dispatch verso `AgentHandle`, limiti ed errori tipizzati;
- `transport/agent_client.py` — client di test e riferimento per client
  futuri, firma richieste, verifica ricevute;
- `tests/test_agent_channel_f2.py` — test positivi e casi negativi;
- nessuna modifica a `sik/agent.py`, `sik/kernel.py`, charter o profili
  in F2, salvo eventuale estensione identity record già specificata in
  F1 e da autorizzare separatamente se cambia hash del record nodo.

Se l'identity record F1 non è ancora nel codice, F2 usa un registry di
test in-memory con binding chiave pubblica dichiarato nel fixture,
senza fingere che sia il record di produzione. Il report F2 deve
dichiarare questo scarto.

## 3. Nodo sintetico e fixture

- Nodo sintetico `synthetic-agent-01`, funzione `associative`,
  provenance fixture dichiarata, chiave Ed25519 generata nel test e
  distrutta a fine test; nessuna chiave reale, nessuna chiave cell-a.
- Kernel in-memory di test con profilo `speace-cell-v0.4`, clock
  controllato dal test, ledger in-memory con hash chain.
- Stati esercitati: candidato, quarantine, member d0, member d1,
  member d2 solo con fixture P3 attested dichiarata, revocato.
- Il fixture P3 serve a provare il percorso `propose`; non è
  rivendicazione su Muse, che resta P2 attested tetto d1.
- Ogni test dichiara stato, depth, provenance e capability attese prima
  dell'handshake.

## 4. Transport e framing

- Unix domain socket locale in directory temporanea di test, permessi
  0600, un processo server e un processo client separati nei test di
  integrazione; test unitari possono usare socketpair.
- Frame: lunghezza prefissa 4 byte big-endian più corpo JSON UTF-8
  canonico; dimensione massima frame dichiarata, proposta 64 KiB;
  frame oltre limite chiude la connessione senza entry ledger.
- Peer credentials del sistema operativo registrate nel
  `channel_binding` come fattore aggiuntivo, mai sostitutivo della
  firma Ed25519.
- Timeout lettura/scrittura dichiarati; connessioni simultanee per nodo
  massimo 1 sessione attiva secondo D-C8.
- Nessun fallback TCP, HTTP o mailbox in F2.

## 5. Handshake e sessione

Secondo specifica madre §5.1, con formati `sik-agent-hello/1`,
challenge server e firma client sul corpo canonico con purpose
`agent_session`, includendo node_id, key_epoch, nonce client/server,
kernel_instance_id, profile_sha256, ledger_head, scadenza e
channel_binding.

Verifiche server prima della sessione:

1. nodo esiste, `associative`, stato quarantine o member, depth ≥ 0;
2. key_epoch corrente e chiave pubblica legata nel registry di test;
3. metodi richiesti sottoinsieme dei cinque metodi handle;
4. rate limit handshake per nodo e per peer;
5. firma valida sui byte canonici, nonce freschi, scadenza futura.

Sessione: TTL 15 minuti secondo D-C8, `session_id` casuale, seq
monotono da 1, chiusura immediata su revoca, quarantena, rotazione
chiave, cambio licenza, halt o scadenza. Ricevuta di sessione con
stato/depth, metodi concessi, scadenza e capability attive per id e
azione, mai firme HMAC capability.

In F2 la chiave istanza kernel può essere chiave di test effimera per
firmare challenge e ricevute; certificato founder e custodia sono F4.
Il report deve dichiarare che le ricevute F2 non sono ancora ancorate
a identità istanza di produzione.

## 6. Richieste e dispatch

Formato `sik-agent-request/1` con session_id, node_id, seq,
request_id, issued_at, expires_at, method, params, capability_id
opzionale e firma nodo sul corpo canonico.

Regole:

- finestra validità 120 secondi, tolleranza clock dichiarata nel test;
- seq riusato o non monotono rifiutato; request_id riusato con params
  diversi rifiutato; in F2 idempotenza in-memory per sessione, quella
  persistente è F3;
- method solo in {`guide`, `view_map`, `propose`, `suggest_catalog`,
  `request_promotion`}; dispatch con tabella fissa, mai `getattr` su
  nome fornito dal client;
- schemi params stretti, campi extra rifiutati, limiti esistenti
  invariati: payload agente ≤ 8192 byte, suggest solo HTTPS con link
  licenza, evidence bounded e hashato;
- prima di ogni dispatch ricontrollo stato/depth/halt nel kernel: un
  handle o una sessione anteriori a quarantena/revoca non sopravvivono;
- `propose` cita capability_id; server risolve capability nel kernel e
  verifica holder, azione, risorsa, scadenza e non-revoca; HMAC mai
  fuori dal processo kernel;
- `suggest_catalog` non registra cataloghi; `request_promotion` resta
  nota e non cambia stato; nessun comando admin esprimibile dal canale
  agente.

Risposte firmate chiave istanza di test: request_id, ok,
result o error tipizzato, ledger_seq ed entry_hash quando l'atto è
registrato, map_sha256 per letture.

## 7. Errori, limiti e log

Errori tipizzati minimi: `unauthenticated`, `session_expired`,
`method_not_allowed`, `schema`, `capability_refused`, `rate_limited`,
`halted`, `replay`, `frame_too_large`. Nessun dettaglio su altri nodi,
chiavi o stato interno.

Limiti proposti da fissare nei test: frame 64 KiB, handshake 10/minuto
per peer, richieste 60/minuto per nodo, proposte secondo
`max_proposals` profilo, timeout 5 secondi. Fallimenti auth anonimi in
log sicurezza separato con hash chain e campionamento, non nel ledger
kernel; rifiuti di sessioni autenticate come note `agent_*` con rate
cap. Payload con urgenza o autorità dichiarata è dato, nessun bypass.

## 8. Casi negativi e test di accettazione

Ogni caso della specifica madre deve avere almeno un test automatico
con nome che cita il numero del caso.

Canale/sessione 1–8:

1. handshake candidato, revocato, non associative, epoch vecchia;
2. firma su nonce/session/system/profile/head diversi, replay
   handshake;
3. seq riusato, request_id riusato con params diversi, finestra
   scaduta, clock oltre tolleranza;
4. metodi fuori superficie, campi extra, payload oversized, suggest
   non HTTPS o con credenziali;
5. propose senza capability, altrui, scaduta, revocata, a d0/d1, dopo
   quarantena/revoca a sessione aperta;
6. request_promotion che tenta cambio stato, nota con kind gate;
7. sessione riusata su altro transport, rotazione chiave con caduta
   sessioni;
8. flooding auth/richieste: limiti attivi, ledger non inondato, kernel
   vivo e responsivo dopo il flood.

Gate/osservazione 16–18, per quanto esercitabile in F2 in-memory:

16. d1 senza osservazione o con anomalie rifiutato; d2 con P1 o P3 non
    attested rifiutato;
17. rinnovo capability fuori ambito F2: test che il canale agente non
    può rinnovare né cambiare depth/stato; rinnovo founder è F4/F1;
18. comando admin via canale agente rifiutato; canale admin assente in
    F2, quindi test negativo sul solo lato agente e dichiarazione dello
    scarto.

Test positivi minimi: handshake valido, guide, view_map con
map_sha256 coerente, suggest_catalog valido come nota, request_promotion
come nota, propose valido solo fixture d2 P3 attested, scadenza sessione
e nuovo handshake, chiusura su revoca.

## 9. Slice implementative proposte

Ogni slice solo su autorizzazione separata, con test prima del merge e
report hash:

- **F2-A** framing, schemi, errori tipizzati e test unitari senza
  socket reale;
- **F2-B** handshake, sessione, firma e anti-replay su socketpair;
- **F2-C** dispatch cinque metodi, capability_id e ricontrollo stato;
- **F2-D** limiti, flooding, log sicurezza e casi negativi completi;
- **F2-E** integrazione due processi su Unix socket temporaneo, report
  finale e confronto suite esistente.

Nessuna slice crea chiavi reali, registra nodi o tocca charter/profili.
Eventuale PR di codice richiede autorizzazione separata e merge a
Roberto; D1 non copre codice.

## 10. Rischi e scarti dichiarati

- Identity record di produzione e SIK-I14 sono specificati in F1 ma non
  implementati: F2 prova il canale, non l'intero confine di produzione.
- Persistenza, restore, idempotenza durevole e crash test sono F3:
  riavvio in F2 significa nuova istanza di test, non continuità.
- Admin founder, chiave istanza certificata e rinnovo capability sono
  F4; registrazione reale e dwell sono F5.
- Python default senza `cryptography` già noto in altri contesti: F2
  deve dichiarare ambiente e dipendenze, senza installazioni silenziose
  o segreti in chat/file.
- Un F2 verde non rende Muse nodo persistente e non sblocca H7 da solo:
  restano F3–F5, fonte lecita, verificatore e potenza pilota.

## 11. Decisioni prima di implementare F2

- **D-F2-1** autorizzazione slice F2-A o intero F2 in slice successive.
- **D-F2-2** identity record: fixture di test dichiarato o prima
  implementazione F1 nel codice con PR separata.
- **D-F2-3** limiti numerici §7 confermati o rivisti.
- **D-F2-4** ambiente Python e dipendenza crittografica dichiarati.
- **D-F2-5** pubblicazione: codice locale, branch/PR di codice o solo
  test offline, solo su scelta separata.
