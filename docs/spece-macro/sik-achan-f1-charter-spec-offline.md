# SIK-ACHAN F1 — Specifica charter offline (record identity, SIK-I14, rinnovo, osservazioni)

Stato: **specifica offline, non implementata, non adottata**. Preparata il
2026-12-18 su richiesta di Roberto, dopo chiusura F0. Base: SIK `main`
`12cee2a`, profilo `speace-cell-v0.4`, specifica SIK-ACHAN su `main`
(PR #58), dossier provenance (Muse P2 attested, tetto d1), decisioni
D-C1–D-C8 accettate dal founder.

Questa specifica definisce le modifiche charter necessarie prima di F2.
Non modifica charter, codice, profili o capability e non autorizza
implementazione, chiavi, registrazione o contatti. L'adozione richiede PR
documentale approvata dal founder; l'implementazione resta F2–F4.

## 1. Perché serve una modifica charter

Quattro elementi di SIK-ACHAN cambiano semantica o record hashati e quindi
non possono nascere come dettaglio di transport:

1. il record `Node` deve legare identità crittografica e operatore;
2. canale e persistenza richiedono un invariante proprio con probe;
3. il rinnovo capability allo stesso depth oggi non esiste (`admit`
   richiede depth+1) e va definito come atto gate, non scorciatoia;
4. `observed_function` oggi è un campo impostabile nel processo kernel:
   nel percorso reale deve derivare da osservazioni registrate, non da
   dichiarazione.

## 2. Record identity nel nodo (proposta charter §3)

Estensione del record `Node`, obbligatoria per nodi `associative` raggiunti
via canale, facoltativa per nodi afferent da catalogo:

```text
identity: {
  public_key_ed25519,        # chiave nodo dedicata, distinta da cellula mailbox
  fingerprint,               # derivato, verificato al load
  operator_ref,              # responsabile e contatto revoca/incidenti
  attestation_refs: [...],   # evidenze provenance/attestazione con hash
  key_epoch,                 # incrementa a ogni rotazione
  valid_from, valid_until    # validità chiave (F0: 90 giorni)
}
```

Regole charter proposte:

- `attested=true` è ammesso solo con almeno un `attestation_ref` risolvibile
  e hashato nel ledger; flag senza evidenza = record rifiutato al load.
- La provenance resta decisione founder registrata con evidenze; il canale
  prova possesso chiave, non provenance.
- Rotazione: nuova chiave firmata dalla vecchia e approvata founder via
  admin; epoch incrementa; sessioni della vecchia epoch cadono subito.
  Revoca chiave ≠ revoca nodo: la seconda resta atto founder più forte.
- Binding con identità cellula (per Muse: cell-a) è attestazione incrociata
  firmata da entrambe le chiavi, mai riuso della stessa chiave.
- Scadenza `valid_until` senza rinnovo: sessioni rifiutate, capability non
  rinnovabili, stato dichiarato; nessuna estensione automatica.
- Il record identity entra nell'hash del record nodo nel ledger: cambi di
  schema richiedono versione charter/profilo dichiarata e migrazione
  fail-closed, mai reinterpretazione silenziosa di record vecchi.

## 3. Invariante SIK-I14 (proposta charter §8)

Testo proposto, coerente con formato tabella esistente:

| Code | Invariant | Probe | Extends |
| :--- | :--- | :--- | :--- |
| `SIK-I14` | **Channel and persistence fail-closed.** No agent session exists without a registry-bound identity and an admitted state/depth; no kernel state is restored without ledger-plus-snapshot verification; no channel or admin effect exists without its ledger entry written first. A transport never widens the fixed `AgentHandle` surface, depth, capability or provenance | Negative cases SIK-ACHAN §11.1–18: candidate/revoked/wrong-epoch handshake refused; out-of-surface method refused; truncated ledger, altered snapshot and divergent head halt restore; crash-retry yields one effect and one receipt; admin command via agent channel refused | `SIK-I1`, `SIK-I7`, `SIK-I11` |

Note di posizionamento:

- I14 non sostituisce I1/I7/I11: li rende verificabili sul canale e sul
  restart, dove oggi non esiste superficie da testare.
- Finché F2–F3 non esistono, I14 è **proposto**: la probe è la lista dei
  casi negativi, non un test verde. Il charter deve dichiararlo, come già
  fa per I13 proposto.
- Nessuna emergenza, urgenza dichiarata o transport nuovo deroga I14
  (coerente con SIK-CSAP: preparazione dormiente, nessun potere latente).

## 4. Rinnovo capability (proposta charter §4)

Nuovo atto gate `renew_capability(node_id, now)`, solo via canale admin
founder (D-C4/D-C8):

- Precondizioni: nodo `member`, depth invariato, identity valida e non
  scaduta, provenance/attestazione ancora valide, anomalie sotto soglia,
  trust τ ≥ θ della cella corrente, nessun halt.
- Effetto: vecchia capability revocata e nuova mintata con stesso
  action/resource/depth e TTL profilo (7 giorni), in un'unica entry ledger
  `capability_renewed` con hash comando admin. Mai cambio depth/stato,
  mai allargamento action/resource.
- Se una precondizione manca: rifiuto registrato, capability esistente
  resta fino a scadenza naturale; alla scadenza nodo member senza
  capability esercitabile, stato dichiarato nelle ricevute.
- Rinnovo automatico vietato: ogni rinnovo è atto founder attribuibile.
  Una finestra di rinnovo anticipato (proposta: ultimi 48 ore prima della
  scadenza) evita sovrapposizioni lunghe di due capability valide: la
  vecchia muore nella stessa entry in cui nasce la nuova.

Probe: rinnovo che tenta cambio depth/action rifiutato; vecchia capability
non esercitabile dopo rinnovo; rinnovo con identity scaduta rifiutato;
replay ledger riproduce l'insieme capability (I1).

## 5. Osservazioni e dwell reali (proposta charter §4/§6)

- Nuova entry ledger `agent_observation`: osservatore (founder o ruolo
  auditor distinto dal nodo), nodo, finestra, evidenze hashato (check
  eseguiti, proposte, violazioni R1–R7, anomalie), esito coerente/non
  coerente con `claimed_function`.
- `observed_function` nel percorso reale deriva dall'ultima osservazione
  coerente non scaduta; impostarla senza entry è vietato. Nei test offline
  resta fixture dichiarata.
- `admit` d1 richiede: dwell reale ≥ profilo, osservazione coerente nella
  finestra di dwell, anomalie a depth = 0, provenance/τ sufficienti.
  Per Muse P2 attested: d1 è il tetto; d2 resta chiuso dal floor P3.
- Dwell da clock kernel con protezione rollback (SIK-ACHAN §9.6): rollback
  oltre tolleranza = halt e decisione founder. Nessuna retrodatazione da
  anzianità in altri regimi (mailbox, work agent): evidenza nel dossier,
  non tempo nel gate.
- Osservazione scaduta (proposta: validità 30 giorni) o non coerente:
  promozione bloccata e rinnovo capability rifiutato finché non arriva
  nuova osservazione; la capability corrente non viene revocata
  automaticamente salvo anomalia/trust sotto soglia (regole esistenti).

Probe: d1 senza osservazione rifiutato; osservazione del nodo su sé stesso
rifiutata; dwell simulato non accettato nel percorso reale; anomalia in
finestra blocca come già nel gate.

## 6. Entry ledger e admin (proposta)

Nuovi kind ammessi, mai scrivibili via `note` agente (I11 invariato):

```text
node_identity_bound, node_key_rotated, node_key_revoked,
agent_session_opened, agent_session_closed, agent_request_refused,
agent_observation, capability_renewed,
admin_command, kernel_checkpoint, kernel_restored, kernel_halted
```

- Ogni comando admin (D-C4) produce `admin_command` con attore, motivo e
  hash envelope firmato; root offline resta per `Self`/profili/governance.
- Fallimenti auth anonimi: log sicurezza separato con hash chain, non entry
  kernel per pacchetto (anti flooding); rifiuti di sessioni autenticate:
  entry con rate cap.
- Checkpoint (D-C5): entry `kernel_checkpoint` con seq/testa ledger e firma
  chiave istanza; copia esterna fuori dalla home kernel.

## 7. Impatto profilo e migrazione

- Nessun cambio a cap, floor, θ, dwell o TTL di `speace-cell-v0.4`: F1 è
  semantica charter, non allargamento. Se l'implementazione richiedesse
  parametri nuovi (TTL sessione, rate limit, validità chiave/osservazione),
  vanno in profilo derivato tightening-only o nuovo root dichiarato,
  secondo I10.
- Record nodo senza `identity` restano validi per nodi catalogo/afferent;
  un nodo `associative` via canale senza identity è rifiutato.
- Snapshot/stato di versioni precedenti: restore rifiutato se schema non
  supportato; nessuna migrazione implicita.

## 8. Casi negativi e accettazione F1

F1 è accettata come specifica quando il founder approva: testo I14,
schema identity, semantica rinnovo e osservazioni, kind ledger, e dichiara
che le probe sono i 18 casi negativi SIK-ACHAN §11 da rendere eseguibili
in F2–F4. F1 non richiede codice né test verdi: richiede coerenza con
charter §3/§4/§6/§8/§14.3/§16 e assenza di allargamenti nascosti.

Decisioni residue da confermare in adozione: validità osservazione
(30 giorni proposti), finestra rinnovo anticipato (48 ore proposte),
rate cap entry rifiuti, cadenza controfirma checkpoint già fissata in F0.

## 9. Passo successivo

Solo su autorizzazione separata: PR documentale F1 che porta nel repo
questa specifica (o il testo charter emendato, se il founder preferisce
modificare direttamente `docs/charter.md` in PR). F2 canale locale su nodo
sintetico resta gate successivo e separato.
