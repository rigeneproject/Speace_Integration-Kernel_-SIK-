> Archivio report programmati SIK — seed 2026-12-18. Attività sorgente: Ricerca giornaliera conseguenze G20 per SIK-GGAP. Ricerca documentale proposal-only: la citazione di un soggetto non implica contatto, ammissione, adozione o autorità SIK.

# SIK-GGAP — Conseguenze del G20 di Miami: ricerca giornaliera

Documento del monitoraggio programmato `sik-ggap-g20-consequences-daily`
(attivato da Roberto il 2026-12-16). Ricerca solo documentale su fonti
pubbliche: fenomeni politici ed economici conseguenti al G20 di Miami
(14–15 dicembre 2026) in relazione a SIK-GGAP, per proporre adattamenti del
SIK. Nessun contatto, adesione, implementazione o modifica del registro
discende da questo documento; ogni adattamento resta proposta per Roberto.

## Baseline 2026-12-16

Stato di partenza, verificato su Reuters e fonte ufficiale norvegese;
dettaglio e limiti nella specifica SIK-GGAP (PR documentale #53, mergiata
da Roberto il 2026-12-16 23:43 CET, verificato su GitHub in questo run;
specifica su `main` in `docs/spece-macro/`, non adottata come autorità né
implementata):

- **Polo Stubb–Støre / europeo**: appello per il controllo dei modelli di
  frontiera (2026-09-21), follow-up con leader di 29 Paesi (2026-10-28),
  processo a livello di esperti verso standard comuni e possibili
  meccanismi internazionali; al G20 Stubb ha chiesto contenimento e azione
  congiunta, Meloni «impegni verificabili», Merz ha previsto convergenza
  regolatoria. Dichiarazione politica, non vincolante; USA e Cina non
  aderenti.
- **Polo cinese**: WAICO (World AI Cooperation Organization), lanciata a
  luglio 2026 con 29 Paesi, promossa da Xi al G20; statuto e obblighi da
  verificare su fonte primaria.
- **Polo statunitense**: rifiuto di supervisione internazionale, apertura a
  salvaguardie bilaterali con la Cina; nessun testo pubblico al 2026-12-16.
- **SIK**: registro §20 con 42 framework e 47 controlli (16 implemented,
  13 specified, 18 missing), `verified_on` vuoti; SIK-GGAP proposto, non
  adottato né implementato; gate GGAP-0–4, decisioni aperte in specifica §12.

## Registro degli sviluppi

Le voci nuove, solo se materiali e deduplicate rispetto a notizie SPEACE
Macro, segnali di formazione e siti bot genAI, vengono aggiunte qui sotto in
ordine cronologico inverso, con fonte, data, natura (dichiarazione, legge,
standard, fatto economico), implicazione GGAP e proposta di adattamento SIK
come scelta per Roberto.

### 2026-12-17 — USA: Lutnick annuncia regola tracker/spegnimento chip e limiti all'accesso remoto; enforcement come leva geopolitica

- Fonti: testimonianza del Segretario al Commercio Howard Lutnick alla Senate Banking Committee, 2026-12-17, riportata da USA Today (live), https://www.usatoday.com/story/news/politics/2026/12/17/howard-lutnick-senate-hearing-nvidia-china--live/93276161007/ , MarketWatch, https://www.marketwatch.com/story/lutnick-defends-his-handling-of-nvidias-advanced-chips-at-senate-hearing-touting-his-much-much-stronger-rules-dfeff4d5 , Barron's, https://www.barrons.com/articles/nvidia-stock-price-lutnick-hearing-64bcc9f1 e FinancialJuice 15:49 UTC, https://beta.financialjuice.com/news/2HR8tp/us-commerce-secretary-lutnick-working-on-rule-to-include-tracker-in-chip (tutte secondarie; testo della regola annunciata non pubblicato, trascrizione primaria non letta in questo run); contesto Reuters 2026-12-17 su rotte di accesso remoto/contrabbando, https://www.reuters.com/legal/litigation/chinese-companies-hunt-access-ai-chips-cat-and-mouse-game-with-us-2026-12-17/ (agenzia, secondaria, fonti anonime per le rotte).
- Fatto: Lutnick ha dichiarato che Commerce lavora a una regola, attesa il mese prossimo, che richiederebbe software/tracker nei chip in grado di spegnerli («brick») se arrivano in Cina, più una regola contro l'uso improprio dall'estero di data center statunitensi (accesso remoto cinese a compute USA, oggi ancora legale secondo Reuters, con lettera del rep. Moolenaar a Lutnick questa settimana per chiuderlo per legge). Ha ammesso che Megaspeed ha deviato chip verso la Cina («billions of dollars» contrabbandati secondo la sua stima, non verificata indipendentemente), che la «no-sale list» privata di Nvidia equivaleva a suo dire all'Entity List governativa (contestato dal presidente Scott: l'Entity List impone licenza a ogni esportatore con presunzione di diniego), che il rinvio di un anno (novembre 2025) del blacklisting automatico di affiliate è stata decisione del «trade team» (Bessent/Greer) nel quadro della tregua, e ha annunciato incriminazioni imminenti per Alice Huang e Kang Wei. Nvidia, secondo Barron's, manterrà la proprietà dei chip venduti a cloud provider regionali. Il dato 127.000 H200 sotto licenza era già dichiarato da Lutnick il 2026-12-09, non è nuovo.
- Natura: annuncio di regola futura + dichiarazioni in audizione + fatto economico riportato. Non è ancora standard né norma: nessun testo, soglia tecnica, meccanismo di verifica o data certa oltre «next month». La sospensione volontaria Nvidia delle spedizioni consentite (2026-12-15, voce precedente) resta senza spiegazione aziendale.
- Mappa GGAP: `CapabilityThreshold` si sposta dal modello al substrato (geolocalizzazione/spegnimento hardware, proprietà trattenuta dal vendor, KYC sul compute remoto): è il primo meccanismo concreto di «controllo» post-G20, ma unilaterale e giurisdizionale, non multilaterale. `JurisdictionConflict` potenziale tipo 2/5 se tracker/spegnimento USA e standard WAICO/UE su identità e disclosure divergeranno; nessun `Commitment`/`IncidentRecord` nuovo. Segnale scenario opposto (centralizzazione presso hyperscaler/vendor unico, compute come leva, costi di conformità per piccoli operatori cloud regionali) con elemento Safety as Enabler solo potenziale (tracciabilità tecnica) senza verifica indipendente né interoperabilità federata. Buchi §5 invariati; rilevante `C-CAPABILITY-THRESHOLD` e un possibile controllo proposto su dipendenza da kill-switch proprietari.
- Proposta per Roberto (choice, non azione): a GGAP-1 registrare candidata «export-control hardware geofencing USA» con stato `announced, no text`, `review_by` alla pubblicazione della regola (gennaio 2027 dichiarato) e nota su proprietà trattenuta/kill-switch come rischio di lock-in per cellule SIK su compute altrui; oppure attendere il testo in Federal Register prima di qualsiasi voce. Nessun `verified_on`.

### 2026-12-17 — USA–Cina: Pechino conferma lavoro per estendere la tregua; guardrail IA ancora senza testo

- Fonti: Reuters, 2026-12-17, https://www.reuters.com/world/china/china-us-will-work-extend-trade-truce-chinese-ministry-says-2026-12-17/ (agenzia, secondaria; riporta briefing del Ministero del Commercio cinese, portavoce Huang Ling); dichiarazione Trump a Reuters 2026-12-16 già registrata nella voce precedente.
- Fatto: il Ministero del Commercio cinese ha detto il 2026-12-17 che le squadre economiche USA–Cina «lavoreranno per estendere ulteriormente» gli arrangiamenti di Kuala Lumpur prima della scadenza 2027-01-10 (tetto tariffario 20%, waiver cinesi su minerali critici/terre rare); nessuna durata, termine o data di firma, nessun avviso USA corrispondente pubblicato, accordo di taglio tariffario su 30 miliardi USD per parte ancora non attuato. Sui guardrail IA nessun testo, canale o scadenza emersi dopo la cena del 2026-12-15: resta la dichiarazione unilaterale Trump e il silenzio del readout cinese su quel punto.
- Natura: dichiarazione ufficiale cinese di intenzione negoziale, non estensione firmata; conferma parziale (lato Pechino) di quanto Trump aveva detto il 2026-12-10 senza riscontro cinese. Riduce il rischio di cliff al 2027-01-10 senza eliminarlo.
- Mappa GGAP: `GovernanceInitiative` bilaterale resta `proposed`, `bindingness: none` per i guardrail; la tregua commerciale è `Commitment` economico separato con scadenza, da non confondere con impegno IA. `AlignmentDelta` nullo sui controlli SIK; la finestra negoziale fino al 2027-01-10 resta il `review_by` naturale già proposto.
- Proposta per Roberto (choice, non azione): mantenere la candidata bilaterale con `review_by` 2027-01-10 e annotare la conferma cinese del 2026-12-17 come riduzione dell'incertezza tariffaria, non come progresso sui guardrail; oppure nessuna registrazione finché non esiste testo congiunto su IA. Nessun `verified_on`.

### 2026-12-17 — WAICO: fast-track in Brasile e passaggio in Madagascar; depositi ancora non pubblici. Brasile accelera anche il Marco Legal da IA

- Fonti: tracker SouthwardTech aggiornato 2026-12-17, https://southwardtech.com/waico-entry-into-force-tracker/ (secondaria che dichiara di contare solo record ufficiali; link primari a camara.leg.br e assemblee-nationale.mg non letti direttamente in questo run); Marco Legal da IA: fonti secondarie concordanti sul voto di urgenza 2026-12-16 (298–154, PL 2338/2023), es. https://ceadigilaw.org/en/blog/brazil-chamber-deputies-fast-tracks-ai-bill/ (testo finale del relatore non pubblicato, dettagli sanzionatori discordanti tra fonti: tetto R$50 milioni vs 2% del fatturato globale).
- Fatto: la Camera brasiliana ha approvato il 2026-12-16 la richiesta di fast-track dell'accordo WAICO (non il voto sull'accordo); il parlamento del Madagascar risulta aver approvato il disegno (bill 044/2026, promulgazione non trovata); Cambogia già passata a entrambe le camere senza promulgazione reale trovata. Sei Paesi approvati internamente come al 2026-12-16, nessun deposito presso il depositario Cina reso pubblico, entrata in vigore non confermata, plenaria di Shanghai a dicembre senza data annunciata da Pechino. In parallelo, la stessa Camera ha approvato l'urgenza per il Marco Legal da IA (PL 2338/2023, testo Senato 2024 di stampo risk-based tipo AI Act, sistema nazionale coordinato da ANPD): voto di merito e testo finale pendenti, modifiche rimanderebbero al Senato.
- Natura: atti parlamentari procedurali, non ratifiche depositate né legge IA vigente. Il Brasile — che non ha sottoscritto la Doral Declaration — procede su due binari: WAICO (polo cinese) e legge nazionale risk-based (modello UE), senza che uno escluda l'altro.
- Mappa GGAP: `GovernanceInitiative` WAICO invariata (`bindingness: political` fino a deposito confermato); possibile futura `JurisdictionConflict` se standard WAICO e legge brasiliana/UE imporranno obblighi divergenti su identità agenti o disclosure. Il Marco Legal, se adottato, sarebbe `Commitment` legislativo nazionale con autorità (ANPD) e sanzioni: traduzione concreta più vicina al polo europeo che a WAICO, costi di conformità per piccoli operatori da valutare sul testo. Segnale misto: frammentazione tra poli, ma convergenza regolatoria nazionale risk-based fuori dai tre poli.
- Proposta per Roberto (choice, non azione): audit fonti GGAP-2 esteso a testo PL 2338/2023 quando pubblicato e ad atti primari WAICO Brasile/Madagascar, prima di qualsiasi voce GGAP-1; oppure solo annotazione nel monitoraggio finché non ci sono deposito WAICO o legge brasiliana adottata. Nessuna adesione, nessun contatto, nessun `verified_on`.

### Rimandi deduplicati 2026-12-17 (nessuna rinotifica)

- White House Accord on Super Intelligence esteso ad Amazon/Microsoft (annuncio 2026-12-16): già registrato in `speace-macro-daily-news-report.md` (run 2026-12-17) con implicazione GGAP esplicita (volontario, audit non pubblico, scadenze 2026-12-31/2027-01-31 per i sei originari, applicazione ai nuovi non dichiarata). Nessun delta GGAP nuovo oltre quanto lì registrato; prossimo test materiale: pubblicazione dei piani di attuazione entro il 2026-12-31.
- Processo esperti Stubb–Støre, «impegni verificabili» Meloni (testo primario governo.it del 2026-12-15: pause dove si rischia perdita di controllo umano, standard comuni su contenuti sintetici), posizione Merz/UE: nessuna traduzione in atto concreto emersa nelle fonti consultate in questo run oltre quanto in baseline.

### 2026-12-16 — USA–Cina: guardrail discussi a cena, nessun impegno; chip in segnali opposti

- Fonti: Reuters, 2026-12-16, https://www.reuters.com/world/trump-tells-reuters-that-he-xi-discussed-ai-guardrails-2026-12-16/ (agenzia, secondaria; riporta dichiarazioni telefoniche di Trump); readout cinese via Xinhua/MAE riportato da CNN, 2026-12-16, https://www.cnn.com/2026/12/16/asia/china-xi-trump-ai-chips-intl?cid=external-feeds_iluminar_meta (secondaria); sospensione spedizioni Nvidia: Reuters 2026-12-15 via SRN News, https://srnnews.com/exclusive-nvidia-halts-china-shipments-of-ai-chips-that-comply-with-us-export-rules-sources-say/ (fonti anonime, Nvidia senza commento).
- Fatto: Trump dichiara di aver discusso guardrail IA con Xi alla cena del 2026-12-15, che Xi sarebbe «inclined to do something» e che i due Paesi decideranno se agire insieme o separatamente («if he does them, I want to do them»). Il readout cinese non menziona guardrail IA; afferma invece disponibilità USA a esportare più chip e cooperazione nel settore chip, senza specificare quali. Trump a Reuters limita a «non-elite chips». Nessun testo, soglia, meccanismo o scadenza; estensione della tregua commerciale in scadenza 2027-01-10 non chiarita. In direzione opposta, Nvidia avrebbe sospeso spedizioni verso la Cina di chip consentiti dalle regole USA (tra cui L20, RTX Pro 5000, RTX Pro 6000D) e cancellato spedizioni RTX Pro 5500; motivo e durata ignoti, testimonianza del Segretario al Commercio Lutnick prevista 2026-12-17.
- Natura: dichiarazione politica unilaterale + fatto economico riportato e non confermato dall'azienda. Non è un'intesa bilaterale né un impegno verificabile; l'asimmetria dei readout è parte del dato.
- Mappa GGAP: `GovernanceInitiative` candidato `bilateral_arrangement` resta `proposed`, `bindingness: none`; nessun `Commitment` registrabile oltre `self_declared` di una sola parte; nessun `CapabilityThreshold`/`IncidentRecord`. Segnale scenario opposto (duopolio USA–Cina che decide per gli altri, chip come leva) più che Safety as Enabler; buchi §5 invariati (`C-CAPABILITY-THRESHOLD`, `C-INCIDENT-SHARING`, `C-COMMITMENT-VERIFICATION` proposti/missing).
- Proposta per Roberto (choice, non azione): a GGAP-1 registrare la voce bilaterale USA–Cina solo come candidata con `bindingness: none`, asimmetria readout annotata e `review_by` ancorata a scadenza tregua 2027-01-10 e testimonianza Lutnick; oppure restare alla sola baseline finché non esiste testo congiunto. Nessun `verified_on`.

### 2026-12-16 — WAICO: testo del trattato letto, Oman ratifica; entrata in vigore non confermata

- Fonti: testo dell'accordo istitutivo riprodotto da decisione NPC del 2026-11-06, https://life.lawtw.com/en/news/20261119154157f048a5 (riproduzione secondaria di testo ufficiale cinese, origine npc.gov.cn; da riverificare sul depositario prima di qualsiasi `verified_on`); tracker SouthwardTech aggiornato 2026-12-16, https://southwardtech.com/waico-entry-into-force-tracker/ (secondaria che dichiara di contare solo record ufficiali; decreto omanita via Oman News Agency non letto direttamente in questo run).
- Fatto: il trattato (firmato Shanghai 2026-07-16) crea organizzazione intergovernativa con sede a Shanghai, funzioni limitate al dominio civile: piattaforma domanda/offerta, capacity-building, coordinamento di strategie/regole/standard tecnici e interoperabilità, ecosistema open-source, governance globale in quadro ONU. Consiglio decisionale, consenso preferito, fallback due terzi, un voto per membro; contributi annuali; recesso con preavviso di un anno; depositario Cina. Nel testo letto non compaiono valutazione pre-deployment, soglie di capacità, condivisione di incidenti né meccanismo di verifica/sanzione. Entrata in vigore al deposito del terzo strumento (art. 15). Al 2026-12-16 sei Paesi risultano approvati internamente (Cina, Nicaragua, Russia, Georgia, Oman con decreto reale 123/2026 del 2026-12-16, Indonesia per dichiarazione governativa senza strumento trovato); nessun deposito reso pubblico, entrata in vigore non confermata. Prima plenaria del Consiglio attesa a Shanghai in dicembre per regole di procedura, segretariato e finanze, data non annunciata da Pechino.
- Natura: trattato firmato non ancora in vigore (per quanto pubblico) + atti nazionali di ratifica. Rispetto alla baseline, «statuto da verificare» è ora parzialmente risolto: obblighi deboli/cooperativi nel testo, meccanismi operativi rimandati a regole future.
- Mappa GGAP: `GovernanceInitiative` `intergovernmental_org`, `bindingness: treaty` solo a entrata in vigore confermata dal depositario, fino ad allora `political`; nessun `Commitment`/`CapabilityThreshold`/`IncidentRecord` nel testo. Potenziale `JurisdictionConflict` futuro se standard WAICO e quadro UE/USA divergeranno su identità agenti o disclosure (tipo 5/2, §6). Segnale misto: interoperabilità/standard aperti dichiarati (Safety as Enabler potenziale) dentro polo concorrente senza verifica indipendente (frammentazione).
- Proposta per Roberto (choice, non azione): audit fonti GGAP-2 sul testo depositario e sulle regole di Shanghai quando pubblicate, prima di qualsiasi voce a GGAP-1; oppure registrare subito la candidata con stato «trattato non in vigore, depositi non pubblici». Nessuna adesione, nessun contatto, nessun `verified_on`.

### Rimandi deduplicati 2026-12-16 (nessuna rinotifica)

- Doral Declaration (2026-12-15) e agenda Burnham/Manchester Compact 2027: già registrati in `speace-macro-daily-news-report.md` (aggiornamento 2026-12-16) e coerenti con baseline; implicazione GGAP già contenuta nella specifica (dichiarazione politica, sovranità nazionale, cooperazione volontaria, nessun meccanismo di verifica). Nessun delta nuovo in questo run.
- Processo esperti Stubb–Støre, «impegni verificabili» Meloni, posizione Merz/UE: nessuna traduzione in atto concreto emersa nelle fonti consultate in questo run oltre quanto in baseline.
