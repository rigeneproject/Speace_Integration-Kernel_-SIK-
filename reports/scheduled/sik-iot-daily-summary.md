# Ricerca giornaliera IoT via SIK — sintesi aggregata

> Archivio report programmati SIK — contenuti completi del 2026-12-23, run di archiviazione 2026-12-24. Solo sintesi aggregata per catalogo: nessun candidate ID, endpoint o dettaglio indoor/mobile. Mappatura catalogue-only su cataloghi dichiarati aperti e registrati in SIK; nessun contatto diretto con dispositivi.

Ultimo run incluso: 2026-12-23. Base SIK del run: `74565bc` con patch diagnostica locale non pushatata (parser openSenseMap slim, branch diagnostico locale).

| Catalogo | Stato | Entries | Proposte conteggiate | Parser drift | Ledger |
|---|---|---:|---:|---|---|
| openSenseMap (Roma) | ok | 2 | 2 | no | catena valida |
| Sensor.Community (Roma) | ok | 4 | 4 | no | catena valida |
| Ricarica EV Amburgo | fallito (stage termini) | — | — | — | catena valida |
| Fintraffic meteo stradale (Finlandia, senza telecamere) | ok | 529 | 10 | no | catena valida |

openSenseMap torna leggibile con la correzione parser slim locale: 2 entries/proposte, parser drift assente e flag personali 0. Sensor.Community (4) e Fintraffic (529) invariati rispetto al run precedente. Amburgo è fallito allo stage termini il 2026-12-23 come il giorno precedente: nessun nuovo snapshot di licenza acquisito, baseline precedente conservata localmente, senza retry.

Hash snapshot licenza (troncati): openSenseMap `131d4a9c0950`, Sensor.Community `cd765be14afc`, Amburgo non acquisito in questo run, Fintraffic `8a305e81061d`.
