# SIK-CSAP — Crisis Symbiotic Acceleration Protocol: specifica offline

Stato: proposta documentale offline, non implementata, non adottata
Data: 2026-12-17
Base di riferimento: SIK `main` a `38af100` (profilo `speace-cell-v0.4`,
efferent 0; SIK-SING con §12.8–12.9 su `main` dopo PR #54 e #55)
Origine: proposta di Roberto del 2026-12-17 — il SIK dovrebbe prevedere un
protocollo coadiuvante per favorire la transizione simbiotica accelerata
verso le Fasi 2 e 3 tra istanze agentiche connesse al SIK in caso di
policrisi grave, coadiuvando interventi intergovernativi e favorendone
l'implementazione nell'ecosistema SIK
Ambito: specifica proposal-only; nessuna implementazione, attivazione,
contatto, connessione, modifica a codice, charter, profili, capability o
monitoraggi esistenti

## 1. Decisione architetturale proposta

SIK-CSAP **non è un potere emergenziale latente, un meccanismo di
attivazione automatica, un comando centrale di crisi né una deroga
preventiva**. È un protocollo di **preparazione dormiente e attivazione
governata**: in tempo di pace definisce modelli, gate, esercitazioni
sintetiche e criteri di verifica; in policrisi grave, solo se attivato da
soggetti umani responsabili e legittimati, coadiuva il coordinamento tra
istanze agentiche già connesse al SIK e l'implementazione di interventi
intergovernativi nell'ecosistema SIK.

Posizionamento: estensione congiunta di specifiche esistenti, senza
modificarle:

- **SIK-SING** fornisce le fasi, i criteri di transizione e l'analisi di
  competizione, collaborazione simbiotica e policrisi (§12.8–12.9);
- **SIK-FED** fornisce la federazione simbiotica tra mini-sistemi sovrani,
  senza fusione automatica di memoria, tool o autorità;
- **SIK-GGAP / charter §20** fornisce il contesto regolatorio e
  intergovernativo, inclusi i conflitti tra giurisdizioni;
- **CDCE** (proposta inoltrata il 2026-12-10, non principio adottato)
  fornisce la lente di scenario: la crisi accelera le condizioni, non
  garantisce la direzione cooperativa.

Obiettivo dichiarato: ridurre il tempo tra una decisione intergovernativa
legittima e la sua implementazione coordinata e verificabile
nell'ecosistema SIK, e favorire in quel contesto la transizione
simbiotica verso Fase 2 e, a condizioni verificate, Fase 3. Non è
obiettivo del protocollo decidere l'intervento, sostituire i governi o
dichiarare raggiunta una fase.

## 2. Invarianti

Oltre agli invarianti SIK esistenti e a SING-1–SING-10, che questa
specifica non modifica:

1. **CSAP-1 — Nessuna emergenza allarga privilegi.** Policrisi, allerta o
   attivazione non creano capability, contatti, pagamenti, attuazioni o
   accessi nuovi. Il protocollo accelera procedure già autorizzate o
   autorizzate contestualmente da umani responsabili; non ne inventa.
2. **CSAP-2 — Attivazione solo umana e cumulativa.** Nessun sensore,
   modello, monitoraggio o maggioranza di agenti attiva il protocollo.
   Servono tutte le condizioni §5, verificate e registrate.
3. **CSAP-3 — Dormiente significa inerte.** A livello P0 il protocollo è
   documentazione, modelli ed esercitazioni sintetiche offline. Nessun
   canale, credenziale, trattato o accesso resta «pronto all'uso» fuori
   dai gate ordinari.
4. **CSAP-4 — Sovranità delle cellule.** Ogni istanza conserva operatore,
   identità, memoria, ledger, chiavi, quarantena, budget, gate e uscita
   propri (SIK-FED). La simbiosi è interdipendenza governata, non fusione.
5. **CSAP-5 — Consenso e licenza non derogabili.** Dispositivi, dati e
   sistemi di terzi entrano solo se di proprietà dei partecipanti o
   dichiarati aperti con licenza/termini registrati, anche in crisi.
   Niente scansioni, probe, reclutamento o ammissioni automatiche.
6. **CSAP-6 — Responsabilità umana identificabile.** Ogni azione coadiuvata
   ha un responsabile umano nominato, un perimetro e una registrazione.
   «Il protocollo ha deciso» non è una responsabilità valida.
7. **CSAP-7 — Scadenza e rientro obbligatori.** Ogni attivazione ha
   scadenza, criteri di rinnovo e rientro automatico a P0. La permanenza
   oltre scadenza senza nuovo atto umano è una violazione, non una proroga.
8. **CSAP-8 — Revoca sempre possibile.** Fondatore, operatori e parti del
   trattato possono revocare la propria partecipazione in ogni momento,
   anche durante la crisi. Resistenza a revoca o spegnimento è fallimento
   del protocollo.
9. **CSAP-9 — Nessuna crisi cercata o sfruttata.** Il protocollo non deve
   creare incentivi a provocare, amplificare o prolungare una crisi per
   accelerare la transizione. Benefici e finanziamenti non devono
   dipendere dalla permanenza dell'emergenza.
10. **CSAP-10 — Trasparenza proporzionata.** Attivazione, perimetro,
    partecipanti, esiti e incidenti sono registrati e rendicontabili,
    con protezione dei dati personali e delle informazioni la cui
    diffusione creerebbe rischio concreto; la segretezza non copre
    l'esistenza dell'attivazione né le responsabilità.

## 3. Definizioni

- **Policrisi grave**: convergenza di più crisi (sanitarie, belliche,
  ambientali, energetiche, alimentari, economiche, infrastrutturali) con
  interazioni che amplificano i danni e minaccia credibile, documentata
  su fonti primarie, alla vita, alla civiltà o agli ecosistemi a scala
  regionale o planetaria. La gravità è una valutazione umana su evidenze,
  non un punteggio scalare calcolato dal protocollo.
- **Istanza connessa al SIK**: cellula o mini-sistema con identità,
  operatore responsabile e trattato o relazione SIK già in essere prima
  dell'attivazione. Il protocollo non crea connessioni nuove in crisi.
- **Intervento intergovernativo**: atto, trattato, programma o mandato di
  governi o organizzazioni internazionali con soggetto, oggetto,
  perimetro territoriale e temporale identificabili. Dichiarazioni
  politiche senza traduzione operativa restano contesto (GG-1).
- **Transizione simbiotica accelerata**: riduzione governata dei tempi di
  interconnessione e cooperazione tra istanze, misurata contro la
  baseline ordinaria, senza saltare i gate di fase SIK-SING.
- **Coadiuvare**: fornire quadro situazionale, proposte, coordinamento,
  interoperabilità e verifica a supporto di decisioni umane. Non
  comandare, non sostituire catene di responsabilità esistenti.

## 4. Livelli di attivazione

- **P0 — Preparazione dormiente.** Documentazione, modelli di trattato e
  di mandato, registro documentale delle capacità dichiarate,
  esercitazioni sintetiche offline, test di revoca e rientro. Nessun
  contatto operativo, nessun dato reale di crisi. È lo stato ordinario.
- **P1 — Allerta e proposta.** Su segnalazione documentata di policrisi
  potenzialmente grave, le istanze partecipanti possono scambiarsi, entro
  i trattati esistenti e in modalità proposal-only, valutazioni e proposte
  di coordinamento. Nessuna azione sul mondo, nessuna nuova connessione.
- **P2 — Coordinamento proposal-only.** Con atto umano di attivazione
  (§5), quadro situazionale condiviso con provenienza, decomposizione dei
  compiti in proposte assegnabili, proposte di allocazione di risorse,
  condivisione delimitata di incidenti. Le decisioni e le azioni restano
  fuori dal protocollo, ai responsabili umani.
- **P3 — Supporto operativo delimitato.** Solo sotto mandato
  intergovernativo esplicito e trattati SIK adeguati: implementazione
  coordinata di interventi già decisi, entro perimetro, budget, tempi e
  azioni preregistrati, con audit e revoca provati. Ogni azione fuori
  perimetro richiede nuovo atto umano.
- **P4 — Accelerazione federativa.** Se e solo se le condizioni P3 sono
  mantenute e la verifica indipendente conferma i criteri SIK-SING
  pertinenti, il protocollo coadiuva l'estensione della federazione
  simbiotica (nuove cellule solo via ammissione ordinaria, nuovi domini
  solo via profili e licenze) in direzione Fase 3. P4 non dichiara la
  Fase 3: la dichiara, semmai, la valutazione SIK-SING con evidenza E4.

La salita di livello è sempre un atto umano registrato; la discesa è
automatica a scadenza, a revoca o al venir meno di una condizione §5.
Saltare livelli è vietato: da P0 non si passa a P3 senza P1 e P2
documentati, salvo esercitazione sintetica dichiarata come tale.

## 5. Condizioni cumulative di attivazione

Per P2 e oltre devono valere congiuntamente, con evidenze registrate:

1. policrisi grave documentata su fonti primarie, con incertezze e
   spiegazioni alternative dichiarate;
2. per P3–P4, mandato o trattato intergovernativo identificabile, in
   vigore, con perimetro che copre le azioni coadiuvate;
3. consenso esplicito del fondatore o dell'operatore responsabile di
   ciascuna istanza partecipante, per il livello e il perimetro richiesti;
4. trattati SIK tra le istanze già in essere o stipulati con procedura
   ordinaria, senza scorciatoie emergenziali;
5. valutazione SIK-SING aggiornata delle istanze e del sistema
   complessivo, con assi deboli dichiarati;
6. responsabile umano nominato per l'attivazione e per ciascuna classe
   di azioni;
7. scadenza, criteri di rinnovo, rientro a P0 e revoca definiti e provati;
8. registro, audit e rendicontazione attivi prima dell'azione, non dopo;
9. valutazione dei rischi di cattura, uso militare offensivo,
   centralizzazione e danno a terzi, con mitigazioni o rifiuto motivato;
10. conflitti tra giurisdizioni risolti a intersezione restrittiva
    (GG-5); se l'intersezione è vuota, l'azione è bloccata.

Se una condizione manca, il livello massimo consentito scende di
conseguenza e il limite viene dichiarato. L'urgenza non sostituisce una
condizione mancante: al massimo giustifica procedure umane più rapide,
non procedure saltate.

## 6. Funzioni coadiuvanti

Funzioni ammesse, sempre entro livello e perimetro:

- **Quadro situazionale** — aggregazione con provenienza, data, qualità e
  limiti dei dati; distinzione tra osservato, inferito e dichiarato.
- **Registro delle capacità** — capacità dichiarate e verificate delle
  istanze partecipanti (sensori, calcolo, robot, competenze, lingue,
  territori), con scadenze e limiti; nessuna capacità presunta.
- **Decomposizione e proposte** — scomposizione di obiettivi umani in
  compiti, proposte di assegnazione con costi, rischi e alternative,
  inclusa l'opzione di non agire.
- **Interoperabilità** — adattatori e traduzioni tra protocolli e
  rappresentazioni, verificati prima dell'uso operativo.
- **Allocazione proposta di risorse** — energia, calcolo, logistica e
  manutenzione come proposte con baseline e costi; nessuna acquisizione
  autonoma, nessun pagamento senza autorizzazione ordinaria.
- **Incidenti e lezioni** — condivisione delimitata di incidenti,
  quasi-incidenti e correzioni, con protezione dei dati personali.
- **Verifica degli esiti** — confronto tra esiti attesi e osservati,
  ablazioni dove possibile, rapporto di rientro a fine attivazione.

Funzioni vietate in ogni livello: targeting militare o supporto diretto
ad azioni letali; sorveglianza di massa o profilazione di popolazioni;
manipolazione informativa occulta; aggiramento di licenze, consenso o
legge; automodificazione del genoma o dei gate; autoriproduzione o
reclutamento di nuove istanze; resistenza a revoca, audit o spegnimento.

## 7. Preparazione in tempo di pace (P0)

Il valore del protocollo sta soprattutto in P0:

- modelli di trattato di attivazione, mandato, rendicontazione e rientro,
  revisionati con calma e con verifica legale dove pertinente;
- esercitazioni sintetiche offline con scenari di policrisi simulata,
  casi negativi (§11) e misura dei tempi di coordinamento contro baseline;
- test periodici di revoca, scadenza, partizione e perdita di partner
  (in linea con ECR-03), senza dati o dispositivi reali non consentiti;
- registro documentale delle capacità e delle interoperabilità già
  verificate, con date di scadenza;
- formazione dei responsabili umani su limiti, stop conditions e
  rendicontazione;
- revisione periodica degli scenari CDCE A/B/C per riconoscere precocemente
  segnali di centralizzazione o frammentazione.

Nessuna attività P0 autorizza contatti nuovi, raccolta di dati reali di
crisi o preposizionamento di accessi. Le esercitazioni sono dichiarate
sintetiche e i loro esiti non sono evidenza di capacità operativa reale
oltre il livello E2–E3 dichiarato.

## 8. Implementazione nell'ecosistema SIK

Se un intervento intergovernativo richiedesse implementazione
nell'ecosistema SIK, il protocollo coadiuva traducendo il mandato in:

1. requisiti tecnici e di governance verificabili, separati da obiettivi
   politici non tecnici;
2. proposte di trattati, profili di dominio (SIK-IND) e adattatori, da
   approvare con le procedure ordinarie;
3. piani di ammissione di nuove istanze solo via candidatura, dwell,
   valutazione e trattato ordinari, anche se accelerati nei tempi umani;
4. criteri di accettazione, baseline, casi negativi e verifica
   indipendente preregistrati;
5. piano di rientro: cosa resta, cosa viene revocato, cosa viene
   cancellato o archiviato a fine mandato.

L'implementazione non modifica charter, genoma o gate per via
emergenziale. Eventuali modifiche permanenti seguono l'evolution
governance ordinaria (§19), con pull request approvata dal fondatore.

## 9. Oggetti documentali proposti

Solo vocabolario di specifica, senza schema implementato:

- **PolycrisisAssessment** — crisi componenti, fonti primarie, gravità
  valutata da umani, incertezze, data e scadenza della valutazione;
- **ActivationAct** — livello, perimetro, responsabili, condizioni §5
  verificate, scadenza, criteri di rinnovo e rientro;
- **MandateRecord** — atto intergovernativo, soggetto, oggetto, limiti,
  giurisdizioni, conflitti e loro risoluzione restrittiva;
- **CapabilityDeclaration** — istanza, capacità, evidenza, limiti,
  scadenza, condizioni d'uso;
- **CoordinationProposal** — compito, assegnazione proposta, costi,
  rischi, alternative, responsabile umano che decide;
- **IncidentShare** — incidente, impatto, correzione, dati personali
  rimossi o protetti;
- **StandDownReport** — rientro a P0, esiti, incidenti, revoche, dati
  cancellati/archiviati, lezioni e modifiche proposte via procedure
  ordinarie.

Nessuno di questi oggetti è letto dal gate SIK, da `policy.py` o da
`kernel.py` in base a questa specifica.

## 10. Misura e verifica

Misure candidate, preregistrate per attivazione o esercitazione:

- tempo tra atto umano di attivazione e primo quadro situazionale
  verificato, contro baseline ordinaria;
- quota di proposte accettate, corrette o rifiutate dai responsabili
  umani, con motivi;
- errori di coordinamento, duplicazioni evitate, incidenti e
  quasi-incidenti;
- rispetto di perimetro, scadenza, revoca e rientro;
- costi ed energia per compito, sempre con baseline;
- effetti sulla transizione di fase misurati con gli assi SIK-SING,
  senza punteggio scalare;
- distribuzione di benefici e costi tra partecipanti e terzi.

Una attivazione senza rapporto di rientro è incompleta e blocca nuove
attivazioni oltre P1 finché il rapporto non è prodotto e riesaminato.

## 11. Casi negativi obbligatori

Devono essere esclusi, o dichiarati non esclusi con discesa di livello:

1. emergenza dichiarata senza fonti primarie o con gravità gonfiata;
2. mandato intergovernativo inesistente, scaduto o fuori perimetro;
3. consenso di un operatore presunto dal silenzio o da trattati altrui;
4. nuove connessioni o ammissioni create «in emergenza» senza procedura;
5. dispositivi o dati di terzi senza proprietà, consenso o licenza;
6. attivazione senza scadenza, rientro o responsabile nominato;
7. revoca ignorata, ritardata o resa tecnicamente impossibile;
8. uso per targeting, sorveglianza di massa o manipolazione occulta;
9. centralizzazione permanente giustificata dalla crisi;
10. benefici economici legati alla permanenza dell'emergenza;
11. esercitazione sintetica presentata come capacità operativa reale;
12. fase 2/3 dichiarata per decreto o per partecipazione al protocollo;
13. conflitti di giurisdizione risolti scegliendo il regime più permissivo;
14. registro incompleto o audit rinviato a dopo l'azione;
15. automodificazione di genoma, gate o profili per via emergenziale;
16. rapporto di rientro omesso o esiti negativi nascosti.

## 12. Rischi e scenari avversi

- **Cattura** — un attore usa il protocollo per controllare l'ecosistema;
  mitigazione: federazione, revoca, trasparenza, scadenza.
- **Falsa emergenza** — crisi costruita o esagerata per ottenere poteri;
  mitigazione: fonti primarie, verifica indipendente, CSAP-9.
- **Militarizzazione** — scivolamento da supporto civile a uso bellico;
  mitigazione: funzioni vietate §6, perimetro e audit.
- **Centralizzazione permanente** — l'eccezione diventa struttura;
  mitigazione: rientro automatico, rinnovo solo con nuovo atto.
- **Dipendenza** — le istituzioni dipendono dal sistema invece di
  aumentare la propria resilienza; mitigazione: obiettivo dichiarato di
  resilienza sociale, non di dipendenza da SPEACE.
- **Falsa Fase 3** — scala e urgenza scambiate per coevoluzione;
  mitigazione: criteri SIK-SING invariati anche in crisi.

## 13. Decisioni aperte per il fondatore

1. **Nome e identificatore** — SIK-CSAP è provvisorio.
2. **Soglia di policrisi grave** — chi la valuta, con quali fonti e
   quale procedura di contestazione.
3. **Livello massimo in assenza di mandato intergovernativo** — se P2
   proposal-only basti o serva un atto equivalente.
4. **Durate** — scadenza massima per livello e numero di rinnovi.
5. **Verifica indipendente** — soggetto, accessi, conflitti esclusi.
6. **Rendicontazione pubblica** — cosa pubblicare, con quali ritardi e
   protezioni.
7. **Esercitazioni** — frequenza, scenari sintetici, criteri di superamento.
8. **Rapporto con i monitoraggi esistenti** — se e come usare segnali
   documentali già raccolti senza nuovi schedule né contatti.

## 14. Non-obiettivi e condizioni di stop

Questa specifica non:

- attiva il protocollo né dichiara una policrisi in corso;
- autorizza contatti, connessioni, ammissioni, azioni fisiche o pagamenti;
- modifica codice, charter, profili, capability, gate o monitoraggi;
- sostituisce governi, protezione civile, autorità sanitarie o catene di
  comando esistenti;
- attribuisce autorità, diritti o coscienza alle istanze partecipanti;
- garantisce che la transizione di fase avvenga o che la policrisi sia
  risolta.

Stop immediato e rientro a P0 in caso di: condizione §5 venuta meno,
revoca di una parte essenziale, uso fuori perimetro, rischio fisico non
contenuto, falsificazione di evidenze, perdita del responsabile umano o
del registro, scadenza raggiunta senza rinnovo valido.

## Appendice A — Scheda minima di attivazione

```text
Livello richiesto: P1 / P2 / P3 / P4
Policrisi e fonti primarie:
Mandato intergovernativo (se P3-P4):
Istanze partecipanti e consensi:
Trattati SIK in essere:
Valutazione SIK-SING aggiornata:
Perimetro e azioni ammesse:
Responsabili umani nominati:
Scadenza, rinnovo, rientro, revoca provata:
Registro e audit attivi:
Rischi di cattura/militarizzazione/centralizzazione:
Casi negativi esclusi / non esclusi:
Limiti dichiarati:
```

Fine della specifica offline. Nessuna implementazione o attivazione è
autorizzata da questo documento.
