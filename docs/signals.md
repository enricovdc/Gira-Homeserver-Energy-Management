# Signals

| Prefix | Meaning |
|---|---|
| `CON_` | connector between worksheets |
| `GA_` | general group address |
| `GRD_` | grid measurement |
| `HP_` | heat pump |
| `FTN_`, `POOL_` | consumer, one prefix each |

## Connectors

| Signal | Unit | Made in | Used in |
|---|---|---|---|
| `CON_PriceLevelSlow` | 0 to 3 | 1 | 5 |
| `CON_PriceNowSlow` | euro/kWh | 1 | 8 |
| `CON_PriceAliveSlow` | 0/1 | 1 | visualisation |
| `CON_PriceLevelFast` | 0 to 3 | 2 | 7 |
| `CON_PriceNowFast` | euro/kWh | 2 | 8 |
| `CON_PriceAliveFast` | 0/1 | 2 | visualisation |
| `CON_Headroom` | A | 3 | 4, charger |
| `CON_WorstPhase` | A | 3 | logging |
| `CON_PowerTotal` | W | 3 | 8 |
| `CON_GridAlive`, `CON_GridLost` | 0/1 | 3 | 4, 8, 9 |
| `CON_ShedLevel` | 0 to 4 | 4 | 9, or 5 and 7 directly |
| `CON_HpOffset` | K | 5 | 6 |
| `CON_HpPreload` | 0/1 | 5 | 6 |
| `CON_LoadLevel` | 0 to 4 | 9 | 5, 7 |
| `CON_AllowedKw`, `CON_MonthPeakKw` | kW | 9 | visualisation |

## What happens when something fails

| Failure | Detected by | Result |
|---|---|---|
| No valid prices | `HasSpread`, immediately | `PriceLevel` 1, no offset |
| Price module stopped | watchdog, 2.5 hours | `PriceLevel` 1 |
| Meter unreachable | watchdog, 30 seconds | `ShedLevel` 0, nothing is shed, house energy is not counted |
| Heat pump does not respond | `NoResponse`, 20 minutes | message, no automatic action |
| HomeServer down | not detected here | actuators keep their last state |

The last row deserves attention. Decide per load what should happen without a
HomeServer, and set that in the actuator or the device itself. A heat pump keeps
the last setpoint it received, so stay within limits that are acceptable for a
longer period.
