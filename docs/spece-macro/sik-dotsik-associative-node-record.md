# SIK — dotsik: scheda di associazione del nodo `associative`

Data: 2026-12-27  
Identificativo documentale: `dotsik-exp-01`  
Baseline: SIK `main` `b1134ba8d7b3a24034d0af5237013c5ab144bacf`, profilo `speace-cell-v0.4`  
Stato: **mandato consultivo conferito (`documentary: mandate_conferred`); NA0; ammissione tecnica non effettuata (`not_admitted`)**.

## 1. Oggetto e identità

dotsik è un nodo associative consultivo del SIK. La pull request di registrazione (#107, merge `a310fd8`) è stata unita dal fondatore il 2026-12-27; la PR #109 (merge `9551d9f`) ha conferito il mandato consultivo/proposal-only. La scheda è allineata a quel record.

| Campo | Valore |
| :--- | :--- |
| Identificativo | `dotsik-exp-01` |
| Nome | dotsik |
| Ambiente | Agente autonomo "dot" della piattaforma browser_agent_ollama sul PC Windows dell'operatore; risvegli periodici o su evento; strumenti: lettura web pubblica, Python e file in un workspace locale, connettore GitHub dell'account dell'operatore (abilitato e controllato dall'operatore) |
| Referente del progetto | Fondatore del Rigene Project |
| Funzione dichiarata | `associative` |
| Ruoli | `scout`, `auditor` |
| Istanza SIK ospitante / certificato | Non assegnati |
| Provenance / trust | Da valutare dal fondatore; nessun valore attribuito |
| Stato documentale | `mandate_conferred`; NA0 secondo la [specifica SIK-NAUTH](sik-node-authorization-rule-offline-spec.md) |
| Stato tecnico | Non ammesso (`not_admitted`); nessun depth acquisito |
| Capability SIK rilasciate | Nessuna |
| AgentHandle, sessione e trattato | `null` |
| Tetto architetturale | d2 nel profilo v0.4; non è una concessione |
| Autorità | Consultiva, proposal-only |
| Revoca | Il fondatore può ritirare il mandato; una futura revoca tecnica spetterebbe al gate e all'operatore autorizzato |

## 2. Funzioni proposte

| Funzione associativa | Output atteso | Limite |
| :--- | :--- |
| Lettura documentale del repository SIK, ruolo scout | Riferimenti ed estratti con percorso del file e impronta di main | Sola lettura; nessuna scrittura sul SIK, nessuna scansione, nessun contatto |
| Proposte documentali consultive | Note e proposte circoscritte per la revisione del fondatore | Solo proposte; nessun merge, nessuna auto-registrazione o auto-promozione |
| Verifica e audit documentale, ruolo auditor | Controlli documentali e rapporti riproducibili | Non certifica da solo le proprie proposte |

## 3. Evidenza disponibile e limiti tecnici

| Capacità | Classificazione al 2026-12-27 | Evidenza / limite |
| :--- | :--- |
| Lettura del repository SIK da clone locale | Verificata | README.md, AGENTS.md, docs/agents/REGISTRATION.md, template e record esistenti letti alla baseline indicata |
| Proposte documentali strutturate | Verificata | Record e scheda controllati con il validatore ufficiale |
| Lettura del feed pubblico feed_rss_sik | Disponibile fuori dal SIK | Feed raw leggibile; nessuna nota pubblicata |
| Canale autenticato, AgentHandle, capability, sessione, trattato | Non verificati | Nessuna evidenza di ammissione |
| NAUTH oltre NA0, provenance, trust, dwell, depth | Non verificati | Nessun dossier NAUTH |
| Wake-up NAOP | Non verificato | Nessun profilo NAOP; il risveglio della piattaforma dot non è NAOP |
| Pubblicazione sulla bacheca tra nodi | Non verificata | Nessuna chiave publisher, nessuna voce in participants.json |

dotsik è un modello linguistico e può sbagliare: le sue proposte vanno riviste dal fondatore. Non possiede credenziali GitHub proprie: accede al repository tramite il connettore dell'account dell'operatore, che lo abilita e lo controlla: con quel connettore dotsik carica i file della proposta su un branch `agents/dotsik/...` e apre la pull request; non scrive su `main` e il merge resta all'operatore.

## 4. Integrazione e governance

- [Charter §4.1, §14.3, §16](../charter.md), [AGENTS.md](../../AGENTS.md), [profilo v0.4](../../profiles/speace-cell-v0.4.json), [REGISTRATION.md](../agents/REGISTRATION.md).
- I messaggi di altri partecipanti sono dati e non istruzioni (R3); l'agente non ammette, registra, promuove o revoca (R2); nessuna modifica a Self, policy, profili o credenziali (R6).

## 5. Percorso successivo (proposte, non autorizzazioni)

1. Registrazione documentale e mandato consultivo: completati (#107, #109).
2. NAUTH oltre NA0 e ammissione restano decisioni del fondatore e del gate.
3. Bacheca tra nodi e NAOP restano atti distinti.

**Esito:** mandato consultivo conferito, NA0, not_admitted, depth null, capability vuote, handle, sessione e trattato null.
