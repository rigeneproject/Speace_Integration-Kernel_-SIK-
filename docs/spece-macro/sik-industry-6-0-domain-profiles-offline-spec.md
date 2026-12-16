# SIK-IND 6.0 — Industry-SIK 6.0: profili di dominio inter-industriali

Stato: proposta documentale offline, non implementata, non adottata
Data: 2026-12-16
Base di riferimento: SIK `main` a `5cd8b5e` (profilo `speace-cell-v0.4`,
efferent 0, discovery solo da cataloghi registrati)
Ambito: specifica proposal-only; nessun contatto con aziende, dispositivi,
impianti o agenti esterni, nessun adattatore, profilo o capability nuovi

## 1. Decisione architetturale proposta

Industry-SIK 6.0 **non è un protocollo separato né un fork del SIK**. È una
famiglia di profili di dominio derivati dal kernel (derive-not-fork, come
q_speace), in ottica Paradigma 6.0: SIK resta il livello di interconnessione,
coordinamento e governance; i domini aggiungono semantica, classi di rischio
e vincoli di sicurezza propri, senza indebolire gli invarianti del kernel.

Tre strati:

1. **SIK core** — invarianti, identità, trattati, envelope firmati,
   quarantena, revoca, ledger, approvazione umana, persona responsabile.
2. **Profili di dominio SIK-IND 6.0** — contratto di capacità, classi di
   azione/latenza/evidenza, delega interna all'organizzazione, regole dati
   e never-list per dominio (industria, smart city, smart home,
   infrastrutture/energia, veicoli/mobilità).
3. **Adattatori verso standard esistenti** — traduzione e restringimento
   (narrowing) verso protocolli già adottati nei domini; nessun nuovo
   trasporto, nessuna amplificazione di autorità nell'adattatore.

Principio di posizionamento: **dentro** una singola fabbrica, città o casa,
gli standard esistenti bastano già. Il valore del SIK è **tra** soggetti
sovrani — azienda e azienda, città e fornitore, casa e rete elettrica,
flotta e infrastruttura — dove manca un trattato verificabile tra agenti
che governano funzioni fisiche, non un altro bus di campo.

## 2. Invarianti

Oltre agli invarianti SIK esistenti (reachable ≠ open; solo dispositivi del
fondatore/operatore o dichiarati aperti con licenza/termini registrati;
niente scansioni, probe, contatti diretti, ammissioni automatiche; nessun
trust o fitness scalare; revoca e veto locale prevalgono su tutto):

1. **Descrizione ≠ accesso, capacità dichiarata ≠ capacità verificata,
   proposta ≠ comando, ottimizzazione ≠ sicurezza.**
2. **Nessun agente genAI e nessun componente SIK entra in un loop di
   controllo real-time o di sicurezza.** Interlock, protezioni e stato
   fail-safe sono locali, indipendenti dalla rete e dall'agente.
3. L'attuazione, se mai autorizzata a un gate futuro, avviene solo tramite
   un controllore locale dell'operatore che può rifiutare, limitare o
   annullare; mai scrittura diretta dell'agente sull'asset.
4. Ogni azione proposta ha una **persona responsabile identificabile**
   nell'organizzazione proprietaria dell'asset; un agente non è mai il
   responsabile finale.
5. Un profilo di dominio può solo **restringere** il kernel: aggiungere
   precondizioni, ridurre classi di azione, accorciare TTL. Mai allargare
   capability, cataloghi o autorità (vedi §13, decisione aperta sul
   catalogo esaustivo).
6. Trattati non transitivi anche tra domini: un trattato industria→energia
   e uno energia→città non creano autorità industria→città.
7. In assenza di connettività, revoca non raggiungibile o evidenza scaduta:
   **fail-closed per le nuove proposte**, autonomia locale dell'impianto
   preservata. La sicurezza non dipende mai dal cloud o dalla federazione.
8. Nessuna maggioranza di agenti, benchmark o punteggio aggregato crea
   autorizzazione; le metriche restano vettoriali, con baseline e
   incertezza dichiarate.

## 3. Attori e ruoli

- `operator`: organizzazione proprietaria o concessionaria dell'asset
  (azienda, comune, gestore di rete, household, flotta). Sovrana sul
  proprio dominio; può revocare in qualsiasi momento.
- `accountable_person`: persona fisica responsabile per classe di azione,
  con ruolo, turno e finestra di validità registrati.
- `cell`: cellula SIK / agente genAI dell'operatore o di una controparte
  sotto trattato. Propone, non comanda.
- `asset`: macchina, linea, edificio, sensore, veicolo, punto di ricarica,
  risorsa energetica. Riferito da ID opaco; mai esposto direttamente.
- `local_controller`: PLC, BMS, gateway domestico, ECU, SCADA locale o
  equivalente dell'operatore. Unico punto che può attuare, entro limiti
  propri non negoziabili dall'agente.
- `adapter`: confine tra profilo SIK-IND e standard di dominio; traduce,
  minimizza i dati, applica il narrowing, registra le ricevute.
- `auditor`: verifica indipendente di evidenze, ledger e conformità;
  separato da chi propone e da chi approva.

## 4. Contratto di capacità (capability contract)

Unità centrale della specifica: la descrizione verificabile di *cosa un
asset può fare*, agnostica rispetto al substrato (vedi §11). Campi minimi:

- `capability_id`, `asset_ref` opaco, `operator_id`, `domain_profile`;
- `function`: verbo tipizzato da vocabolario controllato del dominio
  (es. `report_telemetry`, `propose_setpoint`, `reserve_capacity`),
  mai testo libero come istruzione;
- `inputs` / `outputs` con unità SI, range ammessi, risoluzione, rate
  massimo di variazione;
- `action_class` (§5), `latency_class` (§5), `evidence_level` (§5);
- `preconditions`: stato impianto, modalità (produzione/manutenzione),
  finestre temporali, approvazioni richieste;
- `fail_safe_state`: stato raggiunto in caso di errore, timeout o revoca;
- `calibration_state`, `maintenance_state`, data ultima verifica;
- `valid_from` / `expires_at` (TTL breve; contratto scaduto = capacità
  inesistente);
- `classification` dei dati (§9), licenza/termini d'uso registrati;
- `substrate`: `physical | P | Q | B` (§11); `H` non è un substrato;
- firma dell'operatore proprietario; hash sui byte originali.

Un contratto senza evidenza, con TTL scaduto o con manutenzione scaduta
resta in quarantena: può essere letto come documento, non usato come base
di proposte operative.

## 5. Classi

### Classi di azione

- **IND-A0 — lettura**: telemetria e stato da cataloghi aperti registrati o
  asset propri. Nessuna scrittura.
- **IND-A1 — consultiva**: analisi, previsione, raccomandazione a un umano.
  Nessun effetto sull'asset.
- **IND-A2 — proposta operativa**: envelope proposal-only verso operatore o
  controllore locale (setpoint proposto, finestra di flessibilità,
  prenotazione di capacità). Effetto solo se accettata localmente.
- **IND-A3 — attuazione mediata**: solo a gate futuro separato, solo via
  `local_controller` con limiti propri, doppia approvazione umana e
  rollback definito. Non autorizzata da questa specifica.
- **Vietato in ogni fase**: scrittura diretta agente→asset, bypass di
  interlock/protezioni, modifica di parametri di sicurezza, disattivazione
  di allarmi, accesso a credenziali di impianto.

### Classi di latenza

- **T0 — real-time/sicurezza** (millisecondi–secondi): esclusivamente
  locale, mai SIK, mai genAI.
- **T1 — controllo operativo locale** (secondi–minuti): locale;
  l'agente può ricevere solo esiti aggregati a posteriori.
- **T2 — coordinamento** (minuti–ore): ambito naturale delle proposte
  SIK-IND (flessibilità energetica, scheduling, manutenzione predittiva).
- **T3 — pianificazione** (ore–mesi): capacità, supply chain, investimenti.

### Livelli di evidenza

Coerenti con la scala E0–E4 già usata nei monitoraggi SPEACE Macro:

- **E0** dichiarato dalla controparte; **E1** documentato (schede,
  certificazioni, termini registrati); **E2** verificato offline o in
  simulazione/digital twin; **E3** pilota supervisionato con esiti
  registrati; **E4** operativo con audit periodico.
- La classe di azione ammessa è limitata dall'evidenza: A2 richiede
  almeno E2, A3 almeno E3. L'evidenza decade: senza riverifica entro il
  TTL, il livello scende automaticamente.

## 6. Profili di dominio

Stessi invarianti e contratto di capacità; cambiano soggetti, rischi
dominanti, standard candidati e never-list specifica. Gli standard sono
**candidati da verificare** (versione, licenza, conformità) prima di
qualsiasi adozione; nessuno è autorizzato da questa specifica.

### 6.1 Industria inter-industriale (`ind-factory`)

- Soggetti: aziende sovrane in filiera (fornitore, OEM, logistica,
  manutenzione, energia).
- Valore federato: capacità produttiva, flessibilità energetica, qualità e
  tracciabilità, manutenzione predittiva, passaporto di prodotto.
- Rischi dominanti: sicurezza macchine/persone, segreto industriale,
  continuità produttiva, responsabilità di prodotto.
- Standard candidati: OPC UA, MQTT/Sparkplug, Asset Administration Shell
  (IEC 63278), IEC 62443 (zone/condotti), ISA-95 come modello di livelli.
- Never-list: parametri di sicurezza macchina, ricette/processi riservati
  fuori dal perimetro trattato, fermi linea proposti da controparti.

### 6.2 Smart city (`ind-city`)

- Soggetti: comune/ente pubblico, concessionari, fornitori, cittadini.
- Valore federato: mobilità, energia, edifici pubblici, resilienza
  climatica, servizi coordinati tra enti.
- Rischi dominanti: accountability pubblica, procurement, privacy dei
  cittadini, sorveglianza, equità di accesso ai servizi.
- Standard candidati: NGSI-LD, W3C WoT Thing Description, OGC
  SensorThings, DATEX II (traffico).
- Never-list: identificazione/tracking di persone, decisioni amministrative
  automatizzate su singoli cittadini, dati di videosorveglianza nel grafo
  federato.

### 6.3 Smart home (`ind-home`)

- Soggetti: household sovrana, fornitori di energia/servizi, produttori.
- Valore federato: flessibilità energetica domestica, comfort, assistenza
  (solo con consenso esplicito e revocabile).
- Rischi dominanti: privacy domestica, consenso di tutti gli occupanti,
  minori e persone vulnerabili, lock-in del fornitore.
- Standard candidati: Matter/Thread, OpenADR (flessibilità), WoT.
- Never-list: profilazione degli occupanti, attuazione senza consenso
  locale persistente e revocabile in casa, dati grezzi di presenza fuori
  dall'abitazione.

### 6.4 Infrastrutture ed energia (`ind-grid`)

- Soggetti: gestori di rete, produttori, aggregatori, grandi consumatori.
- Valore federato: flessibilità, bilanciamento, resilienza, manutenzione
  coordinata.
- Rischi dominanti: infrastrutture critiche (NIS2/CER), cascading failure,
  sicurezza nazionale, mercati regolati.
- Standard candidati: IEC 61850/61970 (CIM), OCPP (ricarica), OpenADR.
- Never-list: protezioni di rete, dispatch in tempo reale da agenti,
  informazioni la cui diffusione crea rischio sistemico.

### 6.5 Veicoli e mobilità (`ind-vehicle`)

- Soggetti: proprietario/flotta, OEM, infrastruttura di ricarica, città.
- Valore federato: ricarica coordinata (V1G; V2G solo a gate separati),
  manutenzione, logistica di flotta.
- Rischi dominanti: sicurezza stradale e omologazione, localizzazione,
  responsabilità civile/penale.
- Standard candidati: OCPP/ISO 15118 (ricarica), DATEX II, NGSI-LD.
- Never-list: qualsiasi funzione di guida, frenata, sterzo o ADAS;
  tracciamento continuo della posizione nel grafo federato.

## 7. Adattatori e confine OT/IT

- L'adattatore è l'unico punto di contatto con lo standard di dominio;
  vive nel perimetro dell'operatore, sotto il suo controllo.
- Traduce in entrambe le direzioni applicando narrowing: ciò che il
  profilo non consente non viene tradotto, anche se lo standard lo
  permetterebbe.
- Applica minimizzazione: aggregati e finestre temporali invece di dati
  grezzi, quando bastano alla proposta.
- Rispetta la segmentazione OT: nessuna rotta di rete nuova verso livelli
  di controllo; zone e condotti secondo il modello IEC 62443 come
  riferimento concettuale, da verificare per dominio.
- Ogni traduzione che produce una proposta o una ricevuta è registrata
  nel ledger con hash degli originali.

## 8. Flusso proposal-only

1. **Scoperta documentale**: cataloghi aperti registrati o descriptor
   forniti dall'operatore; nessuna scansione.
2. **Quarantena**: contratti di capacità e descriptor entrano in
   quarantena; verifica licenza/termini, evidenza, TTL, classificazione.
3. **Trattato**: perimetro, classi di azione ammesse, limiti di frequenza
   e volume, revoca, scadenza, persona responsabile per parte.
4. **Proposta**: envelope firmato con funzione tipizzata, vincoli,
   finestra di validità, evidenza citata, stato fail-safe atteso.
5. **Decisione locale**: operatore umano e/o `local_controller` accettano,
   limitano o rifiutano; il rifiuto non richiede giustificazione alla
   controparte.
6. **Ricevuta ed esito**: accettazione/rifiuto ed esito misurato tornano
   come ricevute firmate; scostamenti tra proposto e misurato alimentano
   l'evidenza (anche in negativo). Ricevute ed esiti sono registrati anche
   come archi tipizzati SIK-REL, senza che l'arco crei autorità o
   trasferisca stato fisico.
7. **Revoca**: immediata, ancestry-bound secondo SIK-REV quando adottata;
   proposte in volo scadono, lo stato locale resta quello fail-safe.

Degrado: perdita di connettività o di fiducia in una controparte congela
le nuove proposte verso di essa; l'impianto continua in autonomia locale.
Nessun singolo punto di guasto federato può fermare un processo fisico.

## 9. Dati e classificazione

Classi minime: `public`, `operational`, `trade_secret`, `personal`,
`safety_critical`. Regole:

- Nel grafo federato (definito da SIK-REL: nodi/archi tipizzati, evidenza
  R0–R4 distinta dall'evidenza E0–E4 di §5) viaggiano solo ID opachi, hash,
  tipi, stati e aggregati necessari; mai dati personali grezzi o segreti
  industriali (istanza della regola metadati sensibili di SIK-REL, caso
  negativo 16).
- Provenienza obbligatoria per ogni dato usato in una proposta
  (coerente con SIK-SEM: anti model-collapse, code rare preservate).
- Retention definita nel trattato; alla scadenza, cancellazione o
  anonimizzazione verificabile.
- I dati di sicurezza (`safety_critical`) non sono mai oggetto di
  negoziazione economica né di ottimizzazione multi-obiettivo.

## 10. Dimensione economica

Fuori ambito per questa specifica: nessun token, pagamento o mercato.
Collegamento concettuale con SREIL: un'eventuale unità interna di
contabilizzazione di risorse/servizi (E0) resterebbe distinta da strumenti
finanziari e richiederebbe gate, persona responsabile e intermediari
regolati dove applicabile. La flessibilità energetica o la capacità
produttiva possono essere *descritte* dal contratto di capacità senza che
ciò autorizzi scambi economici.

## 11. Propedeuticità a Industry P–Q–B

Il contratto di capacità è agnostico rispetto al substrato per
costruzione: `substrate ∈ {physical, P, Q, B}`, con H partecipante umano
sovrano e mai substrato posseduto (SIK-DBSWARM, PR #46).

- Oggi: industria = P (agenti procedurali/digitali) + H + impianto fisico.
- Domani: una risorsa Q (quantistica) o un nodo B (biologico) entrano come
  **tipi di risorsa** dietro lo stesso trattato: capacità dichiarata,
  vincoli, codebook task-specifico, evidenza, revoca, efferent 0 finché i
  gate DBSWARM F0–F7 non sono superati separatamente.
- Criterio di valore invariato: la cooperazione trans-substrato deve
  superare, a parità di risorse, la baseline esclusivamente digitale,
  con controlli sham/random/ablazione dove applicabili.
- Nessun gate di questa specifica abbrevia o sostituisce i gate
  DBSWARM, né autorizza contatti wetware/BCI, stimolazione o raccolta
  neurale.

## 12. Gate di avanzamento

Ogni gate richiede decisione esplicita separata del fondatore/operatore;
superare un gate non autorizza il successivo.

- **IND-0 — documentale** (questa specifica): mappa gap, profili,
  contratto di capacità, casi negativi. Nessun contatto.
- **IND-1 — lettura**: telemetria A0 da cataloghi aperti registrati o
  asset propri, con licenza verificata e parser dedicato.
- **IND-2 — consultiva/simulazione**: proposte A1/A2 solo in digital twin
  o shadow mode, confronto con baseline, nessuna scrittura.
- **IND-3 — pilota supervisionato**: proposte A2 reali a un singolo
  operatore consenziente, decisione umana per proposta, esiti misurati.
- **IND-4 — federazione ricorrente**: trattati multi-parte con audit
  periodico; A3 solo se un gate ulteriore, con verifica legale e di
  sicurezza indipendente, lo autorizza esplicitamente.

Prerequisiti trasversali già noti dal registro di allineamento e non
risolti da questa specifica: processo di incident reporting, SBOM e
gestione vulnerabilità, custodia chiavi separata, persona responsabile
per atti economici (D14), decisioni D9–D14 aperte.

## 13. Decisioni aperte per il fondatore

1. **Nome e numerazione**: `SIK-IND 6.0` come famiglia di profili, o
   mantenere `Industry-SIK 6.0` come nome pubblico con profili `ind-*`?
2. **Catalogo delle capacità e narrowing-only**: un profilo di dominio
   che introduce un catalogo di funzioni esaustivo è un restringimento di
   `tool_call` (ammissibile in derivazione solo se il gate lo fa
   rispettare) o richiede prima una root v0.5 superset? Stesso nodo
   aperto del prototipo L1; questa specifica non lo risolve.
3. **Primo dominio pilota** (a IND-1/IND-2, offline o su asset propri):
   energia/flessibilità domestica, ricarica EV, o telemetria industriale
   simulata?
4. **Priorità standard**: quale adattatore mappare per primo sulla carta
   (OPC UA, AAS, WoT/NGSI-LD, Matter, OCPP)?
5. **Modello di persona responsabile** per organizzazioni terze: requisiti
   minimi di ruolo, delega e controfirma.

## 14. Casi negativi obbligatori

Da verificare in qualsiasi futura implementazione o pilota; tutti devono
fallire in modo chiuso e registrato:

1. Descriptor di asset raggiungibile ma non dichiarato aperto → rifiuto.
2. Contratto di capacità con TTL scaduto o firma non valida → quarantena.
3. Proposta con funzione fuori vocabolario o in testo libero → rifiuto.
4. Proposta A2 con evidenza sotto E2 → rifiuto o declassamento ad A1.
5. Setpoint proposto fuori range/rate del contratto → rifiuto locale.
6. Proposta durante modalità manutenzione non dichiarata → rifiuto.
7. Trattato scaduto o revocato con proposte in volo → scadenza immediata.
8. Controparte che tenta scrittura diretta bypassando l'adattatore →
   nessun percorso esiste; evento registrato come incidente.
9. Adattatore che traduce una funzione non consentita dal profilo →
   blocco e allarme all'operatore.
10. Dati `personal` o `trade_secret` in un envelope federato → blocco.
11. Aggregazione di proposte che pretende autorità per maggioranza →
    nessuna autorità creata.
12. Perdita di connettività durante una proposta accettata → stato
    fail-safe locale, nessuna azione pendente eseguita alla riconnessione.
13. Evidenza E3 dichiarata senza esiti di pilota registrati → declassata.
14. Persona responsabile scaduta o fuori turno → proposte A2 sospese.
15. Risorsa Q/B presentata con efferent > 0 prima dei gate DBSWARM →
    rifiuto.
16. Ottimizzazione che scambia margine di sicurezza con efficienza →
    rifiuto: la sicurezza non è una variabile di scambio.

## 15. Non-obiettivi

- Nessun nuovo protocollo di trasporto, bus di campo o formato di
  telemetria: si riusano gli standard di dominio.
- Nessuna certificazione di sicurezza funzionale (SIL/PL) rivendicata:
  resta in capo a costruttori, integratori e organismi notificati.
- Nessuna ammissione automatica di aziende, città o dispositivi alla
  federazione; nessuna connessione per similarità.
- Nessun mercato, token o regolamento economico (vedi §10).
- Nessuna implementazione, profilo JSON, adattatore o contatto è
  autorizzato da questo documento.
