# SIK — Registrazione documentale di dispositivi IoT e asset connessi

Procedura con cui un dispositivo, un asset fisico, una fonte catalogo o
un'infrastruttura correlata viene elencata nel registro documentale SIK.
Il registro è in [README.md](README.md); lo schema è in
[schema/device-record.schema.json](schema/device-record.schema.json); la
specifica di riferimento è
[SIK-IOTREG](../spece-macro/sik-iotreg-device-asset-registry-offline-spec.md).

## Confine non negoziabile

- Una PR aperta è una **proposta** (`documentary: proposed`), non una
  registrazione.
- Il merge del fondatore è **registrazione documentale**. Non è ammissione
  tecnica, connessione, adozione del dispositivo o operatività per il SIK.
- Ammissione, depth, capability, sessione e trattato nascono solo dal gate
  SIK e dal ledger, con operatore responsabile, licenza/termini ed evidenze,
  tramite decisione separata. Fino ad allora:
  `technical_admission: not_admitted`, `operating_for_sik: false`,
  `depth_granted: null`, `capabilities_granted: []`.
- Una entry in un catalogo dichiarato aperto non è un dispositivo connesso.
  La lettura di una fonte collega la fonte in sola lettura, non ogni
  dispositivo elencato.
- Un aggregato (catalogo, sito, flotta, rete) non può essere promosso a
  dispositivo singolo o dichiarato operante senza descriptor e decisione
  separati.
- Il repository è pubblico: nessun segreto, token, chiave, credenziale,
  candidate ID, endpoint diretto di dispositivo, coordinata precisa o dato
  personale nei record. Il validatore rifiuta chiavi e pattern noti, ma la
  revisione umana resta obbligatoria.

## Tipi di record

- `catalogue_source_aggregate`: fonte catalogo e conteggi aggregati;
- `device`, `sensor_node`, `machine`, `robot`, `vehicle`, `station`,
  `charging_site`, `charging_point`, `building_system`,
  `infrastructure_asset`, `production_line`: asset singoli o delimitati;
- `fleet_or_network_aggregate`: flotta o rete solo in aggregato;
- `gateway`, `edge_computer`: infrastruttura correlata, non conteggiata come
  dispositivo IoT operante.

Ogni record dichiara dominio primario/secondario, tipo, funzione per
l'operatore, ruoli e funzioni correnti nel SIK, funzioni soltanto potenziali,
stato esterno, stato di connessione SIK, stato di ammissione, provenance,
licenza/termini, evidenze, limiti e revoca.

## Passi per il proponente

1. Leggere SIK-IOTREG, SIK-IND 6.0 se il dominio è industriale/smart
   city/infrastrutturale, Charter e profilo `speace-cell-v0.4`.
2. Scegliere un `record_id` stabile (`[a-z0-9-]`, es.
   `source-nome-area`, `robot-nome-01`, `gateway-nome`); non riusare id di
   record revocati.
3. Copiare
   [templates/device-record.template.json](templates/device-record.template.json)
   in `records/<record_id>.json` e compilarlo. Dichiarare esplicitamente ciò
   che **non** è verificato: identità, operatore, licenza, stato esterno,
   connessione, calibrazione, manutenzione e funzione effettiva.
4. Per fonti catalogo usare solo conteggi aggregati e freschezza; non inserire
   candidate ID o endpoint dei singoli dispositivi.
5. Per asset individuali usare ID opachi e granularità geografica minima;
   endpoint, coordinate precise e dati personali restano fuori dal registro
   pubblico.
6. Eseguire `python3 scripts/validate_device_registry.py --write-index` e
   committare record e indice rigenerato. Non modificare l'indice a mano.
7. Aprire la PR verso `main` dichiarando se si chiede solo registrazione
   documentale o anche un percorso separato di adozione/ammissione. La PR
   documentale non copre il secondo.
8. Attendere revisione e merge del fondatore. Silenzio non è approvazione;
   una PR chiusa senza merge lascia lo stato a proposta non registrata.

## Passi per il fondatore

1. Verificare operatore, licenza/termini, tipo/dominio, funzioni correnti vs
   potenziali, evidenze, freschezza e assenza di dati sensibili; correggere
   stati sovrastimati prima del merge.
2. Decidere separatamente: registrazione documentale, eventuale adozione di
   una candidate, eventuale percorso di ammissione gate/ledger, eventuale
   trattato o connessione. Il merge copre solo la registrazione documentale,
   se dichiarata nella PR.
3. Dopo il merge, aggiornare nel record `pull_request`, `merge_commit` e
   `registered_on` (PR successiva o stesso merge se i valori sono già noti),
   impostare `documentary: documentary_registered` e rigenerare l'indice.

## Aggiornamenti, sospensione, revoca

- Cambi di tipo, dominio, funzione, licenza, stato esterno, connessione o
  freschezza: nuova PR che modifica il record e rigenera l'indice.
- Sospensione/revoca documentale: PR del fondatore che imposta
  `documentary: suspended|revoked` conservando il record. La revoca tecnica,
  se un giorno esisterà un asset ammesso, è atto del gate/ledger e va
  registrata qui solo come riferimento.
- Transizioni di `technical_admission`, `operating_for_sik`,
  `depth_granted` o capability in una PR documentale sono **invalide** senza
  riferimento a una decisione del gate/ledger e dell'operatore.
- Licenza/termini scaduti o ritirati, evidenza scaduta, trattato scaduto o
  gateway offline impongono declassamento, quarantena o revoca secondo
  SIK-IOTREG; lo stato fisico locale resta sotto il controllore
  dell'operatore.

## Stati

| Campo | Valori | Chi lo decide |
| :--- | :--- | :--- |
| `documentary` | proposed → documentary_registered → suspended / revoked | fondatore (merge) |
| `external_operational_state` | active / gathering / maintenance / offline / unknown | operatore / evidenza registrata |
| `sik_connection_state` | not_contacted / catalogued_only / source_readonly / gateway_proposal_only / connected_readonly / connected_supervised / suspended / revoked / retired | fondatore + operatore + trattato |
| `technical_admission` | not_admitted → admitted → suspended / revoked | solo gate + ledger |
| `operating_for_sik` | false → true solo se ammesso, connesso ed evidenza recente | gate + operatore |
| `depth_granted`, `capabilities_granted` | null / [] finché non ammesso | solo gate |

Esempi iniziali: quattro fonti catalogo aggregate e un gateway correlato,
tutti proposti/documentali, non ammessi e non operanti per il SIK.
