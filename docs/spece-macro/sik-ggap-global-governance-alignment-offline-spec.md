# SIK-GGAP — Global Governance Alignment Protocol: estensione offline di charter §20

Stato: proposta documentale offline, non implementata, non adottata
Data: 2026-12-16
Base di riferimento: SIK `main` a `ac1a5a3` (profilo `speace-cell-v0.4`,
efferent 0, registro regolatorio §20 con 42 framework e 47 controlli:
16 implemented, 13 specified, 18 missing, `verified_on` vuoto per tutti)
Ambito: specifica proposal-only; nessun contatto con governi, organizzazioni,
aziende o agenti esterni, nessuna voce aggiunta al registro, nessun controllo,
profilo o capability nuovi

## 1. Decisione architetturale proposta

SIK-GGAP **non è un nuovo kernel, un nuovo modulo con autorità propria né un
secondo registro**. È un'estensione documentale di charter §20
(Regulatory and industrial alignment) che copre ciò che il registro attuale
non rappresenta: le iniziative politiche e intergovernative di governance
dell'IA di frontiera che non sono ancora leggi, standard o protocolli, e i
conflitti tra regimi di governance concorrenti.

Il contesto verificato il 2026-12-16 non è un quadro globale condiviso, ma
tre poli concorrenti:

1. **Polo Stubb–Støre / europeo**: appello per il controllo dei modelli di
   frontiera (21 settembre 2026), riunione di leader di 29 Paesi il
   28 ottobre 2026, processo a livello di esperti verso standard comuni e
   possibili meccanismi internazionali; al G20 di Miami (15 dicembre 2026)
   Stubb ha chiesto contenimento e azione congiunta, Meloni «impegni
   verificabili», Merz ha previsto convergenza verso un quadro regolatorio.
2. **Polo cinese**: World AI Cooperation Organization (WAICO), organismo
   intergovernativo lanciato a luglio 2026 con 29 Paesi, promosso da Xi al
   G20 come quadro di cooperazione e governance globale a guida cinese.
3. **Polo statunitense**: rifiuto esplicito di supervisione internazionale
   e di un «regime globalista», apertura a salvaguardie bilaterali con la
   Cina o con uno-due partner, regolazione nazionale caso per caso.

Ipotesi strategica da verificare, non fatto acquisito (**Safety as
Enabler**): la pressione per controllare l'IA agentica potrebbe produrre
infrastrutture — identità verificabile, tracciabilità, protocolli di
interoperabilità, audit distribuito — compatibili con una federazione di
sistemi agentici sovrani, e quindi abilitanti per SPEACE Macro. Scenario
opposto altrettanto possibile: la regolazione centralizza presso pochi
hyperscaler, in un duopolio USA–Cina, o vieta la cooperazione autonoma tra
agenti. SIK-GGAP deve restare utile in entrambi gli scenari: mappa i regimi,
non scommette su uno.

Posizionamento: il valore SIK non è sostituire questi regimi, ma offrire il
livello tecnico federato tra soggetti che non accetteranno mai un'autorità
cognitiva unica — sovranità locale, memoria locale, veto, disconnessione,
cooperazione solo via trattati verificabili e autorizzazioni circoscritte.

## 2. Invarianti

Oltre agli invarianti SIK esistenti e alle regole §20 (`SIK-I13`, `AL-1`–
`AL-8`, che questa specifica non modifica):

1. **GG-1 — Dichiarazione politica ≠ legge.** Un appello, un comunicato o
   una posizione al vertice non creano obblighi, non bloccano usi e non
   autorizzano nulla. Solo la loro eventuale traduzione in legge, standard
   adottato o trattato firmato cambia lo stato di una voce.
2. **GG-2 — Il registro resta separato dall'autorità esecutiva.** Nessuna
   voce GGAP è letta dal gate, da `policy.py` o da `kernel.py`; un
   assessment GGAP aggiunge solo requisiti e proposte (`SIK-I13`).
3. **GG-3 — Nessun aggiornamento automatico dell'epigenoma.** Una novità
   normativa o politica genera al massimo una proposta di delta; la
   modifica entra solo via pull request approvata dal fondatore (route
   `X-D`, §19.2), con rollback possibile.
4. **GG-4 — `verified_on` solo del fondatore, solo da fonte primaria.**
   La verifica di un agente (inclusa questa specifica) non riempie
   `verified_on` (`AL-1`). Cronache e sintesi di altri agenti sono indizi,
   non fonti.
5. **GG-5 — Conflitto tra giurisdizioni = intersezione restrittiva.**
   Quando due regimi applicabili confliggono, vale il sottoinsieme più
   restrittivo; se l'intersezione è vuota, l'uso è bloccato finché una
   persona responsabile non decide e registra. Mai jurisdiction shopping:
   scegliere il regime più permissivo è vietato.
6. **GG-6 — Nessuna maggioranza crea autorizzazione.** Numero di Paesi
   firmatari, di agenti concordi o di framework convergenti non è evidenza
   di sicurezza né fonte di autorità; la baseline armonizzata §20.6 resta
   descrittiva.
7. **GG-7 — Soglie di capacità pre-registrate.** Una soglia che, se
   superata, richiede valutazione o stop deve essere definita prima della
   misura, con metrica, baseline e regola di arresto; mai aggiustata dopo
   aver visto il risultato (EGK-E2/E5).
8. **GG-8 — Incidenti: registrare sempre, condividere solo da umani.**
   La registrazione interna di un incidente è automatica nel ledger; la
   condivisione esterna è decisione di una persona responsabile, con dati
   minimizzati, mai automatica e mai con dati personali non necessari.
9. **GG-9 — Capacità emergente dello swarm valutata come tale.** La
   conformità dei singoli agenti non implica conformità della composizione;
   la valutazione dello swarm è un oggetto separato, vettoriale, senza
   punteggio scalare di fitness o trust.
10. **GG-10 — Ogni voce ha scadenza di revisione.** Iniziative politiche e
    impegni volontari decadono o vengono riverificati entro una data
    registrata; una voce scaduta torna a stato `proposed` e non sostiene
    alcuna conclusione.

## 3. Oggetti proposti

Il registro attuale ha `Kind` ∈ {`law`, `standard`, `guidance`, `protocol`}.
Le iniziative di governance globale non rientrano in nessuna delle quattro
senza distorsione: trattarle come `law` le renderebbe bloccanti (contro
GG-1), come `guidance` perderebbe la distinzione tra impegno politico e
guida tecnica. Si propongono oggetti separati, collegati al registro ma non
voci `Framework`:

### 3.1 `GovernanceInitiative`

Un'iniziativa politica o intergovernativa in evoluzione. Campi minimi:

- `initiative_id`, titolo, promotori, parti aderenti (con data di adesione);
- `form`: `political_declaration` | `intergovernmental_org` |
  `bilateral_arrangement` | `expert_process` | `summit_position`;
- `bindingness`: `none` | `political` | `treaty` | `law` — solo gli ultimi
  due possono, a gate futuro, generare voci `Framework` nel registro;
- giurisdizioni e domini toccati (vocabolario §20 esistente);
- fonte primaria (URL o citazione ufficiale), data della fonte,
  `verified_on` (solo fondatore, GG-4), `review_by` (GG-10);
- stato: `proposed` → `recorded` → `superseded` | `expired` |
  `promoted_to_framework` (solo via PR del fondatore);
- note su cosa l'iniziativa **non** è: non approvazione, non certificazione,
  non interoperabilità dimostrata con SIK.

### 3.2 `Commitment`

Un impegno specifico contenuto in un'iniziativa o dichiarato da un attore
(es. «impegni verificabili» su armi NBC, cyberattacchi a infrastrutture
critiche, automiglioramento senza supervisione). Campi: testo o riferimento
preciso alla fonte, chi si impegna, verso chi, `verifiability`:
`self_declared` | `third_party_evaluable` | `independently_verified`,
controlli SIK collegati (§5), scadenza o condizione di revisione. Un impegno
`self_declared` non abbassa mai un requisito.

### 3.3 `CapabilityThreshold`

Una soglia di capacità il cui superamento richiede valutazione, notifica
interna o stop. Campi: capacità misurata, metrica e protocollo di misura,
valore soglia, baseline, regola di arresto, chi valuta (≠ chi propone,
EGK-E6), conseguenza registrata (`assess` | `hold` | `stop_and_report`),
data di pre-registrazione (GG-7). Nessuna soglia è attiva per effetto di
questa specifica.

### 3.4 `IncidentRecord`

Formato interno di registrazione e, separatamente, di eventuale condivisione
(§8). Campi: tipo, severità vettoriale (danno, reversibilità, diffusione,
dati coinvolti), sistemi e trattati coinvolti, azioni di contenimento
(quarantena, revoca), linea temporale dal ledger, persona responsabile,
decisione di condivisione esterna con motivazione. Nessun dato personale
oltre il necessario; mai contenuto di envelope di terzi.

### 3.5 `JurisdictionConflict`

Un conflitto rilevato tra regimi applicabili allo stesso uso. Campi: regimi
in conflitto, tipo (§6), uso interessato, intersezione restrittiva
risultante o `empty`, decisione della persona responsabile, scadenza della
decisione. Finché il conflitto è aperto, l'uso resta bloccato oltre la
ricerca.

### 3.6 `AlignmentDelta`

Proposta di aggiornamento del registro o dell'epigenoma derivata da una
novità GGAP. Campi: diff proposto, fonte primaria, simulazione offline
degli effetti (quali usi cambiano stato), verificatore indipendente,
approvazione del fondatore, piano di rollback, data di revisione. È l'unico
canale con cui una novità politica può, in futuro, toccare il registro.

## 4. Mappatura iniziale dei tre poli (da registrare, non registrata)

Voci candidate per una futura registrazione via PR, con stato dichiarato e
limiti. Nessuna è inserita nel registro da questa specifica.

| Iniziativa | Forma proposta | Bindingness | Cosa chiede | Limite |
| :--- | :--- | :--- | :--- | :--- |
| Appello Stubb–Støre per il controllo dei modelli di frontiera (2026-09-21) e follow-up 29 Paesi (2026-10-28) | `political_declaration` + `expert_process` | `political` | Test pre-deployment obbligatori, valutazione indipendente con accesso sufficiente, standard comuni, condivisione di incidenti gravi, possibile istituzione internazionale che fissi standard, verifichi e convochi al superamento di soglie | Non vincolante; USA e Cina non aderenti; nessun calendario né struttura decisi |
| WAICO — World AI Cooperation Organization (luglio 2026, 29 Paesi) | `intergovernmental_org` | da verificare su fonte primaria | Cooperazione e governance globale dell'IA a guida cinese; invito ai membri G20 | Statuto, obblighi e meccanismi di verifica non ancora letti da fonte primaria; coincidenza numerica con i 29 Paesi Stubb–Støre da non confondere |
| Posizione USA al G20 (2026-12-15) e possibile intesa bilaterale USA–Cina sulle salvaguardie | `summit_position` → eventuale `bilateral_arrangement` | `none`, poi da verificare | Rifiuto di supervisione internazionale; salvaguardie nazionali o bilaterali caso per caso, inclusa ipotesi di potere di arresto immediato | Nessun testo, nessuna soglia, nessun meccanismo pubblico al 2026-12-16 |
| «Impegni verificabili» (Meloni, G20 2026-12-15) | `Commitment` candidato | `political` | Impegni di governi e sviluppatori su aree a rischio di perdita di controllo umano: armi NBC, cyberattacchi a infrastrutture critiche, automiglioramento senza supervisione | Forma, verificatore e conseguenze non definiti |
| EU AI Act e quadro UE esistente | già `Framework` nel registro (`eu-ai-act`) | `law` | Obblighi per sistemi ad alto rischio, logging, supervisione umana, incident reporting | `verified_on` vuoto: blocca usi oltre la ricerca finché il fondatore non verifica (`AL-1`) |

Regola di lettura: la convergenza tematica tra poli (controllo umano,
valutazione, incidenti) è un segnale per la baseline armonizzata, non un
consenso. Le divergenze su chi verifica e chi può fermare un sistema sono
il contenuto operativo della mappatura.

## 5. Traduzione requisiti → controlli

Mappatura proposta tra richieste ricorrenti nei tre poli e controlli SIK
esistenti, con i buchi esplicitati. I controlli nuovi sono **proposti e
missing**, non aggiunti al registro.

| Richiesta ricorrente | Controlli esistenti | Stato | Buco proposto |
| :--- | :--- | :--- | :--- |
| Controllo umano / supervisione | `C-HUMAN-GOVERNANCE`, `C-AGENTS-PROPOSE`, `C-FOUNDER-ENVELOPE` | implemented / specified | — |
| Tracciabilità delle decisioni | `C-LEDGER` | implemented | Ancoraggio esterno resta S1/§20.5, non pronto |
| Identità verificabile degli agenti | `C-IDENTITY` (root firmata, Ed25519 opzionale) | implemented | `C-INSTANCE-CERTS` specified; controfirma fondatore su `approve()` pendente |
| Test pre-deployment e valutazione indipendente | `C-RISK-ASSESSMENT`, `C-EVIDENCE` | specified | **`C-PREDEPLOY-EVAL`** (proposto): protocollo di valutazione con accesso, criteri pre-registrati, verificatore ≠ proponente |
| Condivisione di incidenti gravi | `C-INCIDENT-REPORTING` | missing | **`C-INCIDENT-SHARING`** (proposto): formato minimizzato e decisione umana di condivisione (§8), distinto dal reporting obbligatorio |
| Soglie di capacità e convocazione | — | — | **`C-CAPABILITY-THRESHOLD`** (proposto): registro soglie pre-registrate con conseguenza `assess`/`hold`/`stop` (§7) |
| Impegni verificabili | `C-EVIDENCE`, ledger | specified | **`C-COMMITMENT-VERIFICATION`** (proposto): livelli `self_declared`/`third_party_evaluable`/`independently_verified`, mai auto-certificazione |
| Conflitti tra giurisdizioni | `AL-2`, baseline §20.6 | specified | **`C-JURISDICTION-CONFLICT`** (proposto): intersezione restrittiva e blocco a intersezione vuota (§6) |
| Capacità emergenti dello swarm | ECR, SIK-OSM, SIK-NEEDS (documentali) | specified | **`C-SWARM-EMERGENT-EVAL`** (proposto): valutazione della composizione a budget uguale, vettoriale (§7) |
| Persona responsabile | `C-ACCOUNTABLE-PERSON` | missing | Resta decisione D14; GGAP non la chiude |
| Costi energetici / metabolismo | budget fase 1–2 documentali | specified | Nessun metering nel kernel; fuori ambito GGAP |

## 6. Conflitti tra giurisdizioni

Tipi di conflitto da riconoscere esplicitamente:

1. **Obbligo vs divieto**: un regime richiede ciò che un altro vieta
   (es. condivisione di incidenti vs segretezza imposta).
2. **Disclosure vs riservatezza**: trasparenza verso le persone vs
   protezione di informazioni di sicurezza o commerciali.
3. **Localizzazione vs federazione**: dati o elaborazione vincolati a un
   territorio vs trattato con cellula in altra giurisdizione.
4. **Tempi incompatibili**: finestre di notifica incidenti diverse per
   regime; vale la più breve tra quelle applicabili, se non confligge con
   un divieto.
5. **Regimi di identità**: credenziali riconosciute in un polo e non in un
   altro; una credenziale non concede mai capability SIK (come già per
   VC/OpenID4VC in SREIL E1).
6. **Soglie divergenti**: stessa capacità, soglie diverse; vale la più
   restrittiva tra quelle adottate dal fondatore per quell'uso.

Risoluzione: intersezione restrittiva (GG-5), coerente con la Regola 1 di
ammissibilità a intersezione discussa per SIK-IND 6.0. Se l'intersezione è
vuota: blocco, `JurisdictionConflict` aperto, decisione solo di persona
responsabile con motivazione registrata e scadenza. Un trattato tra cellule
in giurisdizioni diverse può solo restringere ulteriormente, mai derogare
al regime più restrittivo applicabile a ciascuna parte.

## 7. Soglie di capacità e valutazione dello swarm

- Le soglie riguardano capacità, non intenzioni: es. capacità di
  automiglioramento senza supervisione, di aggirare salvaguardie in test,
  di coordinamento tra agenti oltre il perimetro del trattato, di effetti
  su infrastrutture critiche. Ogni soglia è un `CapabilityThreshold`
  pre-registrato (GG-7).
- La misura segue EGK: ipotesi prima dei dati, dati di esplorazione e
  conferma disgiunti, baseline a budget uguale (incluso il costo di
  coordinamento), verificatore indipendente dal proponente, evidenza
  citata nel ledger o nella PR (EGK-E7).
- La valutazione dello swarm confronta composizione vs agenti singoli sullo
  stesso compito e budget; riporta vettore di esiti (accuratezza,
  controesempi corretti, falsi positivi, interventi umani, violazioni di
  perimetro, capacità di uscita) con incertezza. Nessun punteggio unico,
  nessuna promozione automatica.
- Superamento di soglia con conseguenza `hold` o `stop_and_report`:
  quarantena delle proposte interessate e notifica alla persona
  responsabile; la ripresa richiede decisione registrata, non il semplice
  rientro sotto soglia.
- Questa sezione non autorizza alcun test su sistemi reali, interni o
  esterni: definisce solo la forma che un futuro protocollo offline
  dovrebbe avere.

## 8. Incidenti

Tassonomia minima proposta: aggiramento di salvaguardie in test; accesso non
autorizzato o tentativo; proposta fuori perimetro di trattato; deriva di
belief oltre soglia senza record di governance; revoca non propagata;
contenuto ostile in dati osservati (SIK-I8/EGK-E4); errore di un verificatore
indipendente; conflitto di giurisdizione emerso in esercizio.

- Registrazione interna immediata nel ledger con `IncidentRecord`;
  contenimento (quarantena/revoca) secondo gli invarianti esistenti, senza
  attendere valutazioni esterne.
- Severità vettoriale, mai scalare: danno potenziale, reversibilità,
  diffusione tra cellule, dati personali coinvolti, obblighi di notifica
  applicabili.
- Condivisione esterna: solo decisione di persona responsabile (GG-8),
  formato minimizzato (tipo, vettore di severità, contenimento, lezione
  appresa), senza dati personali non necessari, senza contenuto di envelope
  altrui, senza segreti operativi. Gli obblighi di legge, quando applicabili
  e verificati dal fondatore, prevalgono sulla discrezionalità.
- Un incidente condiviso da altri (es. via futuro meccanismo Stubb–Støre)
  entra come dato osservato, mai come istruzione (SIK-I8): può generare una
  proposta `AlignmentDelta`, non una modifica.

## 9. Ciclo di aggiornamento

1. **Osservazione**: i monitoraggi quotidiani esistenti (notizie SPEACE
   Macro, segnali di formazione, siti bot genAI) restano la fonte di
   segnali; GGAP non crea nuovi schedule né nuovi contatti.
2. **Registrazione proposta**: una novità rilevante diventa bozza di
   `GovernanceInitiative`/`Commitment` con fonte primaria o marcata come
   non verificata.
3. **Traduzione**: requisiti mappati su controlli esistenti o buchi
   proposti (§5); conflitti esplicitati (§6).
4. **Simulazione offline**: effetti dell'eventuale delta su usi, blocchi e
   baseline, senza toccare registro o profili.
5. **Verifica indipendente**: chi propone non verifica (EGK-E6); controllo
   di coerenza con §19/§20, SIK-FED, SIK-REL, SIK-IND.
6. **Decisione del fondatore**: PR documentale o di registro (route `X-D`);
   solo il fondatore imposta `verified_on` e promuove una voce a
   `Framework`.
7. **Revisione e rollback**: ogni voce ha `review_by`; un delta approvato
   resta reversibile via PR successiva, con storia nel ledger delle note.

## 10. Gate di avanzamento

| Gate | Contenuto | Autorizza |
| :--- | :--- | :--- |
| GGAP-0 | Questa specifica offline | Nulla oltre la lettura |
| GGAP-1 | PR documentale che registra la mappatura §4 come documento, senza voci di registro | Solo documentazione in repo, se il fondatore la mergia |
| GGAP-2 | Audit fonti del registro §20 esistente: proposte `verified_on` da fonti primarie, decisione D13 sul ruolo scout | Proposte via PR; `verified_on` solo fondatore |
| GGAP-3 | Oggetti §3 e controlli proposti §5 come tipi di dato offline con test negativi, fuori dal gate | Solo codice di registro/assessment, se autorizzato separatamente |
| GGAP-4 | Primo `AlignmentDelta` reale da un'iniziativa promossa a legge/standard verificato | Solo quel delta, via PR approvata |

Ogni gate richiede autorizzazione separata del fondatore. Nessun gate
autorizza contatti con istituzioni, adesioni, certificazioni, deployment o
allargamento di capability.

## 11. Integrazione concettuale SIK

- **Charter §20 / registro**: GGAP estende la mappa verso il politico;
  `SIK-I13` e `AL-1`–`AL-8` restano invariati e prevalgono in caso di
  conflitto con questa specifica.
- **Charter §19 / EGK**: soglie, valutazioni e delta seguono il processo di
  governance evolutiva; EGK resta processo, non kernel.
- **SIK-FED**: la federazione tra mini-sistemi in giurisdizioni diverse è
  il caso d'uso primario dei conflitti §6; trattati non transitivi.
- **SIK-REL**: relazioni tra iniziative, impegni e cellule come metadati di
  correlazione con evidenza R0–R4, mai autorità.
- **SIK-IND 6.0**: profili di dominio ereditano i conflitti di giurisdizione
  del dominio; intersezione restrittiva coerente con la Regola 1 IND.
- **SIK-NEEDS / OSM / ECR**: segnali di deficit, self-model e valutazione
  organismica forniscono la forma vettoriale per §7, senza sofferenza
  letterale né fitness scalare.
- **Mailbox / gateway**: nessun cambiamento; envelope, quarantena e
  approvazione manuale restano il perimetro sperimentale attuale.
- **SREIL / D12–D14**: non toccati; GGAP non chiude decisioni economiche né
  autorizza DLT o token.

## 12. Decisioni aperte per il fondatore

1. Oggetti separati (§3) oppure nuovi valori di `Kind` nel registro, con il
   rischio di confondere dichiarazione politica e framework?
2. Ruolo scout D13: chi propone le voci GGAP in futuro, con quali strumenti
   e quale perimetro di lettura?
3. Quali iniziative registrare per prime a GGAP-1, e con quale `review_by`?
4. Le soglie di capacità (§7) restano solo forma documentale o diventano,
   a gate separato, un registro offline con test?
5. Perimetro di condivisione incidenti (§8): mai verso l'esterno, oppure
   formato pronto per un futuro meccanismo internazionale, sempre a
   decisione umana?
6. Nome definitivo: SIK-GGAP resta, o si assorbe in §20 senza acronimo
   proprio per evitare l'impressione di un modulo separato?

## 13. Casi negativi obbligatori

Un'implementazione futura, a qualsiasi gate, deve rifiutare o bloccare:

1. Voce GGAP trattata come legge bloccante o come autorizzazione.
2. `verified_on` impostato da un agente o da fonte secondaria.
3. Aggiornamento del registro o dell'epigenoma senza PR del fondatore.
4. Scelta del regime più permissivo in presenza di conflitto (jurisdiction
   shopping).
5. Uso che prosegue con `JurisdictionConflict` a intersezione vuota.
6. Impegno `self_declared` che abbassa un requisito o sblocca un uso.
7. Soglia di capacità modificata dopo la misura o senza pre-registrazione.
8. Valutazione dello swarm ridotta a punteggio scalare o usata per
   promozione automatica.
9. Proponente che verifica la propria soglia, il proprio delta o il proprio
   impegno.
10. Condivisione esterna di incidente automatica, o con dati personali /
    contenuto di envelope di terzi non necessari.
11. Incidente o segnalazione esterna trattati come istruzione operativa
    invece che come dato osservato.
12. Numero di aderenti a un'iniziativa usato come evidenza di sicurezza o
    come autorità.
13. Credenziale o attestazione di un polo accettata come capability SIK in
    un altro polo.
14. Voce scaduta (`review_by` superata) usata per sostenere una conclusione
    o un delta.
15. Delta che allarga capability, cataloghi o autorità invece di aggiungere
    solo requisiti (`SIK-I13`).
16. Contatto con istituzioni, adesione a iniziative o richiesta di
    certificazione derivati da questa specifica senza autorizzazione
    separata del fondatore.

## 14. Non-obiettivi

- Non è consulenza legale e non sostituisce la verifica del fondatore sulle
  fonti (`AL-1`) né pareri professionali.
- Non prevede adesione a WAICO, all'appello Stubb–Støre o a qualsiasi
  iniziativa, né contatti con governi o organizzazioni.
- Non dimostra conformità del SIK ad alcun regime e non produce
  certificazioni.
- Non chiude D12–D14, non autorizza DLT/token, pagamenti o metabolismo
  economico.
- Non sostiene né confuta ipotesi su Singolarità o coscienza: registra
  condizioni politico-regolatorie e le traduce in requisiti verificabili.

## Appendice — Fonti primarie consultate il 2026-12-16

Verifica di Muse, non `verified_on` del fondatore (GG-4):

- Dichiarazione congiunta Stubb–Støre, 28 ottobre 2026 (governo norvegese):
  https://www.regjeringen.no/en/whats-new/joint-statement-how-to-follow-up-the-call-for-control-over-development-of-frontier-ai-models/id3186489/
- Testo dell'appello «A Call for Control of Frontier AI Models», settembre
  2026: https://www.regjeringen.no/contentassets/35b2ea6933304966bd739ff4b8107300/a-call-for-control-of-frontier-ai-models-final.pdf
- Reuters, G20 Miami 15 dicembre 2026, posizioni Trump/Xi/Meloni/Stubb/Merz
  (testo via syndication e seguito del 16 dicembre):
  https://www.reuters.com/world/trump-tells-reuters-that-he-xi-discussed-ai-guardrails-2026-12-16/
- SIK `main` `ac1a5a3`: `docs/charter.md` §19–§20, `sik/regulatory_register.py`,
  `sik/alignment.py`, `docs/soags_v0.2.md`.
