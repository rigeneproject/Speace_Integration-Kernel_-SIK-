# Ricerca giornaliera IoT via SIK — sintesi aggregata

> Archivio report programmati SIK — contenuti completi del 2026-12-27, run di archiviazione 2026-12-28. Solo sintesi aggregata per catalogo: nessun candidate ID, endpoint o dettaglio indoor/mobile. Mappatura catalogue-only su cataloghi dichiarati aperti e registrati in SIK; nessun contatto diretto con dispositivi.

Ultimo run incluso: 2026-12-27. Base SIK del run: `74565bc` con patch diagnostica locale non pushatata (parser openSenseMap slim, branch diagnostico locale).

| Catalogo | Stato | Entries | Proposte conteggiate | Parser drift | Ledger |
|---|---|---:|---:|---|---|
| openSenseMap (Roma) | ok | 2 | 2 | no | catena valida |
| Sensor.Community (Roma) | ok | 3 | 3 | no | catena valida |
| Ricarica EV Amburgo | fallito (stage termini) | — | — | — | catena valida |
| Fintraffic meteo stradale (Finlandia, senza telecamere) | ok | 529 | 10 | no | catena valida |

openSenseMap (2 entries/proposte, parser drift assente, flag personali 0) e Fintraffic (529 entries, 10 proposte conteggiate) invariati rispetto al run precedente. Sensor.Community passa da 4 a 3 entries/proposte nella finestra interrogata (parser drift assente, flag personali 0). Amburgo è fallito allo stage termini il 2026-12-27 come nei run precedenti: nessun nuovo snapshot di licenza acquisito, baseline precedente conservata localmente, senza retry.

Hash snapshot licenza (troncati): openSenseMap `131d4a9c0950`, Sensor.Community `cd765be14afc`, Amburgo non acquisito in questo run, Fintraffic `8a305e81061d`.
