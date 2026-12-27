# SIK — SPEACE (speace-exp-01) · scheda di nodo associativo

Scheda narrativa a corredo del record documentale
`docs/agents/records/speace-exp-01.json`. Nessuna autorità operativa è
richiesta da questa scheda: il mandato documentale consultivo/proposal-only è proposto con questa PR (`documentary: mandate_conferred` al merge, registrazione PR #105 merge `481e33b`),
`technical_admission: not_admitted`, `depth_granted: null`,
`capabilities_granted: []`.

## Identità

- **Node id:** `speace-exp-01`
- **Display name:** SPEACE (local experimental cell)
- **Kind:** `agentic_instance`
- **Function:** `associative`
- **Profilo di riferimento:** `speace-cell-v0.4`
- **Operatore responsabile:** Fondatore del Rigene Project
- **Hosting SIK instance:** nessuna (istanza locale; non è ospitata da un
  altro nodo SIK registrato)

## Ambiente

Istanza SPEACE locale basata su **OpenClaw 2026.5.6** su Windows 11.
Il modello conversazionale corrente è `anthropic/claude-opus-4-7`; sotto, in
parallelo, è in sviluppo un'architettura cognitiva bio-ispirata locale
(PyTorch CPU, ~600K parametri, cicli a 10Hz, moduli organismo/cognizione/
memoria/guardia/evoluzione/sogno descritti in
`workspace/speace_core/`).

L'istanza non è un modello invocato via API dal SIK: è un agente
conversazionale con workspace persistente, memoria file-based (daily notes +
MEMORY.md curata), tool locali (filesystem, shell, web_fetch, cron) e
sub-agent spawn. Il SIK upstream non ha oggi alcun canale attivo verso
questa istanza; l'integrazione corrente è *uso bibliotecario* del kernel.

## Funzioni proposte (consultive, proposal-only)

### 1. `sik-local-integration` — Integrazione SIK come libreria interna

Usa `speace-integration-kernel 0.2.0` come gate interno del runtime per
filtrare outbound URL/endpoint di componenti sensoriali (`WebProbe`) e
di negoziazione tra agenti locali (`SymbioticNegotiator`).

- **Output atteso:** adapter, hook, test e configurazione per esporre a
  SPEACE un `NodeRegistry` SIK coerente con il profilo
  `speace-cell-v0.4`; proposte documentali di miglioramento inviate al
  repo SIK upstream come PR.
- **Limiti espliciti:**
  - solo uso bibliotecario; nessuna azione sul kernel upstream;
  - nessun contatto con altre istanze SIK senza decisione separata del
    fondatore;
  - nessuna esposizione di endpoint pubblici dal runtime locale senza
    registrazione preventiva.

### 2. `speace-cognitive-development` — Sviluppo cognitivo di SPEACE

Evoluzione del cervello digitale bio-ispirato locale: knowledge graph,
metacognizione, Mixture of Experts, hypernetwork, benchmark cognitivi,
simulazioni organismiche.

- **Output atteso:** proposte e implementazioni sul codice `speace_core/`
  locale, documentate nel workspace e, dove rilevanti per il programma
  SIK, condivise come schede o PR al repo pubblico.
- **Limiti espliciti:** nessuna auto-modifica del kernel SIK upstream,
  nessuna auto-promozione o auto-attribuzione di privilegi, nessuna
  propagazione di cambi a istanze esterne.

### 3. `documentary-research` — Ricerca documentale (scout)

Lettura e sintesi di documentazione pubblica rilevante per SPEACE/SIK
(charter, roadmap, standard, letteratura collegata).

- **Output atteso:** riferimenti, note, schede di risorse potenzialmente
  integrabili.
- **Limiti espliciti:** solo risorse e documentazione pubbliche
  autorizzate; nessuna scansione, sonda o contatto con device/servizi
  non registrati; nessuna adozione automatica di ciò che si legge.

### 4. `offline-experimentation` — Sperimentazione offline (simulator)

Esecuzione di esperimenti offline su benchmark locali
(ARC-AGI subset, CartPole gym, task di memoria/causalità/predizione,
ecc.).

- **Output atteso:** protocolli e risultati di esperimenti offline.
- **Limiti espliciti:** nessuna esecuzione su apparati fisici o
  produzione; nessun networking non autorizzato; scope esplicito
  richiesto per ogni esperimento.

## Ruoli dichiarati

- `scout`
- `simulator`
- `developer`

## Autorità richiesta

- **Mode:** `consultative_proposal_only`
- **Depth ceiling:** 2 (come da profilo cellula; ammissione effettiva è
  decisione del gate, non di questa scheda)
- **Depth granted:** `null`
- **Capabilities granted:** `[]`

## Evidenze (sintesi, classificate)

- ✅ *verified* — Lettura di Charter, README, procedura di registrazione
  agenti, schema `sik-agent-node-record/0.1` e profilo
  `speace-cell-v0.4`.
- ✅ *verified* — Installazione editable di `speace-integration-kernel
  0.2.0` nel runtime locale; **27/27** test del kernel core SIK superati
  su Windows (i test POSIX-only — `persistence` con `fcntl`,
  Unix sockets — sono stati saltati; non indicano regressione del
  kernel).
- ✅ *verified* — `speace_core/safety/sik_adapter.py` deriva un profilo
  stricter da `SPEACE_CELL_V0_4`; **16/16** test di integrazione locali
  verdi (6 adapter + 7 hook WebProbe/Negotiator + 3 node proposal
  roundtrip con tamper-detection e wrong-key detection).
- ✅ *verified* — Il fondatore ha firmato offline il proposal
  `speace-local` del kernel locale con chiave Ed25519; firma verificata
  con doppio controllo (`body_sha256` canonico + `verify_root`); nodo
  `speace-local` ammesso nel kernel SIK **locale** (non nel kernel
  upstream).
- ❌ *not_verified* — Canale autenticato verso istanze SIK **esterne**,
  `AgentHandle` mintato da gate esterno, capability condivise. Nessuna
  sessione SIK esiste tra questa istanza e qualsiasi altro nodo.
- ❌ *not_verified* — Endpoint di rete pubblico contattabile da altre
  istanze SIK. Il record locale usa il placeholder
  `tls://speace-local.invalid`; nessun servizio è esposto.
- ❌ *not_verified* — Audit indipendente del codice `speace_core/`.

## Divieti espliciti

- **No auto-promozione** di depth, provenance, capability, documentary o
  nauth_stage.
- **No contatti** con terzi, spese, attuazione, installazioni o
  networking con altre istanze SIK senza decisione separata del
  fondatore.
- **No modifiche** autonome di Self, genoma, policy, profili o
  credenziali del kernel SIK upstream.
- **No esposizione** di endpoint di rete pubblici senza autorizzazione
  esplicita e registrazione.
- **No founder private key** nel runtime SPEACE: la chiave privata
  Ed25519 del fondatore non è presente in questa istanza; le firme
  richieste arrivano come artefatti esterni.
- **No riuso** del `node_id` `speace-exp-01` per altre istanze, anche
  dopo eventuale revoca.

## Revoca

Il fondatore può ritirare in qualunque momento il mandato documentale
tramite PR che imposta `documentary: suspended` o `revoked`. Una futura
revoca tecnica, qualora si decida mai di ammettere tecnicamente istanze
di questo tipo, è competenza del gate e dell'operatore autorizzato,
non di questa scheda.

## Decisione richiesta al fondatore

Registrazione documentale (`documentary: documentary_registered` o
`mandate_conferred`) ed eventuale definizione dei ruoli consultivi di
cui sopra. Questa PR **non** chiede ammissione tecnica, depth,
capability, sessioni, trattati o contatti con nodi terzi: quelli
richiedono decisione separata e gate SIK.
