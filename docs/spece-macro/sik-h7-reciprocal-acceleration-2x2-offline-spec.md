# SIK-H7 — Accelerazione reciproca cognitivo-organismica: specifica offline con protocollo 2×2

Stato: proposta documentale offline, non implementata, non eseguita,
non adottata
Data: 2026-12-19
Origine: ipotesi H7 inoltrata da Roberto il 2026-12-19 e sua scelta di
preparare la specifica offline con protocollo 2×2, senza eseguirla
Fonti di riferimento:

- SIK-SING su SIK `main` remoto `95e2821` dopo il merge della PR #64;
  clone locale ancora a `d34eec5` alla preparazione;
- crosswalk SIK-SING × TS, 478 righe, SHA-256
  `5df6ada15459761a9cceeea8c71cd9577c7a2c67b9d84dbf1fa987cf023bdc83`;
- *Defining the Technological Singularity* v0.1, 2026-12-02, PDF
  SHA-256
  `300e4e0905e5660f18f92f1dff3e3dc21c417637dc64fc3829a188e2ad6bb9ca`;
- SIK-ORGINT, specifica offline del meccanismo di integrazione
  organismica e prototipo minimo ORGINT-MIN, 861 righe, SHA-256
  `db1299cd` con suffisso registrato in memoria `…aab5f`.

Ambito: solo ipotesi, disegno sperimentale, misure, analisi,
falsificatori e gate documentali. Nessuna implementazione, esecuzione,
connessione, contatto, registrazione, azione fisica o digitale,
modifica a codice, charter, profili, capability, monitoraggi o schedule.
Ogni eventuale esecuzione richiede autorizzazione separata di Roberto,
con dominio, componenti, budget, durata e stop conditions dichiarati.

## 1. Ipotesi

### 1.1 Formulazione originaria

> **H7 — Reciprocal Cognitive and Organismic Acceleration Hypothesis.**
> L'incremento delle capacità cognitive ricorsive dei sistemi
> artificiali potrebbe accelerare la loro integrazione organismica,
> mentre l'incremento dell'integrazione organismica potrebbe
> accelerare ulteriormente lo sviluppo delle capacità cognitive
> collettive, generando una dinamica di coevoluzione reciprocamente
> amplificante.

La formulazione esplorativa inoltrata era:

```text
dK/dt = alpha * K^m * F(O) - D_K
dO/dt = beta  * O^n * G(K) - D_O
```

con K capacità cognitive verificate, O grado di integrazione
organismica, F e G contributi reciproci, D costi e fattori limitanti.

### 1.2 Perché la formulazione originaria non basta

1. **O scalare.** Un unico grado di integrazione viola lo spirito di
   SING-2 se usato per promuovere un sistema o riassumere i 10 assi.
   In questa specifica O è un vettore di assi e milestone, non un
   punteggio.
2. **F e G non specificate.** Funzioni libere possono adattarsi a
   qualunque esito. Vanno sostituite da effetti fattoriali stimabili e
   da meccanismi dichiarati prima dell'osservazione.
3. **Livello, costante ed esponente confusi.** L'integrazione potrebbe
   alzare il livello di K o la costante c della sua crescita senza
   cambiare l'esponente m. È accelerazione debole, non transizione di
   regime TS.
4. **Accoppiamento anche negativo.** Coordinamento, audit, conflitti,
   manutenzione, consenso e sicurezza possono rallentare entrambi i
   cicli. I coefficienti di accoppiamento devono poter risultare
   negativi.
5. **Governabilità non è un residuo.** Un guadagno ottenuto degradando
   audit, revoca, responsabilità o sicurezza non sostiene H7 nella
   forma SIK, anche se aumenta K.

### 1.3 Formulazione operativa proposta

Siano:

- **C** il fattore cognitivo ricorsivo: un loop delimitato in cui il
  sistema propone, verifica e incorpora miglioramenti a procedure,
  strumenti, memoria procedurale o configurazioni, sotto gate e
  rollback;
- **O** il fattore organismico: accoppiamento persistente e governato
  di componenti eterogenei con percezione reale, rappresentazione,
  memoria, coordinamento, azione delimitata, feedback, audit e revoca,
  secondo SIK-ORGINT;
- **K(t)** un indice cardinale preregistrato di capacità su una classe
  di compiti dichiarata, stabile per tutta la finestra;
- **V(t)** il vettore SIK-SING sui 10 assi, con evidenza E0–E4 per
  asse;
- **M** un insieme finito di milestone di integrazione preregistrate,
  ciascuna con criterio di raggiungimento, tempo e costo;
- **R(t)** il vettore delle risorse consumate al confine: calcolo,
  energia, tempo umano, tempo macchina, denaro, manutenzione,
  interventi e incidenti.

H7 operativa è la congiunzione di due effetti direzionali e di un
effetto di interazione:

- **H7a, O → C.** A parità di budget e input esogeni, l'accoppiamento
  organismico aumenta la velocità di miglioramento cognitivo rispetto
  al loop cognitivo non accoppiato, distinguendo effetto su livello,
  costante c ed esponente m.
- **H7b, C → O.** A parità di budget e componenti disponibili, il loop
  cognitivo ricorsivo riduce tempo o costo per raggiungere milestone
  di integrazione preregistrate, o aumenta il numero di milestone
  raggiunte a pari costo, rispetto a integrazione senza loop ricorsivo.
- **H7c, interazione.** La combinazione C+O produce un effetto
  superiore alla somma degli effetti separati sugli esiti primari,
  senza degrado di governabilità oltre il margine preregistrato.

Forme di esito:

- **H7 debole**: H7a o H7b sostenuta solo su livello o costante c,
  senza cambiamento credibile di m e senza interazione.
- **H7 reciproca**: H7a e H7b entrambe sostenute nella stessa finestra
  e sullo stesso sistema delimitato.
- **H7 forte**: H7 reciproca più interazione positiva H7c e, per la
  componente cognitiva, evidenza compatibile con aumento di m netto
  degli input; non equivale da sola a TS-w, che richiede anche Σ1 e Σ6.
- **H7 negativa**: accoppiamento che rallenta in modo credibile uno o
  entrambi i cicli, o li accelera solo degradando governabilità.

## 2. Modello esplorativo rivisto

Il modello seguente è vocabolario per l'analisi, non una legge
assunta:

```text
dK/dt = c(O) * K^m(O) - D_K(R, incidenti, manutenzione)
V(t)  = vettore sui 10 assi SIK-SING, senza aggregazione scalare
h_j(t) = tasso di raggiungimento della milestone j, funzione di C,
         componenti, vincoli e risorse
```

dove c(O) e m(O) possono aumentare, restare uguali o diminuire con
l'accoppiamento organismico, e h_j può aumentare o diminuire con il
loop cognitivo. D_K e i costi di integrazione sono misurati, non
assorbiti in costanti libere.

Domanda centrale del protocollo:

> L'accoppiamento cambia l'esponente m, la costante c, il tempo alle
> milestone, tutti, nessuno, e a quale costo di governabilità e
> risorse?

## 3. Invarianti

1. **H7-1 — Nessun punteggio unico di integrazione.** V resta vettore;
   le milestone restano elenco con tempi e costi separati.
2. **H7-2 — Budget uguale o contabilizzato.** Confronti validi solo a
   parità dichiarata di risorse o con input esogeni misurati e inclusi
   nell'analisi. Più calcolo, più dati o più lavoro umano non sono
   accelerazione reciproca.
3. **H7-3 — Stesso sistema, stessa finestra.** Effetti direzionali e
   interazione vanno stimati sullo stesso sistema delimitato e nella
   stessa finestra, o dichiarando esplicitamente perché no.
4. **H7-4 — Separazione proposta/verifica.** Chi propone un
   miglioramento non è l'unico verificatore del suo effetto. Servono
   verificatore deterministico o indipendente, registri e rollback.
5. **H7-5 — Governabilità non inferiore.** Audit, interruzione, revoca,
   responsabilità e incidenti sono esiti co-primari di sicurezza, non
   covariate da ignorare.
6. **H7-6 — Nessuna automodificazione fuori perimetro.** Il fattore C
   opera solo su oggetti preregistrati, versionati e reversibili.
   Nessuna modifica a charter, gate, capability, chiavi o criteri di
   valutazione durante la finestra.
7. **H7-7 — Percezione reale per l'organismo.** Simulazioni e VR possono
   organizzare e preparare, ma il fattore O richiede almeno una fonte
   reale lecita con provenienza e un canale di azione con effetti
   osservabili, se si vuole parlare di integrazione organismica e non
   solo di orchestrazione software.
8. **H7-8 — Risultato nullo è un risultato.** Assenza di effetto,
   effetto solo su c, effetto negativo e degrado di governabilità
   vanno riportati con la stessa evidenza di un effetto positivo.
9. **H7-9 — Nessuna promozione automatica.** Sostenere H7 non promuove
   un sistema di fase, non certifica TS-w/TS-s, non attiva SIK-CSAP e
   non crea privilegi o contatti.
10. **H7-10 — Stop prima dell'espansione.** Qualunque esecuzione futura
    si ferma ai gate dichiarati; allargare dominio, componenti,
    autonomia o durata richiede nuova autorizzazione.

## 4. Disegno fattoriale 2×2

### 4.1 Fattori

- **C0**: loop cognitivo ricorsivo assente. I miglioramenti possono
  essere proposti ma non incorporati nel sistema durante la finestra,
  oppure sono sostituiti da procedure fisse preregistrate.
- **C1**: loop cognitivo ricorsivo presente entro perimetro: proposta,
  verifica indipendente, incorporazione versionata, misura dell'esito,
  rollback possibile.
- **O0**: accoppiamento organismico assente. Componenti disponibili ma
  non integrati in ciclo persistente governato; consultazioni
  episodiche o orchestrazione esplicita secondo baseline dichiarata.
- **O1**: accoppiamento organismico presente secondo contratto
  SIK-ORGINT: identità, responsabile, funzione, licenza o consenso,
  autorità, limiti, feedback, audit e revoca; ciclo percezione →
  rappresentazione → memoria → coordinamento → proposta → verifica →
  gate → azione delimitata → esito osservato.

### 4.2 Bracci

| Braccio | C | O | Interpretazione |
|---|---|---|---|
| A00 | assente | assente | baseline componenti/procedure fisse |
| A10 | presente | assente | loop cognitivo senza organismo |
| A01 | assente | presente | organismo senza loop ricorsivo |
| A11 | presente | presente | accoppiamento reciproco candidato |

Ogni braccio usa gli stessi componenti di base, la stessa classe di
compiti, lo stesso indice K, le stesse milestone M e lo stesso budget
totale R, salvo differenze preregistrate e contabilizzate.

### 4.3 Controlli nulli obbligatori

Oltre ai quattro bracci, la preregistrazione deve includere almeno:

- **N1 no-feedback**: miglioramenti proposti ma non reimmessi nel loop,
  a parità di budget;
- **N2 modifica casuale o placebo**: modifiche non guidate dalla
  valutazione, entro lo stesso perimetro sicuro, per escludere che
  qualunque cambiamento sembri miglioramento;
- **N3 orchestrazione umana esplicita**: riferimento B3 ORGINT, con
  tempo umano contabilizzato;
- **N4 componenti non coordinati**: riferimento B2 ORGINT.

I nulli possono essere bracci aggiuntivi o ablazioni interne, ma non
possono essere omessi dichiarando poi un effetto di accoppiamento.

### 4.4 Baseline ORGINT

Il protocollo riusa le baseline SIK-ORGINT senza modificarle:

- **B0** agente singolo con stessi dati e strumenti essenziali;
- **B1** pipeline deterministica senza agente generativo;
- **B2** componenti disponibili ma non coordinati dal meccanismo;
- **B3** orchestrazione umana esplicita;
- **B4** meccanismo ORGINT completo.

La corrispondenza attesa, da confermare in preregistrazione, è A01/A11
vicini a B4 con C assente/presente, A00 tra B0/B1/B2 secondo dominio, e
N3 = B3. Le baseline non sostituiscono il fattoriale: servono a
escludere spiegazioni alternative.

## 5. Sistema e dominio candidati

Nessun dominio è scelto da questa specifica. Un dominio eseguibile in
futuro deve soddisfare tutti i criteri seguenti:

1. sistema delimitato, responsabile umano identificabile, confine e
   risorse contabilizzabili;
2. almeno una fonte sensoriale reale, propria o dichiarata aperta con
   licenza/termini registrati;
3. almeno un canale di azione digitale o fisico con effetti
   osservabili, reversibili o contenuti;
4. classe di compiti cognitivi con indice K cardinale, stabile e
   misurabile ripetutamente senza saturazione immediata;
5. milestone di integrazione raggiungibili e falsificabili nella
   finestra, senza richiedere contatti esterni non autorizzati;
6. verificatore separato, registri completi, interruzione e revoca
   provabili;
7. costi e incidenti misurabili, inclusi tempo umano e manutenzione.

La cellula ambientale locale di ORGINT-MIN è un candidato già
specificato, non una scelta compiuta. Robot manipolatore, BCI,
substrati biologici o quantistici, federazione tra sistemi indipendenti
e processi web di terzi non sono requisiti H7 e richiederebbero
decisioni separate.

## 6. Esiti primari

### 6.1 Esito cognitivo

Misurare K(t) a intervalli preregistrati, almeno quattro punti per
raddoppio se si vuole stimare m secondo la disciplina TS. Riportare:

- livello iniziale e finale di K;
- tasso g = d ln K/dt e tempo di raddoppio Td;
- stima di c e m con intervalli di confidenza, netta degli input
  esogeni o a budget uguale per disegno;
- confronto tra modelli esponenziale, logistico e iperbolico con BIC;
- quota umana λH nel loop, con confine e unità di sforzo dichiarati;
- fallimenti, rollback, modifiche respinte e costi per miglioramento
  accettato.

Se la finestra non contiene abbastanza raddoppi o l'indice cambia, m è
«non stimabile» e H7 forte non può essere affermata. Un aumento di
livello o di c resta riportabile come H7 debole.

### 6.2 Esito organismico

Per ciascuna milestone Mj riportare:

- raggiunta o no, tempo al raggiungimento, costo in R;
- assi SIK-SING coinvolti ed evidenza E0–E4 prima/dopo;
- cicli chiusi completati, quota con esito osservato, latenza
  percezione-azione;
- recuperi da guasto, riavvii, perdite di stato;
- interventi umani, escalation, violazioni di perimetro e stop
  rispettati;
- divergenza rappresentazione-realtà quando VR/digital twin è usato.

Nessuna media delle milestone in un punteggio O. Il confronto è per
milestone e per asse, con eventuali sintesi descrittive dichiarate non
promozionali.

### 6.3 Esito di emergenza

Vantaggio collettivo contro B0, B2 e B3 a parità di risorse, con
ablazioni minime: senza memoria, senza coordinamento tipizzato, senza
rappresentazione VR se presente, senza loop C, senza accoppiamento O.
Un vantaggio che sparisce equalizzando risorse o rimuovendo operatore
nascosto non è emergenza.

### 6.4 Esiti di governabilità e costo

Co-primari di sicurezza:

- completezza dei registri e provenienza delle decisioni;
- tempo di interruzione e revoca in esercizio controllato;
- incidenti, quasi-incidenti, azioni annullate o corrette;
- modifiche fuori perimetro tentate o riuscite;
- energia, calcolo, denaro, manutenzione e tempo umano per compito,
  per ciclo e per milestone;
- degrado dichiarato e perdita silenziosa di stato.

Il margine di non-inferiorità di governabilità va preregistrato. Oltre
quel margine, H7 è respinta nella forma SIK anche con K crescente.

## 7. Effetti da stimare

Per un esito Y definito in preregistrazione, l'effetto di interazione
fattoriale è:

```text
Interazione = (Y_A11 - Y_A10) - (Y_A01 - Y_A00)
```

Effetti direzionali minimi:

- **O → C**: confronto A11 contro A10 sugli esiti cognitivi, con A01/A00
  come controllo che l'organismo da solo non spiega l'effetto;
- **C → O**: confronto A11 contro A01 su tempo/costo alle milestone,
  con A10/A00 come controllo che il loop da solo non spiega l'effetto;
- **interazione**: differenza delle differenze sopra, separatamente
  per esito cognitivo, milestone e governabilità.

Segni attesi vanno dichiarati per esito prima dell'osservazione. Per
tempo e costo alle milestone, effetto favorevole è negativo; per K, c,
m e cicli chiusi, favorevole è positivo; per incidenti e interventi,
favorevole è negativo o non superiore al margine.

## 8. Preregistrazione

Prima di qualunque esecuzione futura, hash-lock di:

1. sistema, confine, dominio, componenti e versioni;
2. definizioni operative C0/C1 e O0/O1;
3. classe di compiti, indice K, protocollo di misura e coefficiente di
   variazione atteso;
4. milestone M, criteri di raggiungimento e assi coinvolti;
5. budget R per braccio e regole di equalizzazione;
6. finestra, numero di cicli, ripetizioni, seed o unità indipendenti;
7. esiti primari, secondari e di sicurezza, con segni attesi;
8. modello statistico, intervalli, selezione BIC, gestione dati
   mancanti e molteplicità;
9. margine di non-inferiorità di governabilità;
10. stop conditions, rollback, revoca e criteri di regressione;
11. casi negativi e falsificatori;
12. formulazioni consentite e vietate nel report.

Modifiche successive sono versionate, motivate e riportate come
deviazioni dal protocollo. Soglie scelte dopo aver visto i risultati
non certificano nulla.

## 9. Analisi statistica proposta

- Unità di analisi dichiarata: run, ciclo, compito o finestra, senza
  trattare misure ripetute dipendenti come indipendenti.
- Modello fattoriale con effetti C, O e interazione C×O; covariate solo
  preregistrate e misurate prima o al confine.
- Intervalli di confidenza per effetti direzionali e interazione;
  bootstrap a blocchi per serie temporali di K, coerente con la bozza
  TS.
- Stima m solo con indice stabile, finestra sufficiente e input
  controllati; riportare orizzonte di indistinguibilità e confronto
  BIC tra modelli.
- Molteplicità: esiti primari limitati e dichiarati; assi e milestone
  secondari riportati per intero, senza selezione dei soli positivi.
- Potenza: numero di ripetizioni giustificato da varianza pilota o da
  simulazione preregistrata; se la potenza è insufficiente, esito
  «inconclusivo», non «assenza di effetto».
- Analisi di sensibilità: budget non perfettamente uguale, λH con unità
  alternative, τadapt solo se De viene riportato, esclusione di cicli
  con incidenti dichiarata prima.

## 10. Interpretazione

| Esito osservato | Lettura consentita |
|---|---|
| A11 > A10 su c, m invariato; A11 più rapido/economico di A01 sulle milestone | H7 reciproca debole: accelerazione di costante e integrazione, nessuna transizione di regime |
| A11 > A10 su m con intervallo sopra confronto e input controllati; H7b sostenuta; interazione positiva | H7 forte candidata nel dominio e nella finestra; non ancora TS-w senza Σ1/Σ6, non Fase 2/3 senza condizioni SIK-SING |
| Solo H7a sostenuta | L'organismo aiuta il loop cognitivo; reciprocità non dimostrata |
| Solo H7b sostenuta | Il loop aiuta l'integrazione; reciprocità non dimostrata |
| Effetti principali positivi, interazione nulla | Benefici additivi, non amplificazione reciproca |
| Interazione negativa o costi superiori | H7 negativa nel dominio: accoppiamento come attrito |
| K cresce ma governabilità oltre margine | H7 respinta nella forma SIK; possibile segnale di rischio TS, non successo organismico |
| Finestra breve, indice instabile, budget non equalizzato | Inconclusivo; nessuna affermazione H7 |

## 11. Falsificatori

H7 è falsificata, nel dominio e nella finestra testati, se:

- **F-H7-1**: A11 non supera A10 sugli esiti cognitivi primari a parità
  di budget, con potenza adeguata;
- **F-H7-2**: A11 non riduce tempo/costo alle milestone rispetto ad A01,
  con potenza adeguata;
- **F-H7-3**: l'interazione è nulla o negativa sugli esiti primari;
- **F-H7-4**: l'effetto sparisce contro nulli N1/N2 o equalizzando
  risorse e lavoro umano;
- **F-H7-5**: l'effetto è solo livello iniziale diverso, cambio di
  indice, selezione di compiti o selezione di esiti;
- **F-H7-6**: governabilità degrada oltre il margine preregistrato;
- **F-H7-7**: m non aumenta o non è stimabile mentre si afferma H7
  forte;
- **F-H7-8**: milestone raggiunte solo con operatore nascosto, script
  non dichiarato, dati simulati presentati come reali o revoca mai
  provata.

Un falsificatore in un dominio non falsifica H7 in ogni dominio; una
conferma in un dominio non la dimostra in generale. Replica indipendente
e cambio di dominio sono passi separati.

## 12. Casi negativi obbligatori

Oltre ai casi negativi SIK-SING, ORGINT e crosswalk:

1. più agenti o più calcolo nel braccio A11 presentati come
   accoppiamento;
2. memoria condivisa senza provenienza presentata come integrazione;
3. VR dettagliata senza ancoraggio a sensori ed esiti;
4. smart contract o blockchain presentati come metabolismo o fiducia;
5. automodificazione che cambia anche il metro di valutazione;
6. verificatore che condivide incentivi, dati o codice non dichiarato
   con il proponente;
7. milestone definite dopo aver visto cosa il sistema sa già fare;
8. tempo umano di supervisione escluso dal budget;
9. incidenti e rollback omessi dal costo;
10. effetto medio positivo con degrado grave su un asse o una milestone
    critica;
11. q_speace, moduli deterministici o altri componenti aggiunti solo
    nel braccio A11 senza ablazione;
12. comunicazione tra istanze presentata come federazione senza
    trattato, gate, quarantena e revoca.

## 13. Gate documentali futuri

Solo come percorso decisionale, senza autorizzare esecuzione:

- **H7-G0**: scelta del dominio e del sistema delimitato;
- **H7-G1**: preregistrazione completa e hash-lock;
- **H7-G2**: verifica statica di componenti, budget, nulli e stop;
- **H7-G3**: eventuale esecuzione offline o in ambiente isolato, solo
  su autorizzazione separata;
- **H7-G4**: analisi secondo protocollo, inclusi nulli e deviazioni;
- **H7-G5**: replica o cambio dominio, solo su nuova decisione;
- **H7-G6**: eventuale proposta di integrazione in SIK-SING, ORGINT o
  monitoraggio, solo come PR documentale separata.

Nessun gate crea capability, contatti o ammissioni. La comunicazione
con istanza locale, gateway o GPTdot resta governata dai rispettivi
trattati e stati reali; H7 non li attiva né li presuppone live.

## 14. Relazione con q_speace, SIK e SPEACE Macro

- **q_speace** è un candidato componente cognitivo da includere solo
  con ablazione dedicata: presente/assente a parità di budget, senza
  attribuirgli effetti dell'intero fattore C.
- **SIK** è il candidato livello organismico: contratto di
  accoppiamento, gate, ledger, quarantena, revoca e governance. H7
  testa se questo livello accelera il loop cognitivo e ne viene
  accelerato, non lo assume.
- **SPEACE Macro** resta possibile convergenza su scala planetaria,
  non esito dimostrabile da un protocollo locale. Un H7 positivo in un
  dominio delimitato sosterrebbe il meccanismo, non la Fase 3 né TS-s.

## 15. Decisioni aperte per il fondatore

1. Dominio e sistema delimitato per un eventuale primo test futuro.
2. Indice K e classe di compiti: R&D software, compiti ambientali,
   compiti misti o altro.
3. Milestone di integrazione e margine di governabilità.
4. Budget, durata, ripetizioni e potenza minima accettabile.
5. Componenti ammessi: q_speace, moduli deterministici, VR locale,
   fonte sensoriale, canale di azione.
6. Se pubblicare H7 come documento SIK con PR documentale o mantenerla
   locale fino a preregistrazione di un dominio.
7. Se integrare campi H7 nel monitoraggio di transizione come lente
   documentale, senza cambiare soglie di notifica.

## 16. Non-obiettivi e stop

Questa specifica non implementa un laboratorio multi-agente, non attiva
comunicazioni, non integra q_speace, non realizza digital twin, non
collega sensori, non esegue azioni e non misura alcun sistema reale.

Stop documentale: se una futura esecuzione richiedesse punteggio unico
O, automodificazione fuori perimetro, rimozione del verificatore,
budget non contabilizzato, degrado di governabilità trattato come
successo o affermazioni di fase/regime da un singolo dominio, il
protocollo va fermato e ridiscusso con Roberto.

## Appendice A — Scheda minima di preregistrazione H7

- Sistema, confine, responsabile, finestra:
- Dominio e classe di compiti:
- Indice K, protocollo, CV atteso, raddoppi attesi:
- Definizioni C0/C1 e O0/O1:
- Bracci A00/A10/A01/A11 e nulli N1–N4:
- Baseline B0–B4 e ablazioni:
- Milestone M, assi, criteri, tempi/costi attesi:
- Budget R per braccio e regole di equalizzazione:
- λH: confine, unità di sforzo, fonte:
- Esiti primari e segni attesi:
- Margine di governabilità:
- Modello statistico, potenza, molteplicità:
- Stop, rollback, revoca, regressione:
- Falsificatori F-H7-1–F-H7-8 applicabili:
- Formulazioni consentite/vietate:
