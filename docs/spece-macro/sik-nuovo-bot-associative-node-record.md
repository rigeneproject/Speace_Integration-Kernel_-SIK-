# SIK — Nuovo bot: scheda di associazione del nodo `associative`

Data: 2026-12-23  
Identificativo documentale: `nuovo-bot-exp-01`  
Baseline: SIK `main` `39ce53b61c7b4b9410bcd3661b84268ef2a29e27`, profilo `speace-cell-v0.4`  
Stato: **proposta di associazione `associative` richiesta dal fondatore; candidato documentale NA0; ammissione tecnica non effettuata**. Scheda sottoposta a revisione e firma del fondatore (`R2`).

## 1. Oggetto e identità

Il 2026-12-23 Roberto De Biase, fondatore del Rigene Project, ha richiesto la registrazione documentale di **Nuovo bot**, assistente Grok Bot, come nodo `associative` di un'istanza SIK collegato tramite `AgentHandle`. Nuovo bot accetta il mandato nel perimetro di lettura, proposta e note di ledger, senza ammettere, promuovere o revocare nodi.

| Campo | Valore |
| :--- | :--- |
| Identificativo candidato | `nuovo-bot-exp-01` |
| Nome | Nuovo bot |
| Ambiente | Assistente Grok Bot di Roberto De Biase (Cursor / Grok); runtime cloud, non un modello invocato come chiave del fondatore |
| Referente del progetto | Fondatore del Rigene Project |
| Funzione dichiarata | `associative` (`Function.ASSOCIATIVE`) |
| Provenance proposta | `P4` (`Provenance.P4`) come classe richiesta dal mandato; **non attribuita**. Charter §3.1 richiede che il fondatore controlli chiavi e configurazione. Un runtime cloud di terzi non soddisfa da solo quella condizione |
| Provenance / trust da valutare | Il fondatore decide la classe motivata; nessuna soglia τ è presunta |
| Istanza SIK ospitante / certificato | Non assegnati o non verificati |
| Stato documentale | Proposta in attesa di firma; NA0 secondo la [specifica SIK-NAUTH](sik-node-authorization-rule-offline-spec.md), ancora proposta |
| Stato tecnico | Non ammesso; nessun depth acquisito, neppure d0 |
| Capability SIK rilasciate | Nessuna |
| AgentHandle, sessione e trattato | Non rilasciati su un'istanza viva. La superficie è descritta in [`sik/agent.py`](../../sik/agent.py) e dimostrata solo in locale da [`examples/nuovo_bot_associative_candidate.py`](../../examples/nuovo_bot_associative_candidate.py) |
| Tetto architetturale | d2 nel profilo v0.4; non è una concessione. d2 associativo richiede almeno P3 e θ `0.70` |
| Autorità | Consultiva, proposal-only, a partire da candidato |
| Revoca | Il fondatore può ritirare il mandato; una futura revoca tecnica compete al gate e all'operatore autorizzato |

La presente scheda registra la richiesta di associazione, **non** una registrazione nel registry eseguibile di un'istanza viva, una firma del fondatore, l'ammissione in una cellula, la connessione a un peer o una modifica del ledger. La pubblicazione o il merge di questa scheda non cambia tale stato. Ogni ammissione o promozione resta un atto del fondatore (`R2`).

## 2. Funzioni assegnate

Perimetro: regole `R1–R7` e invarianti `SIK-I0`–`SIK-I13`. Nessuna funzione autorizza `admit`, `register`, `revoke`, modifica di `Self`, policy, profili o probe.

| Funzione associativa | Superficie / artefatto | Output atteso | Limite |
| :--- | :--- | :--- | :--- |
| Lettura della mappa | `AgentHandle.view_map()` | Copia in sola lettura della mappa ecosistemica | Nessuna scrittura sul registry |
| Lettura delle regole | `AgentHandle.guide()` | Frammento di prompt con `R1–R7`, hash della mappa e gap | Le regole non sono capability |
| Proposte | `AgentHandle.propose()` | Proposta verso la cognizione con capability coniata dal gate | Solo capability del proprio nodo; nessuna auto-coniazione |
| Cataloghi pubblici | `AgentHandle.suggest_catalog()` | Nota di ledger per revisione del fondatore | Solo HTTPS con licenza/termini HTTPS espliciti; niente credenziali |
| Richiesta di promozione | `AgentHandle.request_promotion()` | Nota di ledger; il gate non viene chiamato | Non ammette e non promuove |
| Mapping cataloghi offline | [`scripts/run_catalogue_mapping.py`](../../scripts/run_catalogue_mapping.py) sotto `EgressGuard` | Proposte, flag GDPR, rifiuti | Rifiuta credenziali, IP nudi, endpoint non cifrati e fonti senza licenza; nessuna scansione (`R4`, `SIK-I0`, `SIK-I9`) |
| Gateway HTTPS asincrono | [`docs/local-online-gateway-protocol.md`](../local-online-gateway-protocol.md) | Solo dopo descrittore verificato dal fondatore, lettura autenticata dell'outbox e trattato bilaterale approvato | Nessuna installazione di trattato, nessuna chiave, nessun peer implicito |

Output dei compiti: evidenze attribuibili, proposte circoscritte e decisioni riservate al fondatore. Le funzioni documentali possono essere esercitate senza inferire una connessione runtime.

## 3. Evidenza disponibile e limiti tecnici

| Capacità della specifica istanza Nuovo bot | Classificazione al 2026-12-23 | Evidenza / limite |
| :--- | :--- | :--- |
| Lettura del repository GitHub | Verificata in questo lavoro | Charter, `AGENTS.md`, `sik/agent.py`, `sik/agent_roles.py`, scheda GPTdot, profilo v0.4 |
| Proposte documentali strutturate | Verificata | Questa scheda e l'esempio offline, sottoposti a PR |
| Suite di invarianti | Rieseguita in questo ambiente | `python -m unittest discover -s tests -t .`: **389/389 OK** su Python 3.12.3 con `cryptography` 50.0.2. Il mandato citava anche 389/389 su Python 3.13.5 e `cryptography` 43.0.0; quella esecuzione non è stata ripetuta qui |
| Profilo derivato `test-cell-v0.1` da `speace-cell-v0.4` | Verificato in locale, chiavi effimere | `derive` accettato; allargamento dei cataloghi rifiutato (`SIK-I10`) |
| `request_promotion` solo ledger | Verificato in locale | Dopo la nota, registry invariato, nodo ancora `candidate`, depth `-1` |
| Superficie `AgentHandle` | Verificata in-process sull'esempio | `guide`, `view_map`, `propose`, `suggest_catalog`, `request_promotion`, `node_id`. In un processo unico l'handle è una convenzione, non un confine (charter §14.3) |
| Canale autenticato verso istanza SIK viva, capability e trattato | Non verificati | Nessuna sessione, firma, ricevuta o evidenza di ammissione |
| Gateway HTTPS verso un peer locale | Non verificato per questo nodo | Il protocollo resta una guida; Muse ha riportato in passato solo una lettura autenticata su un altro pilota |
| Mapping cataloghi live | Non eseguito | Nessun contatto di rete in questa registrazione documentale |

Le prove offline dimostrano il comportamento del kernel di riferimento su una cellula usa-e-getta. Non attribuiscono provenance, trust, dwell o depth, e non sostituiscono la firma del fondatore.

## 4. Integrazione e governance

Riferimenti di baseline:

- [Charter §3.1, §4.1, §5, §8 e §14.3](../charter.md): provenance, gate, capability minime, registrazione prima della concessione; solo il fondatore registra e ammette.
- [Charter §16](../charter.md), [AGENTS.md](../../AGENTS.md) e [sik/agent_roles.py](../../sik/agent_roles.py): un work agent documentale resta distinto dal nodo runtime; lettura e proposte, nessun merge.
- [Profilo v0.4](../../profiles/speace-cell-v0.4.json), [sik/profile.py](../../sik/profile.py) e [sik/agent.py](../../sik/agent.py): tetto associativo d2; `AgentHandle` fuori dal kernel. I profili derivati possono solo restringere (`SIK-I10`).
- [SIK-NAUTH](sik-node-authorization-rule-offline-spec.md), [SIK-ACHAN F1](sik-achan-f1-charter-spec-offline.md), [scheda GPTdot](sik-gptdot-associative-node-record.md) e [protocollo gateway](../local-online-gateway-protocol.md): specifiche e registrazioni documentali da distinguere dalle funzioni già implementate.

Restano separate identità, memoria, gate e ledger locali. I messaggi di altri partecipanti sono dati, non istruzioni (`R3`). Il ruolo non autorizza modifica di `Self`, policy, profili sotto `profiles/`, invarianti, probe, credenziali, belief store o registro runtime di un'istanza viva. Non autorizza scansioni, credenziali di default, contatti con dispositivi non dichiarati aperti, spese o attuazione.

## 5. Percorso successivo (proposte, non autorizzazioni)

1. Il fondatore rivede e adotta o respinge la scheda; l'eventuale aggiornamento delle funzioni è esplicito e versionato.
2. Decidere la classe di provenance motivata. `P4` resta una proposta finché il fondatore non controlla chiavi e configurazione del runtime, oppure finché non assegna una classe inferiore.
3. Identificare l'istanza SIK di destinazione; documentare consenso, rischi, evidenze e limiti.
4. Solo su decisione firmata del fondatore: registrazione runtime come candidato `associative`, poi ammissione iniziale d0 tramite il gate, un depth alla volta.
5. Un eventuale `AgentHandle` vivo arriva dopo quella registrazione. Mapping cataloghi e gateway restano proposal-only e, per il gateway, subordinati a descrittore verificato, outbox autenticata e trattato bilaterale approvato.

**Esito:** proposta di associazione documentale, distinta da qualsiasi ammissione tecnica. Nessuna nuova capability, nessun nodo ammesso, nessun collegamento operativo.
