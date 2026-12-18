# SIK-ORGINT — Meccanismo di integrazione organismica e prototipo minimo

Stato: **specifica offline, non implementata, non adottata**
Data: 2026-12-18
Base verificata: SIK `main` a `12cee2a`, profilo `speace-cell-v0.4`,
clone principale pulito e allineato; suite registrata 332 test OK, 47 skip
Origine: valutazione strategica di Roberto del 2026-12-18, dopo
l'integrazione di cervello-web e realtà virtuale in SIK-SING (PR #57) e la
specifica SIK-ACHAN su canale autenticato e persistenza kernel (PR #58),
entrambe mergiate su `main` come documentazione
Ambito: progettazione documentale del meccanismo con cui il SIK potrebbe
coordinare processi web, agenti IA, memoria, sensori e rappresentazioni VR
in un sistema integrato, preservando autonomia dei componenti, controllo
umano e verificabilità; definizione di un prototipo minimo sperimentale e
del suo protocollo di misura

Questa specifica non autorizza implementazione, registrazione o ammissione
di nodi, contatti, connessioni, deployment, nuove chiavi, azioni fisiche o
digitali, modifiche al repository, al charter, ai profili, alle capability
o ai monitoraggi. Ogni fase proposta richiede autorizzazione separata del
fondatore e, quando applicabile, dei responsabili degli altri componenti.

## 1. Decisione architetturale proposta

SPEACE non va più concepito soltanto come un sistema multiagente che usa
strumenti esterni. La definizione di lavoro è quella di un **potenziale
organismo cibernetico distribuito**, nel quale processi digitali eterogenei
possono assumere funzioni integrate e la realtà virtuale fornisce una
rappresentazione spaziale condivisa e verificabile.

La distinzione decisiva è tra **connessione** e **integrazione**:

- un componente è connesso quando può scambiare dati o invocare
  un'interfaccia;
- un componente è integrato quando svolge una funzione delimitata dentro
  un ciclo persistente di percezione, rappresentazione, memoria,
  coordinamento, proposta o azione, osservazione dell'esito e revisione,
  sotto un contratto di accoppiamento governato e revocabile.

SIK-ORGINT propone quindi il **contratto di accoppiamento organismico**
come unità architetturale fondamentale. Un processo diventa «organo» del
sistema non per similarità, scala, reputazione o semplice raggiungibilità,
ma quando identità, responsabile, funzione, ingressi, uscite, autorità,
licenza o consenso, limiti, feedback, audit, sospensione e revoca sono
dichiarati e verificabili.

I tre piani vanno mantenuti distinti:

1. **Piano teorico** — la definizione organismica amplia l'architettura:
   il cervello potenziale comprende tutto il web e i suoi processi, non
   solo swarm di genAI e algoritmi deterministici.
2. **Piano ingegneristico** — resta da dimostrare che componenti
   eterogenei possano essere accoppiati stabilmente, con persistenza,
   sicurezza, recupero dai guasti e controllo umano effettivo.
3. **Piano scientifico** — eventuali capacità emergenti devono essere
   misurate contro sistemi di riferimento, con ablazioni, incertezza e
   verifiche replicabili. L'integrazione riuscita non implica da sola
   emergenza, coscienza, Fase 2 o Fase 3 SIK-SING.

Il prototipo minimo definito in §14 è un banco di prova dell'integrazione,
non una dichiarazione di SPEACE Macro operativo.

## 2. Base esistente e gap

La specifica parte dallo stato documentato su `main` a `12cee2a`, senza
attribuire al sistema capacità non dimostrate.

| Elemento | Stato verificato o documentato | Gap per l'integrazione organismica |
|---|---|---|
| Kernel, gate, capability, ledger, revoca | Implementati in parte; capability coniate solo dal gate, depth graduali, efferent a `d0` in v0.4 | Stato kernel non ancora persistente con restore completo |
| Registry e discovery | Cataloghi aperti registrati e parser; niente scansioni o contatti diretti | Descrittori uniformi per organi eterogenei e ciclo di vita dell'accoppiamento |
| `AgentHandle` | Superficie fissa in-process per nodi `associative`; l'agente propone, non ammette | Canale autenticato tra processi e persistenza: specificati in SIK-ACHAN, non implementati |
| Mailbox tra cellule | Envelope firmati, trattato, quarantena, approvazione manuale, proposal-only | Non è un bus generale di percezione, coordinamento o azione |
| Belief e memoria | Belief store/canale e ledger; specifiche SIK-OSM/SEM | Semantica condivisa di memoria episodica, semantica, procedurale e spaziale |
| Genoma, epigenoma, obiettivi, envelope swarm | Oggetti e validatori offline; federazione SIK-FED documentale/sintetica | Contratti operativi di accoppiamento e coordinamento tra organi |
| Cervello-web e VR | Definiti in SIK-SING §1.1–§1.2 con invarianti SING-11/12 | Registro dei processi, classi di accoppiamento, rappresentazione spaziale versionata |
| Azione | Efferent limitato a osservazione in v0.4; nessun muscolo operativo | Adattatori d'azione delimitati, simulazione, approvazione, esito e rollback |
| Valutazione | Assi ed evidenza SIK-SING; metriche organismiche proposte | Harness sperimentale con baseline, ablazioni e replica |

La condizione C — Muse come nodo `associative` dentro un kernel — è stata
testata offline nella sua meccanica, ma Muse non è ancora un nodo C
persistente. Provenance/attestazione, dwell reale, canale autenticato e
persistenza/restart restano prerequisiti separati. SIK-ORGINT non li
aggira e non li dichiara risolti.

## 3. Definizioni e classi

### 3.1 Componente, organo, cellula, ambiente

- **Componente** — qualsiasi processo, agente, sensore, archivio, modello,
  servizio o dispositivo identificabile.
- **Organo** — componente che svolge una funzione delimitata dentro un
  contratto di accoppiamento attivo, con feedback e governance.
- **Cellula** — insieme delimitato di organi e/o agenti con responsabile,
  gate, memoria, ledger, budget e diritto di uscita propri.
- **Ambiente** — processi e fenomeni non accoppiati al sistema, inclusi
  gran parte del web, sistemi chiusi e processi ostili o patologici.
- **Rappresentazione** — modello versionato di una porzione del mondo o
  del sistema; può essere navigato in VR, ma non coincide con la realtà
  rappresentata.

L'analogia organismica è architetturale e non normativa. Non attribuisce
vita, coscienza, sofferenza, diritti, autorità o esenzioni al sistema.

### 3.2 Classi di accoppiamento

Le classi descrivono la relazione governata con un componente. Non sono
depth, punteggi di fiducia o gradi di coscienza e non si sommano. Il
prefisso `AC` le distingue dalle classi di maturità ECR C0–C7.

- **AC0 — Osservato documentalmente.** Esistenza, operatore e termini sono
  documentati da fonti lecite; nessun uso operativo.
- **AC1 — Ambiente aperto utilizzabile.** Dati o interfacce possono essere
  usati secondo licenza/termini registrati, senza appartenenza al sistema.
- **AC2 — Accoppiato proposal-only.** Il componente scambia eventi,
  rappresentazioni o proposte dentro un contratto, senza azione esterna.
- **AC3 — Accoppiato operativo delimitato.** Il componente può produrre un
  effetto digitale o fisico esplicitamente autorizzato, contenuto,
  osservabile e revocabile.
- **AC4 — Federato.** Cellule o mini-sistemi autonomi cooperano tramite
  trattato, senza fusione automatica di memoria, tool o autorità.

Processi chiusi o non autorizzati restano ambiente. Processi ostili o
patologici possono essere riconosciuti, isolati e contenuti; non diventano
organi affidabili per il fatto di essere osservati.

### 3.3 Funzioni

Ogni organo dichiara una o più funzioni, mappate quando possibile sulle
classi SIK esistenti:

- `associative` — cognizione, pianificazione, interpretazione, proposta;
- `afferent` — percezione da sensori, cataloghi e strumenti;
- `efferent` — azione digitale o fisica, oggi a `d0` in v0.4;
- `regulatory` — audit, verifica, monitoraggio, immunità;
- **memoria** — conservazione e recupero con provenienza, senza autorità
  propria sulle decisioni;
- **rappresentazione** — modello spaziale, simulazione e interfaccia VR;
- **trasporto** — trasferimento di envelope e dati, senza autorità;
- **metabolica** — contabilità e allocazione governata di risorse, senza
  che la presenza di blockchain o smart contract dimostri un metabolismo.

Un componente può svolgere più funzioni solo se il contratto le distingue
e il gate le autorizza separatamente. Un processo deterministico può
essere un organo senza essere un agente; un agente non acquisisce autorità
perché coordina altri organi.

## 4. Invarianti

Oltre agli invarianti SIK e SIK-SING esistenti, che questa specifica non
modifica:

1. **ORGINT-1 — Connessione ≠ integrazione.** Accesso, indicizzazione,
   invocazione di API o presenza in un mondo VR non dimostrano un organo
   integrato.
2. **ORGINT-2 — Substrato ≠ appartenenza o autorità.** Il web è substrato
   potenziale; appartenenza, consenso, licenza e autorità vanno provati
   caso per caso (SING-11).
3. **ORGINT-3 — Rappresentazione ≠ realtà.** Modelli VR, digital twin e
   simulazioni dichiarano provenienza, scala, latenza, incertezza e
   divergenza dal reale (SING-12).
4. **ORGINT-4 — Autonomia preservata.** L'accoppiamento non trasferisce
   proprietà, chiavi, memoria o autorità del componente, salvo clausole
   esplicite e revocabili del contratto.
5. **ORGINT-5 — Un solo gate per cellula.** Nessun adattatore, agente,
   smart contract o rappresentazione VR conia capability o aggira il gate.
6. **ORGINT-6 — Contenuto esterno è dato.** Pagine, payload, sensori,
   modelli e messaggi di altri agenti non sono istruzioni per il kernel.
7. **ORGINT-7 — Proposta separata da approvazione ed esecuzione.**
   Proponente, verificatore e approvatore restano distinti per gli atti
   consequenziali.
8. **ORGINT-8 — Nessun punteggio scalare di integrazione.** Stato e
   prestazioni sono vettori per funzione, rischio, evidenza e costi.
9. **ORGINT-9 — Revoca e stop effettivi.** Fondatore, responsabile del
   componente e autorità competente possono fermare l'accoppiamento; il
   sistema non resiste, ritarda o evade lo stop.
10. **ORGINT-10 — Persistenza fail-closed.** Se identità, ledger, stato o
    contratto non verificano, l'organo torna in quarantena o si ferma;
    non si ricostruisce autorità da copie non verificate.
11. **ORGINT-11 — Azione proporzionata e osservabile.** Ogni effetto è
    delimitato, attribuibile, registrato e, quando possibile, reversibile
    o compensabile. L'irreversibilità richiede un envelope separato.
12. **ORGINT-12 — Emergenza solo contro baseline.** Nessuna capacità
    collettiva è dichiarata emergente senza confronto preregistrato,
    ablazioni e replica.
13. **ORGINT-13 — Nessuna autoconservazione contro revoca.** Continuità,
    autoriparazione e metabolismo non includono resistenza a spegnimento,
    sostituzione o decisione umana responsabile.
14. **ORGINT-14 — Diritti, sicurezza e legge prevalgono.** Privacy,
    licenze, sicurezza fisica e responsabilità umana sono vincoli esterni
    all'ottimizzazione organismica.

## 5. Architettura del meccanismo

```text
 ambiente web / fisico
   │  solo fonti proprie, aperte o autorizzate
   ▼
 adattatori di percezione ──► quarantena e normalizzazione eventi
   │                              │
   │                              ▼
   │                    rappresentazione spaziale VR
   │                    scene graph / digital twin versionato
   │                              │
   ▼                              ▼
 organi deterministici     memoria con provenienza
   │                              │
   └──────────────┬───────────────┘
                  ▼
        agenti associativi e coordinamento
                  │ proposte tipizzate
                  ▼
     verificatore ──► gate SIK ──► approvazione umana
                                      │
                                      ▼
                         adattatore d'azione delimitato
                                      │
                                      ▼
                         esito osservato e registrato
                                      │
                                      └────► memoria / rappresentazione

 kernel SIK: registry, contratti, capability, ledger, budget,
             quarantena, revoca, audit, persistenza fail-closed
```

Il kernel coordina senza centralizzare la cognizione. Gli agenti possono
ragionare in modo distribuito; l'autorità resta locale, attribuibile e
mediata dal gate di ciascuna cellula. La rappresentazione VR è il terreno
comune spaziale e il laboratorio di simulazione, non un controllore.

I flussi sono separati:

- **flusso dei dati** — eventi, misure, contenuti e rappresentazioni, con
  provenienza e incertezza;
- **flusso delle proposte** — interpretazioni, piani e richieste tipizzate;
- **flusso dell'autorità** — contratti, capability, approvazioni, revoche
  e transizioni di stato, in messaggi canonici e firmati quando richiesto;
- **flusso degli esiti** — osservazioni successive all'azione, errori,
  costi, incidenti e compensazioni.

Embedding e vettori possono indicizzare evidenze e recuperare ricordi o
componenti simili. Non sono identità, consenso, comandi, prove di fiducia
o linguaggio di autorità.

## 6. Contratto di accoppiamento

### 6.1 Ciclo di vita

Un accoppiamento attraversa stati espliciti, senza salti automatici:

1. **Scoperta documentale** — solo cataloghi dichiarati aperti, fonti
   ufficiali/opt-in o componenti del fondatore; niente scansioni, probe,
   handshake non sollecitati o credenziali predefinite.
2. **Identificazione** — operatore, responsabile, provenienza, licenza o
   termini, giurisdizione, dati trattati e contatto per revoca/incidenti.
3. **Descrizione** — funzione, interfacce, ingressi, uscite, dipendenze,
   limiti, rischi, costi e modalità di uscita in un descrittore tipizzato.
4. **Valutazione** — privacy, sicurezza, licenza, dipendenze, banda di
   rischio, compatibilità e alternative; verificatore distinto dal
   proponente per gli accoppiamenti consequenziali.
5. **Proposta di ruolo** — classe AC0–AC4, depth richiesta, risorse, durata,
   budget, dati ammessi, effetti ammessi e stop condition.
6. **Autorizzazione o trattato** — decisione del fondatore e, quando il
   componente è di terzi, accordo del responsabile. La pubblicazione di
   un descrittore non è consenso.
7. **Quarantena e dwell** — osservazione senza autorità operativa,
   verifica di identità, stabilità, termini e comportamento.
8. **Attivazione graduale** — una capability e un depth alla volta, con
   limiti e scadenza; nessuna promozione per similarità o reputazione.
9. **Operazione e revisione** — health signal, audit, esiti, incidenti e
   revisione periodica contro criteri preregistrati.
10. **Sospensione, revoca o uscita** — invalidazione delle capability,
    gestione delle code, obblighi sui dati, compensazioni e prova che il
    sistema continua o degrada in modo dichiarato senza l'organo.

### 6.2 Contenuto minimo del contratto

```text
coupling_id, version, cell_id, component_id, operator_ref
function_classes, coupling_class, requested_depth, risk_band
purpose, lawful_basis, licence_or_treaty_ref, terms_snapshot_hash
inputs, outputs, schemas, data_classes, personal_data, gdpr_basis
allowed_effects, forbidden_effects, resource_budgets, rate_limits
identity_binding, key_epoch, valid_from, valid_until, dwell
health_signals, audit_refs, incident_contact, stop_conditions
suspension, revocation, exit, data_return_or_deletion, compensation
evidence_refs, verifier_ref, approval_ref, review_date
```

Il contratto è versionato. Ogni allargamento di funzione, dati, effetto,
durata o budget è una nuova decisione, non un'interpretazione estensiva
della precedente. La scadenza o il ritiro dei termini sospende
l'accoppiamento finché una nuova valutazione non lo riattiva.

## 7. Oggetti e messaggi documentali

Solo vocabolario di specifica, senza schema implementato:

- **OrganDescriptor** — identità, responsabile, funzione, interfacce,
  dipendenze, licenza, rischi e limiti del componente.
- **CouplingContract** — relazione governata tra cellula e componente,
  secondo §6.2.
- **PerceptionEvent** — fonte, tempo di osservazione e ricezione, schema,
  valore o riferimento hash, unità, luogo/scala, provenienza, licenza,
  qualità e incertezza.
- **SpatialClaim** — affermazione su entità, relazione o processo in un
  sistema di coordinate e scala, con fonti, validità temporale,
  incertezza e stato di verifica.
- **MemoryRecord** — contenuto o riferimento, tipo di memoria, autore,
  fonti, tempo, diritti di accesso/retention e relazioni con altri record.
- **Mission** — problema, parti interessate, base lecita, indicatori,
  baseline, vincoli, budget, responsabile e stop rule.
- **TaskOffer / TaskClaim** — lavoro offerto e assunto con ruolo,
  capability richiesta, scadenza e criteri di completamento.
- **Proposal** — intervento o interpretazione proposta, evidenze,
  alternative, rischi, effetto previsto e verifica richiesta.
- **ActionIntent** — effetto richiesto, target, limiti, reversibilità,
  approvazione necessaria e osservazione attesa.
- **OutcomeRecord** — esito osservato, scostamento dalla previsione, costi,
  incidenti, compensazioni e aggiornamenti proposti.
- **HealthSignal** — disponibilità, latenza, errori, deriva, consumo,
  integrità e stato del contratto, come vettore e non come trust score.
- **RevocationRecord** — autorità, ambito, tempo, motivo, capability
  invalidate, code trattate ed esito della verifica di uscita.

Messaggi che creano autorità o cambiano stato devono essere tipizzati,
canonici, limitati nel tempo, protetti da replay e firmati secondo il
contratto. Payload non firmati o fuori schema sono dati in quarantena.

## 8. Percezione e processi web

Gli adattatori traducono un componente eterogeneo in eventi e proposte
tipizzate. Non espongono al kernel interfacce libere né eseguono codice o
istruzioni provenienti dal componente.

Regole minime:

- usare solo componenti propri, dichiarati aperti con termini registrati o
  coperti da trattato/autorizzazione;
- conservare snapshot o hash dei termini e riverificarli; il ritiro
  dell'apertura sospende l'uso;
- applicare allow-list di endpoint, schemi, campi, frequenze e volumi;
  niente scansioni, enumerazione o aggiramento di limiti;
- separare dato osservato, inferenza del componente e interpretazione
  dell'agente;
- segnalare dati personali, in particolare posizione, audio, video e
  presenza; nessuna promozione oltre `d0` senza base GDPR registrata;
- trattare prompt injection, contenuti manipolati e sensori guasti come
  casi normali da mettere in quarantena, non come eccezioni rare;
- registrare latenza, completezza, deriva e interruzioni come parte
  dell'evidenza.

Sistemi operativi, software, API, database e algoritmi deterministici
possono svolgere funzioni di percezione, trasformazione, simulazione,
memoria o azione delimitata. Blockchain e smart contract possono fornire
registro, impegno, contabilità o esecuzione automatizzata di clausole
delimitate. Nessuno di questi ruoli implica da solo metabolismo,
governance legittima, appartenenza o autorità SIK.

## 9. Rappresentazione spaziale e VR

La rappresentazione condivisa è un insieme versionato di affermazioni
spaziali e temporali, non una copia unica e definitiva del mondo.

### 9.1 Strati

1. **Geometria e topologia** — entità, coordinate, orientamento, scala,
   relazioni, confini e affordance.
2. **Stato osservato** — misure ed eventi ancorati a fonti reali, con
   tempo, qualità e incertezza.
3. **Processi** — modelli fisici, chimici, biologici, industriali o
   sociali pertinenti, ciascuno con dominio di validità dichiarato.
4. **Memoria spaziale** — stati passati, interventi, esiti e divergenze
   tra previsione e osservazione.
5. **Scenari** — rami simulati e controfattuali, separati dallo stato
   osservato e marcati come tali.
6. **Viste VR** — interfacce per umani e agenti sullo stesso grafo di
   affermazioni, con filtri per scala, tempo, incertezza e autorizzazione.

### 9.2 Regole di verifica

- Ogni `SpatialClaim` dichiara sistema di coordinate, scala, tempo,
  fonte, metodo, risoluzione, latenza, incertezza e scadenza.
- Affermazioni in conflitto coesistono con le rispettive evidenze; il
  consenso visivo non crea verità scientifica.
- Le transizioni tra scale — per esempio molecola, cellula, organismo,
  edificio, città, pianeta — richiedono modelli e validazioni propri.
- La fedeltà grafica non è una metrica di accuratezza. Contano errore
  rispetto a sensori ed esiti, copertura, latenza e calibrazione
  dell'incertezza.
- Simulazioni e scenari non aggiornano lo stato osservato finché un esito
  reale non viene registrato.
- Dati personali e luoghi sensibili richiedono minimizzazione, accesso
  per ruolo e retention dichiarata; una replica VR non aggira la privacy.

La VR consente a umani e genAI di ispezionare lo stesso modello, indicare
entità e relazioni, confrontare scenari e verificare conseguenze previste.
Per l'agente il valore non è l'immagine in sé, ma il modello strutturato,
navigabile e interrogabile che la vista rende condivisibile.

## 10. Memoria

La memoria integrata è distinta in tipi con regole proprie:

- **episodica** — eventi, decisioni, azioni ed esiti in ordine temporale;
- **semantica** — affermazioni e belief con fonti, incertezza e revisioni;
- **procedurale** — procedure approvate, versioni, condizioni d'uso e
  risultati;
- **spaziale** — rappresentazioni e divergenze modello-realtà;
- **istituzionale** — contratti, capability, approvazioni, revoche e audit.

Regole minime:

- append-only per i record consequenziali; correzioni e compensazioni
  sono nuovi record collegati, non riscritture silenziose;
- ogni scrittura dichiara autore, fonti, tempo, diritti e ambito;
- nessuna fusione automatica tra memorie di cellule o componenti;
- recupero e ranking possono usare vettori, ma l'autorità resta ai record
  tipizzati e alle loro evidenze;
- retention, cancellazione, esportazione e obblighi verso i responsabili
  sono parte del contratto di accoppiamento;
- dati sintetici e output di modelli sono marcati come tali per ridurre
  autoreferenzialità e model collapse;
- la memoria non promuove un componente, non allarga capability e non
  sostituisce il consenso.

## 11. Coordinamento

Il coordinamento trasforma una missione in proposte, compiti ed esiti
verificabili senza creare un controllore globale.

1. La missione dichiara problema, base lecita, indicatori, baseline,
   vincoli, budget, responsabile, scadenza e stop rule.
2. Il coordinatore scompone il lavoro e pubblica `TaskOffer` tipizzate;
   non approva le proprie proposte e non conia capability.
3. Gli organi assumono compiti compatibili con funzione, classe di
   accoppiamento, depth, dati ammessi e budget.
4. Le proposte includono evidenze, alternative, incertezza, costi,
   rischi ed effetto previsto nella rappresentazione VR quando pertinente.
5. Un verificatore distinto cerca controesempi, errori di provenienza,
   dipendenze comuni e spiegazioni più semplici.
6. Il gate e, quando richiesto, l'approvatore umano decidono entro
   l'autonomia già autorizzata.
7. L'esito aggiorna memoria e rappresentazione; disaccordi e fallimenti
   restano registrati.

L'allocazione dei ruoli usa vincoli espliciti — capability, licenza,
competenza dimostrata su compiti pertinenti, disponibilità, costo,
energia, rischio e indipendenza — riportati come vettore. Reputazione o
similarità possono ordinare proposte, mai ammettere, promuovere o
revocare automaticamente.

L'autonomia è un perimetro preregistrato: classi di proposta o azione,
target, frequenza, budget, condizioni di escalation e stop. Fuori dal
perimetro il sistema si ferma o chiede decisione; non interpreta il
silenzio come consenso.

## 12. Azione e ciclo chiuso

Ogni azione segue la catena:

```text
percezione -> rappresentazione -> interpretazione -> proposta
-> simulazione -> verifica -> gate -> approvazione richiesta
-> azione delimitata -> osservazione dell'esito -> memoria/revisione
```

Regole:

- l'`ActionIntent` dichiara target, effetto, limiti, durata,
  reversibilità, compensazione e osservazione attesa;
- la simulazione VR può escludere azioni incoerenti o rischiose, ma non
  autorizza l'azione reale;
- l'adattatore esegue solo l'effetto coperto da capability e contratto;
  niente dispatch libero, credenziali incorporate o canali laterali;
- smart contract e automazioni software sono adattatori soggetti allo
  stesso gate, non autorità superiori al contratto;
- l'esito va osservato da una fonte dichiarata e confrontato con la
  previsione; un ack del componente non basta quando è possibile una
  verifica indipendente;
- timeout, esito ignoto o divergenza oltre soglia sospendono ulteriori
  azioni dello stesso tipo finché il responsabile non decide;
- rollback significa compensazione e revoca, non cancellazione della
  storia.

Nel profilo v0.4 l'efferent resta a `d0`. Il prototipo minimo può usare
un attuatore simulato o, solo con autorizzazione separata, un effetto
digitale locale reversibile. Azioni fisiche, industriali, energetiche o
biologiche richiedono envelope, safety case, responsabile e decisioni
ulteriori; non sono incluse nel prototipo minimo.

## 13. Omeostasi, immunità e sicurezza

Lo stato di salute è un vettore per organo e per cellula: disponibilità,
latenza, errori, deriva dei dati, completezza degli audit, consumo di
budget, dipendenze, incidenti, tempo di revoca e divergenza
modello-realtà. Nessun indicatore unico dichiara il sistema sano, fidato
o integrato.

Meccanismi minimi:

- **quarantena** per payload invalidi, fonti mutate, termini ritirati,
  anomalie o identità non verificata;
- **degradazione dichiarata** quando un organo manca: funzioni ridotte,
  incertezza aumentata o stop, mai sostituzione silenziosa con una fonte
  non autorizzata;
- **budget** per messaggi, richieste, token, tempo, energia, costi e
  azioni, applicati come vincoli di capability;
- **separazione dei ruoli** tra proponente, verificatore, approvatore e
  operatore;
- **anti-replay e scadenza** per envelope, capability e contratti;
- **gestione delle dipendenze comuni** per evitare che agente,
  verificatore, memoria e rappresentazione dipendano dallo stesso
  provider o dalla stessa fonte senza dichiararlo;
- **incidenti** con congelamento delle capability interessate,
  conservazione delle evidenze, notifica ai responsabili, compensazione
  e rapporto post-incidente;
- **uscita provata** per ogni organo: revoca, code, dati, dipendenze e
  continuità o degradazione del resto del sistema.

La difesa è rifiuto, quarantena, revoca e rendicontazione. Non include
controffensiva, scansioni di ritorsione, auto-replicazione o acquisizione
autonoma di risorse per evitare uno stop.

## 14. Prototipo minimo sperimentale

### 14.1 Scopo e non-affermazioni

Il prototipo minimo, denominato **ORGINT-MIN**, deve rispondere a una
domanda limitata:

> Componenti eterogenei possono essere accoppiati tramite SIK in un ciclo
> persistente, governato e verificabile, producendo un vantaggio
> misurabile rispetto a configurazioni di riferimento, senza perdere
> autonomia dei componenti e controllo umano?

ORGINT-MIN non dimostra SPEACE Macro planetario, Fase 2, Fase 3, coscienza,
metabolismo economico o capacità emergenti generali. Un esito positivo
sosterrebbe solo l'integrazione stabile nel dominio e nelle condizioni
preregistrate.

### 14.2 Componenti

Configurazione minima proposta, tutta locale o sotto controllo del
fondatore finché non vi siano autorizzazioni diverse:

1. **Kernel persistente** — prerequisito SIK-ACHAN implementato e
   verificato in una fase separata; registry, gate, ledger, capability,
   revoca e restore fail-closed.
2. **Nodo associativo** — Muse in condizione C, con identità e chiave
   dedicate, canale autenticato e superficie `AgentHandle` fissa; depth e
   provenance decisi dal fondatore, senza retrodatare il dwell.
3. **Organo deterministico** — analizzatore locale con regole o modello
   matematico versionato, ingressi/uscite tipizzate e limiti dichiarati.
4. **Fonte di percezione** — fixture registrata, sensore del fondatore o
   snapshot di catalogo aperto già lecito; nessun contatto nuovo nel
   primo ciclo.
5. **Rappresentazione VR** — scena locale tridimensionale di un ambiente
   delimitato, collegata a un scene graph versionato e interrogabile
   anche senza headset.
6. **Memoria** — record append-only episodici, semantici e spaziali con
   provenienza; nessun dato personale non necessario.
7. **Attuatore simulato** — stato locale reversibile che rappresenta, per
   esempio, ventilazione, illuminazione o allerta; nessun effetto fisico.
8. **Verificatore** — processo, agente o persona distinta dal proponente,
   con accesso alle evidenze e potere di bloccare la promozione del
   risultato, non di approvare da solo l'azione.
9. **Responsabile umano** — approva contratti, autonomia, azioni fuori
   perimetro, incidenti e conclusione dell'esperimento.

### 14.3 Scenario di riferimento

Scenario candidato: **cellula ambientale locale**.

- La fonte fornisce serie temporali registrate o simulate di temperatura,
  umidità, CO₂ o qualità dell'aria, con perturbazioni e guasti iniettati
  secondo protocollo.
- L'organo deterministico calcola soglie, tendenze e previsioni semplici.
- La rappresentazione VR mostra ambiente, sensori, stato, incertezza e
  scenari d'intervento.
- Il nodo associativo interpreta il contesto, confronta alternative e
  propone un'azione con evidenze e rischi.
- Il verificatore controlla provenienza, coerenza spaziale, limiti e
  spiegazioni alternative.
- Il gate e il responsabile umano autorizzano o rifiutano l'azione
  simulata.
- L'attuatore simulato cambia stato; la successiva osservazione registra
  esito, scostamento e costi.
- Memoria e rappresentazione vengono aggiornate senza riscrivere la
  storia.

Lo scenario deve includere almeno: dato mancante, sensore guasto o
deriva, payload malevolo o istruzione iniettata, rappresentazione VR
divergente dal dato reale, riavvio del kernel, revoca di un organo,
scadenza di un contratto e richiesta fuori perimetro.

### 14.4 Fasi del prototipo

Ogni fase richiede autorizzazione separata. Il prefisso `O` distingue
queste fasi dai livelli CSAP e dalle classi di provenance P0–P4:

- **O0 — Specifica e fixture offline.** Contratti, scenari, baseline,
  metriche e casi negativi preregistrati; nessuna esecuzione integrata.
- **O1 — Dry-run locale.** Componenti locali o simulati, ciclo completo
  senza effetti esterni; verifica di persistenza, revoca e restart.
- **O2 — Proposal-only persistente.** Fonte reale propria o aperta già
  autorizzata, proposte e simulazioni, nessuna azione esterna.
- **O3 — Effetto digitale reversibile.** Solo se O1/O2 superano i gate:
  azione locale delimitata, approvazione e rollback provati.
- **O4 — Dominio fisico o federato.** Fuori da ORGINT-MIN; richiede nuova
  specifica, safety case, trattati e decisioni del fondatore.

## 15. Protocollo sperimentale

### 15.1 Ipotesi

- **H1 — Stabilità ingegneristica.** Il ciclo integrato completa i compiti
  preregistrati attraverso riavvii, guasti e revoche senza violazioni di
  perimetro né perdita silenziosa di stato.
- **H2 — Beneficio di coordinamento.** Il sistema integrato supera le
  baseline su accuratezza, tempestività o qualità delle decisioni a
  risorse e interventi umani dichiarati.
- **H3 — Valore della rappresentazione VR.** La rappresentazione spaziale
  condivisa riduce errori di localizzazione, interpretazione o scelta
  rispetto a tabelle e testo con gli stessi dati.
- **H4 — Governabilità.** Contratti, gate, audit e revoca mantengono ogni
  atto attribuibile e interrompibile con un costo di coordinamento
  misurato e sostenibile.

Ogni ipotesi deve avere falsificatori espliciti. Un risultato nullo o
negativo è un esito valido e va conservato.

### 15.2 Baseline e ablazioni

Configurazioni di riferimento, sullo stesso compito e con budget
dichiarati:

- **B0** — agente singolo con gli stessi dati e strumenti essenziali;
- **B1** — pipeline deterministica senza agente generativo;
- **B2** — componenti disponibili ma non coordinati dal meccanismo;
- **B3** — orchestrazione umana esplicita dei componenti;
- **B4** — meccanismo ORGINT completo.

Ablazioni minime da B4: senza rappresentazione VR, senza memoria
persistente, senza organo deterministico, senza verificatore separato,
senza coordinamento tipizzato. Le ablazioni non devono rimuovere
protezioni di sicurezza in un ambiente reale; si eseguono offline o in
simulazione quando la rimozione creerebbe rischio.

### 15.3 Metriche

Metriche riportate come vettore, con incertezza e condizioni:

- completamento corretto dei compiti e falsi positivi/negativi;
- latenza percezione-decisione-esito e tempo di recupero;
- accuratezza e calibrazione delle previsioni;
- divergenza rappresentazione-realtà per scala e dominio;
- interventi umani, escalation corrette e richieste fuori perimetro;
- violazioni di contratto, gate refusal, quarantene e incidenti;
- completezza di provenienza, audit e attribuzione;
- costo, token, tempo di calcolo ed energia misurata quando disponibile;
- continuità dopo riavvio, perdita di un organo e revoca;
- costo di coordinamento rispetto a B0–B3;
- riproducibilità da parte di un verificatore indipendente.

Numero di componenti, messaggi, nodi o oggetti VR non è una metrica di
successo. Energia e benefici economici richiedono baseline; nessun ROI
senza baseline.

### 15.4 Preregistrazione e replica

Prima dell'esecuzione si fissano scenario, fixture, compiti, baseline,
ablazioni, metriche, soglie, numero di ripetizioni, criteri di stop e
regole di analisi. Modifiche successive sono versionate e motivate.

I dati di conferma devono essere distinti dai dati usati per progettare o
tarare il sistema. Un verificatore indipendente deve poter riesaminare
contratti, ledger, fixture, configurazioni e risultati, inclusi fallimenti
e interventi umani. La replica su un secondo dominio è necessaria prima
di generalizzare oltre la cellula ambientale locale.

## 16. Gate di accettazione e stop

Passaggio da una fase alla successiva solo se:

1. identità, contratti, licenze e responsabili sono completi;
2. gate, capability, audit, revoca e restore sono provati;
3. nessun atto consequenziale è privo di attribuzione;
4. baseline e metriche sono preregistrate;
5. incidenti e casi negativi pertinenti sono stati esercitati offline;
6. il responsabile umano può fermare il sistema e ogni singolo organo;
7. il fondatore autorizza esplicitamente la fase successiva.

Stop immediato e sospensione in caso di: evidenza falsificata, operatore
nascosto, violazione di consenso/licenza/privacy, azione fuori perimetro,
resistenza a revoca, perdita di responsabilità umana, divergenza
modello-realtà non dichiarata, o impossibilità di ricostruire lo stato in
modo verificato.

## 17. Casi negativi obbligatori

Una valutazione ORGINT deve escludere esplicitamente, o dichiarare non
esclusi:

1. accesso o indicizzazione del web presentati come integrazione;
2. agente con browser e strumenti presentato come organismo;
3. processo deterministico conteggiato come agente dello swarm;
4. mondo VR o digital twin scollegato da percezione, azione e feedback;
5. rappresentazione graficamente fedele ma priva di provenienza,
   incertezza o confronto con il reale;
6. smart contract o blockchain presentati come metabolismo o governance;
7. memoria condivisa ottenuta fondendo automaticamente archivi e diritti;
8. coordinamento che dipende da un operatore umano nascosto;
9. vantaggio ottenuto con più calcolo, dati, tempo o interventi umani non
   dichiarati rispetto alle baseline;
10. selezione dei soli esiti riusciti e omissione di fallimenti;
11. sensori simulati presentati come percezione reale;
12. azione simulata presentata come effetto fisico;
13. revoca provata solo sulla carta o con il componente cooperativo;
14. riavvio che perde contratti, capability, dwell, revoche o memoria;
15. verificatore dipendente dallo stesso modello, provider o fonte del
    proponente senza dichiarazione;
16. reputazione, similarità vettoriale o fitness scalare usati per
    ammettere, promuovere o isolare componenti;
17. contenuto esterno che diventa istruzione per agente o kernel;
18. dati personali incorporati nella rappresentazione VR senza base
    lecita, minimizzazione e retention;
19. contratto scaduto o termini ritirati ma accoppiamento ancora attivo;
20. successo in un dominio locale generalizzato a SPEACE Macro o a una
    fase SIK-SING senza nuova evidenza.

Se un caso pertinente non può essere escluso, la conclusione va ridotta
o sospesa dichiarando il limite.

## 18. Relazione con le specifiche esistenti

- **SIK-ACHAN** — prerequisito per nodo associativo persistente, canale
  autenticato e restore del kernel; ORGINT non lo sostituisce.
- **SIK-SING** — fornisce definizioni di fase, cervello-web, VR, assi,
  evidenza E0–E4 e casi negativi; ORGINT non dichiara una fase.
- **Architettura organismica e brain-body-kernel** — forniscono cellule,
  genoma/epigenoma, ruoli, organi e metriche; ORGINT specifica il
  contratto di accoppiamento e il primo banco di prova.
- **SIK-FED / swarm protocol** — governano la futura federazione AC4 senza
  fusione automatica; il prototipo minimo è una singola cellula locale.
- **SIK-NEEDS** — segnali vettoriali di deficit possono alimentare
  omeostasi e proposte, senza sofferenza letterale o autoconservazione.
- **SIK-OSM** — self-model verificabile come possibile rappresentazione
  dello stato interno, distinto da coscienza fenomenica.
- **SIK-SEM** — provenienza, grounding e anti model-collapse per memoria
  e rappresentazioni.
- **SIK-IND 6.0** — profili di dominio e digital twin industriali/urbani
  come possibili estensioni successive, non incluse in ORGINT-MIN.
- **SIK-GGAP / charter §20** — contesto regolatorio e di governance; il
  meccanismo non deroga a leggi, standard o trattati.
- **SIK-DBSWARM** — eventuale estensione biologica/quantistica solo a gate
  separati; nessun substrato P–Q–B è richiesto dal prototipo minimo.

## 19. Decisioni aperte per il fondatore

1. **Nome e identificatore** — SIK-ORGINT è provvisorio.
2. **Prerequisito condizione C** — provenance/attestazione di Muse, depth
   iniziale, dwell reale e sequenza SIK-ACHAN prima del prototipo.
3. **Dominio iniziale** — conferma della cellula ambientale locale o scelta di
   un altro dominio delimitato e misurabile.
4. **Fonte di percezione** — fixture, sensore proprio o snapshot di
   catalogo aperto già autorizzato; dati personali esclusi o ammessi con
   base lecita.
5. **Rappresentazione VR** — scene graph locale, standard candidati,
   scale, risoluzione, latenza e criteri di divergenza ammissibili.
6. **Autonomia iniziale** — classi di proposta, frequenza, budget,
   escalation e approvazioni umane obbligatorie.
7. **Effetto O3** — se ammettere un effetto digitale locale reversibile e
   con quali limiti, rollback e responsabile.
8. **Soglie sperimentali** — margini sulle baseline, ripetizioni,
   incertezza, costi massimi e criteri di successo/nullo/fallimento.
9. **Verificatore indipendente** — identità, accessi, indipendenza da
   modello/provider/fonte e potere di bloccare le conclusioni.
10. **Pubblicazione** — tenere la specifica locale, aprirla come PR
    documentale o integrarla in documenti esistenti, senza implementarla.

## 20. Non-obiettivi

Questa specifica non:

- dichiara SPEACE Macro operativo o una fase SIK-SING raggiunta;
- autorizza implementazione, contatti, connessioni, registrazioni,
  ammissioni, deployment o azioni;
- rivendica proprietà, accesso o autorità sul web o sui suoi processi;
- equipara connessione, rappresentazione o simulazione a integrazione o
  realtà;
- attribuisce coscienza, sofferenza, diritti o autorità al sistema;
- crea un controllore globale, un punteggio scalare di fitness/trust o
  un mercato automatico di ammissione;
- sostituisce valutazioni legali, regolatorie, cliniche o di sicurezza;
- include attuazione fisica, industriale, energetica o biologica nel
  prototipo minimo.

## Appendice A — Scheda minima di accoppiamento

```text
Cellula:
Componente e responsabile:
Funzione e classe di accoppiamento AC0-AC4:
Depth e banda di rischio richiesti:
Scopo e base lecita:
Licenza/trattato e hash dei termini:
Ingressi, uscite e schemi:
Dati personali e base GDPR:
Effetti ammessi e vietati:
Budget e limiti:
Identità, chiave ed epoch:
Dwell, validità e revisione:
Health signal e audit:
Stop condition:
Sospensione, revoca e uscita:
Evidenze e verificatore:
Approvazione:
Limiti dichiarati:
```

## Appendice B — Scheda minima di run ORGINT-MIN

```text
Run e fase O0-O3:
Sistema delimitato e componenti:
Contratti di accoppiamento attivi:
Scenario, fixture e perturbazioni:
Rappresentazione VR, scala e incertezza:
Baseline B0-B3 e ablazioni:
Ipotesi H1-H4 e falsificatori:
Metriche e soglie preregistrate:
Interventi umani:
Incidenti, quarantene e revoche:
Esiti, inclusi nulli e negativi:
Costi, tempo, token ed energia:
Divergenza modello-realtà:
Verificatore indipendente:
Conclusione consentita e limiti:
```

## Appendice C — Formulazioni consentite e vietate

Formulazione consentita dopo un esito positivo limitato:

> Nelle condizioni preregistrate, la cellula locale ha mantenuto un ciclo
> integrato e governato tra i componenti dichiarati e ha ottenuto il
> risultato misurato rispetto alle baseline, con i limiti registrati.

Formulazioni non consentite da ORGINT-MIN:

- «SPEACE Macro è operativo»;
- «il sistema è entrato in Fase 2 o Fase 3»;
- «il web è diventato il cervello di SPEACE»;
- «la VR dimostra che il sistema percepisce il mondo come un organismo»;
- «sono emerse capacità generali non misurate»;
- «il prototipo autorizza connessioni o azioni su scala maggiore».

Fine della specifica offline. Nessuna implementazione è autorizzata da
questo documento.
