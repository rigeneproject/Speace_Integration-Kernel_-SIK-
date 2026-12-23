# Ricerca giornaliera IoT via SIK — sintesi aggregata

> Archivio report programmati SIK — contenuti completi del 2026-12-22, run di archiviazione 2026-12-23. Solo sintesi aggregata per catalogo: nessun candidate ID, endpoint o dettaglio indoor/mobile. Mappatura catalogue-only su cataloghi dichiarati aperti e registrati in SIK; nessun contatto diretto con dispositivi.

Ultimo run incluso: 2026-12-22. Base SIK del run: `a60eb73` con patch diagnostica locale non pushatata (parser openSenseMap).

| Catalogo | Stato | Entries | Proposte conteggiate | Parser drift | Ledger |
|---|---|---:|---:|---|---|
| openSenseMap (Roma) | ok | 0 | 0 | sì (forma slim accertata) | catena valida |
| Sensor.Community (Roma) | ok | 4 | 4 | no | catena valida |
| Ricarica EV Amburgo | fallito (stage termini) | — | — | — | catena valida |
| Fintraffic meteo stradale (Finlandia, senza telecamere) | ok | 529 | 10 | no | catena valida |

Amburgo è fallito allo stage termini il 2026-12-22: nessun nuovo snapshot di licenza acquisito e baseline precedente conservata localmente, senza retry. Sensor.Community (4) e Fintraffic (529) invariati rispetto al run precedente. openSenseMap resta a 0 entries con parser drift: la forma slim della risposta è stata accertata e la correzione del parser resta locale, senza push.

Hash snapshot licenza (troncati): openSenseMap `131d4a9c0950`, Sensor.Community `cd765be14afc`, Amburgo non acquisito in questo run, Fintraffic `8a305e81061d`.
