# SIK — Registro documentale dei dispositivi IoT e asset connessi

Elenco generato da `scripts/validate_device_registry.py --write-index` dai record in
`records/`. Non modificare le tabelle a mano.

**Confine:** la registrazione documentale (PR mergiata) non è ammissione tecnica,
non collega un dispositivo, non concede depth o capability e non lo rende operante
per il SIK. Connessione, ammissione e operatività richiedono gate/ledger, operatore
responsabile, licenza/termini ed eventuale trattato, con decisioni separate
(SIK-IOTREG). Procedura: [REGISTRATION.md](REGISTRATION.md). Specifica:
[SIK-IOTREG](../spece-macro/sik-iotreg-device-asset-registry-offline-spec.md).

## Sintesi

- Dispositivi/asset ammessi e operanti per il SIK: **0**.
- Fonti catalogo aggregate lette in sola lettura: **4**.
- Record individuali di dispositivi/asset: **0**.
- Infrastruttura correlata (gateway/edge, non dispositivi operanti): **1**.

## Dispositivi e asset ammessi/operanti per il SIK

Nessun dispositivo o asset risulta ammesso e operante per il SIK.

## Fonti catalogo e asset catalogati (aggregati)

Le entry seguenti sono conteggi da query predefinite su cataloghi dichiarati aperti.
I singoli dispositivi non sono stati contattati, adottati o ammessi.

| Fonte / asset aggregato | Tipo | Dominio | Funzione operatore | Funzione corrente SIK | Connessione fonte | Dispositivi | Ammissione | Entry / proposte | Freschezza | Record |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| `source-fintraffic-road-weather` (Fintraffic Digitraffic — stazioni meteo stradali) | road_weather_station | infrastruttura, mobilità, ambiente, smart city | Misura e pubblicazione di condizioni meteorologiche stradali. | Scoperta candidate da catalogo | source_readonly | catalogued_only | not_admitted | 529 / 10 | current | [record](records/source-fintraffic-road-weather.json) |
| `source-hamburg-ev-charging` (Amburgo — siti pubblici di ricarica EV) | ev_charging_site | smart city, mobilità, energia/rete, infrastruttura | Pubblicazione di siti e punti di ricarica per veicoli elettrici. | Scoperta candidate da catalogo | source_readonly_stale | catalogued_only | not_admitted | 1287 / 10 | stale_terms_check_failed | [record](records/source-hamburg-ev-charging.json) |
| `source-opensensemap-rome` (openSenseMap — query area Roma) | environmental_sensor | smart city, ambiente | Pubblicazione di misure ambientali da senseBox. | Scoperta candidate da catalogo | source_readonly | catalogued_only | not_admitted | 2 / 2 | current | [record](records/source-opensensemap-rome.json) |
| `source-sensor-community-rome` (Sensor.Community — query area Roma) | air_quality_sensor | smart city, ambiente | Pubblicazione di misure ambientali e di qualità dell'aria. | Scoperta candidate da catalogo | source_readonly | catalogued_only | not_admitted | 0 / 0 | current_empty_result | [record](records/source-sensor-community-rome.json) |

## Record individuali non operanti

Nessun record individuale di dispositivo o asset è presente.

## Infrastruttura correlata

Gateway ed edge computer sono elencati per contesto operativo, ma non sono
conteggiati come dispositivi IoT operanti e non rendono operanti gli apparati
eventualmente raggiungibili dietro di essi.

| Record | Tipo | Dominio | Funzione corrente SIK | Stato esterno | Connessione SIK | Ammissione | Record |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `gateway-cell-b-local` (cell-b-local-gateway) | gateway | laboratorio, infrastruttura | Trasporto proposte; Trasporto ricevute | offline_at_last_recorded_poll | gateway_proposal_only_offline | not_admitted | [record](records/gateway-cell-b-local.json) |

## Copertura vuota esplicita

Domini senza dispositivi/asset ammessi e operanti per il SIK:

- industria: **0** ammessi/operanti.
- robotica: **0** ammessi/operanti.
- smart home: **0** ammessi/operanti.
- logistica: **0** ammessi/operanti.
- edifici: **0** ammessi/operanti.
