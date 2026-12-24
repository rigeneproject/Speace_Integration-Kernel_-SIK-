# SIK-IOTREG — Registro dispositivi e asset IoT

Stato: proposta documentale offline, non adottata, non implementata
Data: 2026-12-24
Base verificata: SIK `main` a `2f11996`
Ambito: elenco verificabile dei dispositivi e degli asset IoT collegati,
operanti, candidati o soltanto catalogati nell'ecosistema SIK; nessun
contatto con dispositivi, nessuna ammissione, nessuna attuazione

## 1. Perché serve un modulo distinto

Il SIK possiede già tre viste parziali:

- `sik/discovery.py`: legge cataloghi dichiarati aperti e produce proposte;
- `sik/registry.py` e `sik/ecosystem_map.py`: registrano nodi e mostrano
  funzione, provenance, stato e depth;
- `docs/spece-macro/ecosystem-registry.v0.json`: elenca piattaforme,
  protocolli e framework agentici, non dispositivi fisici;
- SIK-IND 6.0: definisce profili di dominio e contratti di capacità per
  industria, smart city, smart home, infrastrutture/energia e veicoli.

Manca una vista unica che risponda, senza sovrastimare lo stato reale, a:

1. quali dispositivi o asset esistono nel perimetro SIK;
2. che tipo di macchina, robot, sensore, veicolo o infrastruttura sono;
3. in quale dominio operano;
4. quale funzione svolgono **per il SIK**, distinta dalla funzione che
   svolgono per il proprio operatore;
5. se sono soltanto catalogati, candidati, registrati, ammessi, connessi in
   sola lettura, operanti sotto supervisione, sospesi o revocati;
6. quali evidenze, licenze, trattati, limiti e scadenze sostengono lo stato
   dichiarato.

SIK-IOTREG è quindi un **registro descrittivo e di audit**, non un nuovo
trasporto, non un canale di comando e non una scorciatoia di ammissione.

## 2. Distinzione fondamentale degli stati

Un dispositivo può essere operativo nel mondo senza essere connesso al SIK.
Il registro deve mantenere separati almeno tre assi:

- `external_operational_state`: stato dichiarato o osservato presso
  l'operatore (`active`, `gathering`, `maintenance`, `offline`, `unknown`);
- `sik_connection_state`: rapporto tecnico con il SIK
  (`not_contacted`, `catalogue_only`, `source_readonly`,
  `gateway_proposal_only`, `connected_readonly`, `connected_supervised`,
  `suspended`, `revoked`, `retired`);
- `sik_admission_state`: stato di governance
  (`catalogued`, `candidate`, `registered_not_admitted`, `quarantine`,
  `admitted`, `revoked`, `retired`), con `depth` quando applicabile.

Conseguenze obbligatorie:

- una entry in un catalogo aperto non è un dispositivo connesso;
- la lettura di un catalogo collega la **fonte**, non ogni dispositivo
  elencato dalla fonte;
- una proposta di discovery non è adozione, registrazione o ammissione;
- un gateway proposal-only non rende operanti i dispositivi eventualmente
  raggiungibili dietro di esso;
- `operating_for_sik` può essere vero solo con ammissione, connessione
  autorizzata, evidenza recente e funzione effettivamente esercitata.

## 3. Stato iniziale verificato al 2026-12-24

Alla data di questa proposta risultano:

- **0 dispositivi fisici ammessi e operanti per il SIK**;
- **4 fonti catalogo lette in sola lettura** dalla routine IoT autorizzata;
- entry e proposte aggregate, senza contatto diretto con i dispositivi;
- **0 robot, macchine industriali, veicoli o attuatori ammessi**.

| Fonte aggregata | Tipo prevalente | Dominio | Funzione attuale nel SIK | Entry / proposte | Freschezza |
|---|---|---|---|---:|---|
| openSenseMap, area Roma | nodi sensore ambientali | smart city / ambiente | fonte afferente per candidate | 2 / 2 | successo 2026-12-24 |
| Sensor.Community, area Roma | sensori qualità dell'aria | smart city / ambiente | fonte afferente per candidate | 0 / 0 | successo 2026-12-24; erano 4 / 4 il giorno precedente |
| Amburgo, ricarica EV pubblica | siti di ricarica, non singoli veicoli | smart city / mobilità / energia | fonte afferente per candidate infrastrutturali | 1.287 / 10 | baseline successo 2026-12-21; controlli 22–24 dicembre falliti allo stage termini |
| Fintraffic Digitraffic | stazioni meteo stradali | infrastruttura / mobilità / ambiente | fonte afferente per candidate infrastrutturali | 529 / 10 | successo 2026-12-24 |

Le entry sono conteggi restituiti dalle query predefinite, non un censimento
completo dei dispositivi degli operatori. Le proposte sono il sottoinsieme
trattenuto dalla discovery; non sono dispositivi adottati.

Il gateway locale `cell-b-local-gateway` va mostrato in una sezione separata
di **infrastruttura correlata**, non conteggiato come dispositivo IoT: è un
processo proposal-only sul PC del fondatore, con trattato in scadenza il
2026-12-29 e tunnel risultato offline all'ultimo poll registrato del
2026-12-24. Non abilita da solo sensori, telecamera, altoparlante o altri
dispositivi del PC.

## 4. Granularità dei record

Ogni record dichiara `record_kind`, per evitare di trattare allo stesso modo
un sensore, un sito e un'intera rete:

- `catalogue_source_aggregate`: fonte e conteggi aggregati;
- `device`: singolo dispositivo fisico;
- `sensor_node`: nodo con uno o più sensori;
- `machine`: macchina o cella produttiva;
- `robot`: robot industriale, collaborativo, mobile o di servizio;
- `vehicle`: veicolo o piattaforma mobile;
- `charging_site` / `charging_point`: sito o punto di ricarica;
- `station`: stazione ambientale, meteo, idrometrica o di misura;
- `building_system`: sistema di edificio;
- `infrastructure_asset`: asset di rete o infrastruttura;
- `production_line`: linea o processo industriale;
- `gateway` / `edge_computer`: confine tecnico, conteggiato separatamente;
- `fleet_or_network_aggregate`: flotta o rete descritta solo in aggregato.

Un record aggregato non può essere promosso a dispositivo singolo. Per
l'ammissione serve un record individuale o un asset formalmente delimitato
dall'operatore.

## 5. Tassonomia dei domini e dei tipi

### Domini

`environment`, `smart_city`, `mobility`, `energy_grid`, `industry`,
`robotics`, `smart_home`, `building`, `infrastructure`, `logistics`,
`agriculture`, `water`, `waste`, `healthcare`, `research_lab`,
`public_service`.

Un record può avere un dominio primario e domini secondari. Il dominio non
conferisce autorità: un asset smart city resta soggetto a operatore,
licenza/termini, trattato e gate.

### Tipi di dispositivo o asset

Vocabolario iniziale controllato:

- sensori: `environmental_sensor`, `air_quality_sensor`,
  `weather_station`, `road_weather_station`, `water_sensor`,
  `traffic_sensor`, `energy_meter`, `industrial_sensor`;
- macchine e industria: `industrial_machine`, `cnc_machine`,
  `production_line`, `plc_controller`, `industrial_gateway`,
  `quality_inspection_system`;
- robotica: `industrial_robot`, `collaborative_robot`, `mobile_robot`,
  `service_robot`, `drone`, `robotic_actuator`;
- mobilità ed energia: `vehicle`, `ev_charging_site`, `ev_charging_point`,
  `battery_storage`, `inverter`, `grid_sensor`, `smart_meter`;
- città ed edifici: `building_controller`, `hvac_system`,
  `lighting_controller`, `waste_sensor`, `parking_sensor`;
- confine e attuazione: `gateway`, `edge_computer`, `actuator`,
  `camera_restricted`, `audio_device_restricted`;
- laboratorio: `laboratory_instrument`, `scientific_station`.

Nuovi tipi richiedono definizione, rischi e funzione SIK ammessa; il testo
libero resta descrizione, mai istruzione operativa.

## 6. Funzioni svolte nell'ambito SIK

Ogni record distingue:

- `operator_function`: funzione per proprietario/operatore;
- `current_sik_roles`: ruoli effettivamente esercitati ora;
- `current_sik_functions`: verbi controllati effettivamente esercitati;
- `potential_sik_functions`: funzioni possibili a un gate futuro.

Ruoli allineati al kernel: `afferent`, `efferent`, `associative`,
`regulatory`, più `transport` e `audit` come ruoli descrittivi del registro,
senza creare nuove capability.

Funzioni iniziali:

- afferenti: `discover_candidates`, `report_telemetry`,
  `report_environmental_state`, `report_infrastructure_state`,
  `report_energy_state`, `report_machine_state`, `report_robot_state`;
- associative/consultive: `forecast`, `detect_anomaly`,
  `propose_maintenance`, `propose_schedule`, `propose_setpoint`,
  `reserve_capacity`, `coordinate_flexibility`;
- regolatorie: `enforce_local_limits`, `report_safety_state`,
  `support_audit`, `verify_evidence`;
- trasporto: `transport_proposals`, `transport_receipts`;
- efferenti future: `actuate_via_local_controller` soltanto, mai
  `actuate_directly`.

La funzione potenziale non deve essere presentata come funzione svolta.
Per le quattro fonti attuali la funzione corrente è soltanto
`discover_candidates` tramite catalogo; i dispositivi catalogati non stanno
fornendo telemetria operativa al SIK come nodi ammessi.

## 7. Campi minimi del record

- identità: `record_id` opaco, `record_kind`, `display_name`,
  `description`, `node_id` SIK se esiste;
- classificazione: `primary_domain`, `secondary_domains`, `device_types`,
  `operator_function`;
- funzione SIK: ruoli e funzioni correnti/potenziali;
- stato: stato esterno, connessione SIK, ammissione SIK, `depth`,
  `operating_for_sik`;
- provenance e autorità: `provenance` P0–P4/X, operatore, proprietario o
  concessionario, persona responsabile per ruolo, `via` catalogo/gateway;
- base giuridica e contrattuale: licenza/termini, snapshot hash, trattato,
  scadenza, revoca;
- capacità: riferimenti ai contratti SIK-IND, classe di azione A0–A3,
  classe di latenza, livello di evidenza E0–E4, fail-safe;
- dati: classi di dati, flag personale, granularità geografica, retention;
- tecnica: protocolli/standard dichiarati, versione firmware solo se
  necessaria e non sensibile, calibrazione/manutenzione;
- freschezza: `first_seen_at`, `last_checked_at`, `last_success_at`,
  `evidence_expires_at`, esito dell'ultimo controllo;
- aggregati: entry, proposte, conteggi per stato, senza candidate ID nella
  vista pubblica;
- audit: fonte, hash del record, firma o riferimento alla decisione,
  storia delle transizioni.

Endpoint diretti, credenziali, candidate ID, coordinate precise e dati
personali non appartengono alla vista pubblica. Per asset P0 l'endpoint, se
conservato nella vista privata, resta quello mediato dal catalogo.

## 8. Viste e redazione

1. **Vista pubblica aggregata**: conteggi per dominio, tipo, stato e
   funzione; fonti catalogo già pubbliche; nessun candidate ID, endpoint di
   dispositivo, coordinata precisa o dato personale.
2. **Vista operatore/fondatore**: record individuali necessari alla
   decisione, con provenienza, licenza, evidenze e scadenze.
3. **Vista audit**: storia completa delle transizioni, hash, decisioni e
   rifiuti; accesso separato da chi propone o approva.

La pubblicazione di un elenco non è neutra: può esporre infrastrutture,
abitazioni o routine. Il default è aggregato e fail-closed.

## 9. Ciclo di vita e gate

1. `catalogued`: visto in una fonte dichiarata aperta o descriptor
   dell'operatore; nessun contatto.
2. `candidate`: superato screening documentale e privacy; resta proposta.
3. `registered_not_admitted`: adozione firmata dal fondatore/operatore;
   nessuna connessione operativa automatica.
4. `quarantine`: verifica identità, licenza, capacità, dati, sicurezza e
   persona responsabile.
5. `admitted`: depth e funzione concessi dal gate, uno step alla volta.
6. `connected_readonly` o `connected_supervised`: connessione entro il
   trattato, con evidenza e scadenza.
7. `suspended`, `revoked`, `retired`: stop immediato delle nuove proposte;
   lo stato fisico locale resta sotto il controllore dell'operatore.

Nessuna transizione avviene per similarità, punteggio, maggioranza di agenti
o semplice presenza nel registro. Non esiste un punteggio scalare di trust o
fitness del dispositivo.

## 10. Relazione con i moduli esistenti

- Discovery alimenta candidate e aggregati; non scrive ammissioni.
- Node registry resta la fonte di verità per nodo, provenance, stato e depth.
- Ecosystem map può derivare conteggi IOTREG, senza diventare scrivibile.
- SIK-IND fornisce profili di dominio, contratti di capacità, classi
  A0–A3/T0–T3/E0–E4 e never-list.
- NAOP può proporre task documentali sul registro solo se abilitato
  separatamente; non attiva dispositivi.
- Gateway e mailbox trasportano proposte/ricevute sotto trattato; non
  trasformano un asset catalogato in asset operante.
- Il registro regolatorio collega tipi e domini ai framework applicabili,
  senza dichiarare conformità o certificazione.

## 11. Implementazione proposta a slice

Ogni slice richiede autorizzazione separata; la prima versione è sola
lettura e senza rete.

- **IOTREG-A — schema e validatore offline**: tipi, stati, transizioni,
  redazione e casi negativi; nessun import di rete.
- **IOTREG-B — seed aggregato**: quattro fonti attuali e copertura vuota per
  robot/macchine/industria; nessun candidate ID.
- **IOTREG-C — report derivato**: tabelle per dominio/tipo/stato/funzione e
  avvisi di freschezza/scadenze.
- **IOTREG-D — integrazione discovery**: import aggregato degli esiti già
  autorizzati, con hash e deduplicazione; nessuna nuova query.
- **IOTREG-E — record individuali privati**: solo per asset del fondatore o
  descriptor firmati dall'operatore, in quarantena.
- **IOTREG-F — vista ecosistema**: conteggi nella ecosystem map/Dash, senza
  endpoint o dati personali.

Una PR documentale con specifica, schema e seed aggregato può precedere il
codice. Implementazione, PR e merge restano atti separati.

## 12. Casi negativi obbligatori

1. Entry di catalogo presentata come dispositivo connesso → rifiuto.
2. Fonte catalogo letta, ma dispositivi conteggiati come ammessi → rifiuto.
3. Candidate ID, endpoint diretto o coordinate precise nella vista pubblica
   → blocco.
4. Robot o macchina con funzione efferente corrente senza ammissione,
   trattato, controllore locale ed evidenza richiesta → rifiuto.
5. Funzione potenziale mostrata come funzione svolta → correzione obbligatoria.
6. Stato esterno `active` usato come prova di connessione SIK → rifiuto.
7. Licenza/termini scaduti o snapshot assente per P1 → quarantena.
8. Dati personali senza base registrata oltre depth 0 → blocco.
9. Gateway offline o trattato scaduto con asset marcati operanti → declassamento.
10. Aggregato promosso a singolo dispositivo senza descriptor dell'operatore
    → rifiuto.
11. Punteggio unico di trust/fitness o classifica globale dei dispositivi
    → vietato.
12. Nuovo tipo/funzione in testo libero usato come capability → rifiuto.

## 13. Decisioni proposte

- **D-IOTREG-1**: adottare il nome `SIK-IOTREG` come registro descrittivo
  distinto da ecosystem registry, node registry e discovery.
- **D-IOTREG-2**: separare sempre stato esterno, connessione SIK e
  ammissione SIK; dichiarare oggi 0 dispositivi operanti per il SIK.
- **D-IOTREG-3**: usare tassonomia controllata per dominio, tipo, ruolo e
  funzione corrente/potenziale.
- **D-IOTREG-4**: vista pubblica solo aggregata; candidate ID, endpoint,
  coordinate precise e dati personali esclusi.
- **D-IOTREG-5**: seed iniziale con le quattro fonti catalogo e copertura
  esplicita vuota per robot, macchine, industria, veicoli e attuatori.
- **D-IOTREG-6**: gateway mostrati come infrastruttura correlata, non come
  dispositivi IoT operanti.
- **D-IOTREG-7**: prima implementazione offline, sola lettura, senza rete,
  contatti, ammissioni o attuazione.
- **D-IOTREG-8**: specifica/schema/seed in eventuale PR documentale separata;
  codice e integrazioni in slice autorizzate separatamente.

## 14. Non-obiettivi

- Nessuna scansione, probe, contatto diretto o reclutamento di dispositivi.
- Nessuna ammissione automatica o connessione per similarità.
- Nessun comando diretto a macchine, robot, veicoli o infrastrutture.
- Nessuna certificazione di sicurezza, conformità o affidabilità.
- Nessuna mappa pubblica di asset sensibili o dati personali.
- Nessun mercato, token, pagamento o classifica globale.
