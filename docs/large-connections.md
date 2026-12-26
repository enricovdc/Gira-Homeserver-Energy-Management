# Large connections

For sites billed on their highest quarter hour average, and often on reactive
energy too. The price and measurement worksheets stay the same.

> Modules 20504 and 20505 are planned. This page describes the intended design.

## A different problem from the fuse

| | Fuse, worksheet 4 | Billed peak, worksheet 9 |
|---|---|---|
| Watches | current on the worst phase | average power of the whole site |
| Time scale | seconds | one quarter hour |
| Short burst | counts at once | allowed, if the average stays below the target |
| Cost of a miss | outage | a higher bill for that month |

Rates and rules differ per grid operator and tariff category. Check your invoice.

## Measuring

Module 20505 reads one power analyser over Modbus TCP. With several transformers,
use one copy per transformer and add up the active power as `GRD_PowerSite`:
the peak is billed at the connection point.

Meters on the low voltage side do not see the transformer losses, so the sum reads lower
than the invoice when billing is on the medium voltage side. Compare it with an invoice before
choosing a target.

Also guard each transformer on its own current. The site total says nothing
about one overloaded transformer. Feed each of those shed levels only to the loads on that
transformer.

Worksheet 9 uses `CON_GridAlive` from worksheet 3. A site without a P1 meter does
not have that sheet: put a watchdog on the heartbeat of every 20505 copy and
combine them with an AND.

## Open design point in 20504

The draft calculates its level from a projection: energy used so far, plus the
current power until the end of the period. Early in the quarter hour a short
burst therefore looks like a full quarter hour at that power, and loads are shed
that could have kept running.

It has to weigh `AllowedKw`, the power still permitted in this period, against
the power that remains when everything sheddable is off. As long as that remainder
fits, shedding can wait. This has to be settled before the module is published.

## Reactive power

This part only measures and reports. Correction is the job of a capacitor bank
or an active filter.

- Log active and reactive power per transformer, including nights and weekends.
- Watch for capacitive reactive power at low load. It can point to a correction that
  is too large or does not switch off.

## What to find on the invoice

1. The measured peak per month and the rate per kW
2. The contracted capacity, compared with the measured peak
3. Reactive energy: quantity and rate
4. The tariff category

If the measured peak stays well below the contracted capacity all year, lowering
the contract may be worth more than shaving the peak. Check first whether you
could get that capacity back later.
