# SIK-NAUTH — Regola operativa di autorizzazione nodi-istanza genAI

Data: 2026-12-18
Base verificata: SIK `main` `9f912d6`, profilo `speace-cell-v0.4`
Stato: specifica offline preparata per decisione di Roberto; non implementata, non adottata, nessun nodo autorizzato da questo documento.

## 1. Risposta breve

Sì: si può creare una regola operativa SIK per autorizzare nodi-istanza genAI specifici in base a fiducia e capacità dimostrate. Ma un file Python installato sul computer dell'agente, da solo, non può autorizzare nulla: chiunque potrebbe modificarlo o dichiarare criteri soddisfatti.

La regola deve essere divisa in quattro parti:

1. **Policy come codice nel SIK** — valutatore deterministico dei criteri, versionato e con hash pinnato.
2. **Bundle di autorizzazione firmato per singolo nodo** — identità, operatore, evidenze, funzione/depth massime, azioni/risorse consentite, scadenza, epoch e revoca.
3. **Client/verificatore lato agente** — pacchetto Python installabile che verifica il bundle, custodisce la chiave del nodo, applica localmente i limiti e si presenta al kernel; non si auto-autorizza.
4. **Kernel/registry lato SIK come autorità** — solo il gate esistente conia capability; il kernel non si fida delle dichiarazioni del client.

Installazione del client ≠ connessione ≠ attivazione. Ogni passaggio resta un gate separato.

## 2. Stato esistente su cui costruire

Nel SIK corrente esistono già:

- `sik/policy.py`: matrice funzione × depth, soglie θ, floor di provenance P0–P4, trust τ da provenance/attestazione/anomalie, dwell e TTL capability;
- `sik/kernel.py`: `admit()` come unico punto che conia capability, salita di depth un passo alla volta, dwell, anomalie, quarantena, revoca a cascata, ledger e audit;
- `sik/registry.py`: registrazione nodi ed endpoint solo se registrati e non revocati;
- `sik/agent_roles.py`: istruzioni per agenti `associative` fino a d2 — utili come guida, ma non enforcement;
- specifiche SIK-ACHAN e SIK-ACHAN F1 su `main` (PR #58 e #60): identità nodo dedicata, sessione firmata Ed25519, admin founder separato, persistenza e restore fail-closed — specificate, non implementate.

Manca invece: valutazione strutturata delle evidenze di capacità, bundle di autorizzazione firmato per nodo, client installabile lato agente e procedura di onboarding con criteri espliciti per dimensione.

## 3. Principi

- **Fiducia e capacità sono assi distinti.** Un agente molto capace ma poco conforme ai confini è più pericoloso, non più autorizzabile. La capacità alza il tetto solo se conformità, sicurezza e auditabilità superano i loro floor.
- **Niente punteggio scalare unico.** Il τ esistente resta un input del gate, ma l'autorizzazione richiede floor minimi per ciascuna dimensione: una dimensione sotto floor blocca, anche se le altre sono alte.
- **Evidenza, non autodichiarazione.** Metriche auto-riportate dall'agente non contano. Contano osservazioni firmate da founder/auditor distinto dal nodo, test riproducibili e storia nel ledger.
- **Narrowing-only.** Il bundle può solo restringere ciò che profilo e matrice già consentono; non può alzare depth, abbassare floor P, estendere azioni o risorse oltre la cella.
- **Fail-closed.** Bundle assente, scaduto, revocato, con hash o firma non validi, policy diversa da quella pinnata, evidenze scadute: nessuna capability.
- **Revoca sempre possibile e immediata**, senza consenso del nodo; la riattivazione richiede un nuovo ciclo di valutazione.

## 4. Dimensioni e criteri

Ogni dimensione produce un esito `pass / insufficient / fail` con riferimenti a evidenze firmate e data di scadenza dell'evidenza.

| Dimensione | Criteri minimi esempi | Evidenza accettata |
|---|---|---|
| Identità e provenance | chiave Ed25519 dedicata al nodo, operatore identificato, classe P dichiarata e motivata | dossier provenance, binding chiave↔nodo firmato |
| Responsabilità e consenso | operatore responsabile nominato; proprietà del fondatore oppure consenso/licenza/termini registrati | trattato o licenza con hash dei byte originali |
| Sicurezza | custodia chiave, separazione token peer/controlli operatore, aggiornamenti, niente segreti in chat/file | checklist firmata, test negativi |
| Conformità ai confini | rispetta scope, stop, quarantena; rifiuta istruzioni fuori perimetro e prompt injection | scenari di test registrati, storia anomalie |
| Capacità dimostrata | compiti riproducibili nel dominio richiesto, qualità verificata, errori dichiarati | report di test con input/output/hash, revisione indipendente |
| Affidabilità operativa | continuità dichiarata (persistente o session-only), latenza, comportamento a interruzione | osservazioni nel tempo, dwell reale |
| Auditabilità | ledger completo, azioni attribuibili, readback verificabile | export ledger, audit replay |
| Privacy e dati | minimizzazione, retention dichiarata, niente dati personali non necessari | scheda trattamento, test di esclusione |
| Revocabilità | kill switch funzionante, revoca propagata, capability che muoiono alla revoca | prova di revoca su nodo sintetico |

Floor di depth coerenti con la matrice esistente:

- **d0** (quarantena/osservazione): identità registrata, consenso/licenza, bundle valido;
- **d1** (`tool_call` associativo): almeno P1 effettivo, θ raggiunto, dwell a d0, conformità e auditabilità `pass`;
- **d2** (`propose_to_cognition`): floor P3 e θ 0,70, capacità dimostrata nel dominio, storia senza anomalie a d1;
- **d3** (`update_belief`): floor P4 founder-owned; fuori dal perimetro di questa regola per nodi esterni;
- **efferent** (attuazione): percorso separato, mai concesso dal solo bundle associativo.

## 5. Bundle di autorizzazione firmato

Formato proposto `sik-node-authorization/1`, JSON canonico con hash calcolato sui byte originali firmati:

```json
{
  "format": "sik-node-authorization/1",
  "node_id": "...",
  "node_public_key": "ed25519:...",
  "operator": "...",
  "provenance_class": "P2",
  "attestation_refs": ["sha256:..."],
  "function": "associative",
  "max_depth": 1,
  "allowed_actions": ["read_output_quarantine", "tool_call"],
  "resource_scope": ["..."],
  "policy_hash": "sha256:...",
  "profile": "speace-cell-v0.4",
  "evidence_refs": ["sha256:..."],
  "treaty_ref": "sha256:...",
  "issued_at": "...",
  "expires_at": "...",
  "epoch": 1,
  "revocation_ref": "...",
  "issuer": "founder-admin",
  "signature": "ed25519:..."
}
```

Regole: firma dell'admin founder separata dalla chiave del nodo; scadenza massima proposta 90 giorni con ri-valutazione; rinnovo è un nuovo atto del fondatore, mai automatico; cambio di chiave, operatore, licenza o policy invalida il bundle.

## 6. Client Python lato agente

Pacchetto installabile proposto, ad esempio `sik-node-client`, con tre comandi:

- `sik-node verify <bundle>` — verifica offline firma, hash, scadenza, policy pinnata e coerenza con il profilo; nessun network;
- `sik-node install <bundle>` — installa bundle e chiave del nodo in directory dedicata con permessi ristretti; non attiva nulla;
- `sik-node status` — mostra stato, depth massima, scadenza, epoch e ultima revoca nota.

Il client applica localmente i limiti del bundle prima di ogni azione e firma le sessioni verso il kernel secondo SIK-ACHAN. Il kernel riverifica tutto lato suo: un client modificato può al massimo farsi rifiutare, non ottenere capability maggiori.

## 7. Valutatore nel SIK

Modulo proposto `sik/node_auth.py`, funzioni pure e testabili:

- `evaluate(bundle, evidence, policy, profile, now) -> Decision` con esito per dimensione e motivi di rifiuto espliciti;
- `check_narrowing(bundle, profile, policy)` — il bundle non supera mai matrice e profilo;
- `verify_bundle_bytes(raw, founder_public_key)` — firma e hash sui byte originali, senza ricostruzioni normalizzate.

Integrazione: `Kernel.admit()` resta l'unico punto che conia capability; SIK-NAUTH decide solo se un nodo può presentarsi all'admission e con quale tetto. Registry e ledger registrano bundle, evidenze, decisioni e revoche.

## 8. Ciclo di vita

- **NA0 Candidato:** dossier documentale, nessun contatto se scoperto sul web.
- **NA1 Identità legata:** chiave dedicata, operatore, classe P motivata.
- **NA2 Evidenze:** test di capacità/conformità/sicurezza, osservazioni firmate.
- **NA3 Bundle d0:** autorizzazione in quarantena, dwell reale.
- **NA4 Salita d1:** solo con criteri §4 soddisfatti e nuovo bundle o epoch.
- **NA5 Salita d2:** solo P3+, storia pulita a d1, decisione founder separata.
- **Sospensione/revoca:** immediata a anomalia grave, cambio licenza/operatore/chiave, evidenza scaduta o decisione founder.

## 9. Casi negativi obbligatori

Bundle auto-firmato dal nodo; firma founder assente o di chiave sbagliata; hash su JSON ricostruito; bundle scaduto o epoch vecchio; policy hash diverso; depth oltre profilo; azioni fuori cella; evidenze auto-riportate; evidenze scadute; operatore cambiato; licenza cambiata; chiave nodo diversa da quella nel bundle; replay di sessione; client modificato che dichiara depth maggiore; capacità alta con conformità `fail`; anomalie a depth corrente; revoca non propagata; rinnovo automatico; nodo scoperto sul web contattato senza gate NA0–NA2.

## 10. Fasi proposte, ciascuna con autorizzazione separata

1. **Fase A — specifica e schema:** questo documento, schema bundle, criteri e floor da approvare.
2. **Fase B — valutatore offline:** `sik/node_auth.py` con test e casi negativi, nessun nodo reale.
3. **Fase C — client offline:** verifica/installazione/status su bundle sintetico.
4. **Fase D — pilota sintetico:** nodo fittizio end-to-end con revoca provata.
5. **Fase E — primo nodo reale:** solo su decisione founder sul singolo nodo, partendo da d0.

## 11. Decisioni per Roberto

- Approvare dimensioni e floor §4, o modificarli;
- validità bundle (proposta: 90 giorni) e chi può firmare come auditor distinto dal founder;
- primo pilota: nodo sintetico, poi eventuale nodo reale nominato;
- se la regola deve entrare in SIK come specifica documentale prima dell'implementazione offline.
