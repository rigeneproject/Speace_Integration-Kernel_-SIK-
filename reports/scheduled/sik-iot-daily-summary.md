# Ricerca giornaliera IoT via SIK — sintesi aggregata

> Archivio report programmati SIK — aggiornamento 2026-12-19. Solo sintesi aggregata per catalogo: nessun candidate ID, endpoint o dettaglio indoor/mobile. Mappatura catalogue-only su cataloghi dichiarati aperti e registrati in SIK; nessun contatto diretto con dispositivi.

Ultimo run: 2026-12-19. Commit SIK del run: `2ec17bd`.

| Catalogo | Stato | Entries | Proposte conteggiate | Parser drift | Ledger |
|---|---|---:|---:|---|---|
| openSenseMap (Roma) | ok | 0 | 0 | sì | catena valida |
| Sensor.Community (Roma) | ok | 4 | 4 | no | catena valida |
| Ricarica EV Amburgo | fallito allo stage termini (HTTP 503) | — | — | — | catena valida |
| Fintraffic meteo stradale (Finlandia, senza telecamere) | ok | 529 | 10 | no | catena valida |

Per Amburgo lo snapshot di licenza non è stato ottenuto nel run del 2026-12-19 e la baseline riuscita precedente è conservata localmente; nessun retry lo stesso giorno.

Hash snapshot licenza (troncati): openSenseMap `131d4a9c0950`, Sensor.Community `cd765be14afc`, Amburgo non ottenuto il 2026-12-19, Fintraffic `8a305e81061d`.
