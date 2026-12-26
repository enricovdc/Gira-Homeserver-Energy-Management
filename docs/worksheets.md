# Worksheets

Nine worksheets, joined by connectors. The drawings follow the look of the
graphical logic editor (GLE):

- green pins are inputs, red pins are outputs, a dot marks a branch
- a yellow field is a fixed value set on the pin
- `A3 (sbc)` is the send by change output
- the number in brackets is the block number in Experte
- an unconnected input of an AND keeps its default value of 1

Pin order and behaviour of the comparators, AND, delay, watchdog, oscillator
and counter follow Gira's
[description of the logic functions](https://partner.gira.de/service/faq/files/4_1082200076.pdf).
That document is old and does not cover the arithmetic, minimum and maximum
blocks. **Press F1 on each block in your own Experte version before you wire it.**

## Rules that prevent most mistakes

**Use `A3 (sbc)` in front of a delay.** `A1` sends on every telegram. The meter
delivers one every two seconds, and each telegram restarts a running delay. A
10 second delay behind `A1` would never finish.

**Switch loads with an AND, not with block 9008.** Block 9008 only holds back
telegrams. It does not send a 0 when it closes, so a running pump keeps
running, and it does not send the old value when it opens again. An AND does
both.

**Give a watchdog more than two heartbeats.** The heartbeat alternates between
0 and 1 and only the 1 restarts block 9031. With 60 minute blocks, a restart
comes every two hours. Hence 9000 seconds. Use the same value for 15 minute blocks: a
source that turns out to be hourly makes the module fall back to 60 minute
blocks, and 2700 seconds would then report a failure most of the time.

**Test block 9017 with a value other than 0 and 1.** Gira's description calls
its output a 1 bit value, but also says the input value passes unchanged.
Worksheets 1 and 2 send a level from 0 to 3 through it. Put a 3 on the input
and check that a 3 comes out. If not, leave `Settle` out and connect `LevelRaw`
directly. Never put a temperature through a delay you have not tested.

**Check every AND after a restart.** Inputs of an AND start at 1 and
`A3 (sbc)` does not send at a restart. An input that should be 0 can therefore
stay 1 until its source changes. Restart the HomeServer while the condition is
false and check that the load stays off.

## 1 and 2: Price level

![Worksheet 1](worksheets/1-price-level-slow.svg)

`PriceLevel = 1 + CheapOk + Preload - ExpensiveOk`

| Level | Meaning |
|---|---|
| 0 | expensive: hold back |
| 1 | normal, or no usable prices: do nothing |
| 2 | cheap: run freely |
| 3 | cheap, with an expensive block within the look ahead: load up |

![Price level over one day](diagrams/price-level-day.svg)

**Why `HasSpread`.** Without valid data, module 20501 sets all prices to 0. A
comparator would read that as very cheap. `HasSpread` requires the expensive
threshold to be at least 3 cents above the cheap one, so zeros and nearly flat
days both give level 1 immediately. Shifting a load for less than its extra
losses costs money; set the 0.03 to your own break-even. The watchdog covers the other case, a module that has
stopped and leaves its last values standing.

**Why `Settle`.** The comparators do not switch at the same instant. A one
second delay passes on only the final result.

**Why two copies.** A quarter hour is too short for a compressor, an hour is
coarse for a pump. [Worksheet 2](worksheets/2-price-level-fast.svg) is
identical, with 15 minute blocks and 3 hours of look ahead. Check the output
`StepMinutes` first: at 60 the source is hourly and this copy adds nothing.
Skip worksheet 2 when no load uses it.

Set `Surcharge` to your own energy tax plus supplier fee, excluding VAT. The
0.12 in the drawing is only an example. Energy tax has bands: use the rate of
the band in which your last kilowatt hour of the year falls.

## 3: Grid budget

![Worksheet 3](worksheets/3-grid-budget.svg)

The most loaded phase decides, never the total: 20 A on one phase can be too
much while the other two are idle. Set the limit a few amperes below the fuse.

With solar panels, note that 20502 publishes current without direction. High
export then looks like a high load, and shedding would make it worse. In that
case, only shed while the phase power is positive.

## 4: Shed level

![Worksheet 4](worksheets/4-shed-level.svg)

![Shed level behaviour](diagrams/shed-level.svg)

- **Up:** after 10 seconds over the limit, then one step every 10 seconds.
- **Down:** after 180 seconds with enough room, then one step every 180 seconds.
- **`BelowMax` and `AboveMin`** stop the counter at 4 and 0. Limiting the value
  after the counter would let it run on unseen.
- **Meter lost:** the level returns to 0 and nothing is shed. The fuse still
  protects the installation.

**Choose the release threshold with care.** It must be at least the shed
threshold plus your largest single load on one phase. In the simulation, a 10 A
load with a 6 A release threshold makes the level change 37 times in an hour. At 12 A
it changes once.

This logic avoids overload and nuisance trips. It is not a safety device and
does not replace correct fuses and cable sizes.

## 5: Heat pump offset

![Worksheet 5](worksheets/5-heat-pump-offset.svg)

The logic only produces an offset on the setpoint that comfort control already
chose. Turn it off and the comfort setpoint is back, with nothing left behind.

| Situation | Offset |
|---|---|
| Cheap, expensive block follows | +5 K |
| Cheap | +2 K |
| Expensive, and all comfort checks pass | -3 K |
| `LoadLevel` 4 | raising is withdrawn |

The steps and temperatures are starting values. Take yours from the
measurements in phase 1. Note that `LoadLevel` 4 only withdraws the raise; it
does not stop a running compressor.

## 6: Heat pump setpoint

![Worksheet 6](worksheets/6-heat-pump-setpoint.svg)

**Find out who writes the setpoint before you activate this sheet.** A remote
monitoring gateway or the machine's own dynamic control may write the same
value. Two writers give a setpoint that nobody can explain.

The clamp is the last block before the output, so nothing can change the value
after it. An intermediate value during a level change stays within the limits.

`NoResponse` reports a preload during which the compressor stays idle for
20 minutes. That can be normal when the tank is already warm. If it happens
every time, the machine is ignoring the setpoint.

Example for an Ecoforest ecoGEO, from the manufacturer's Modbus document for
the domestic models:

| Function | Register |
|---|---|
| Hot water setpoint, demand | 134, 5222 |
| Heating group DG1 setpoint, demand | 135, 5224 |
| Electrical power | 5082 |

- Analog values are written times ten: 350 is 35.0 degrees.
- Writing requires BMS remote control to be enabled in the installer menu.
- A setpoint without a demand does nothing, and a demand without a setpoint does
  nothing. The demand stays with your comfort control.
- Do not use the on/off command to hold the machine back. Lower the setpoint.
- Legionella protection and frost protection stay with the heat pump. Keep the
  lower limit in line with its settings.

## 7: Switchable consumers

![Worksheet 7](worksheets/7-switchable-consumers.svg)

The template is a price check, a load check and one AND.

| Load | Price threshold | Shed priority | Extra condition |
|---|---|---|---|
| Fountains | 0, always | 1 | daylight and somebody home |
| Charger | 2 | 2 | see below |
| Pool heating, electric | 2 | 3 | cover closed |
| Heat pump | worksheet 5 | 4 | |

A pool heated with gas does not belong on this sheet. The electricity price says
nothing about its cost; a cover, a lower temperature or another heat source does.

A load with priority 2 stops as soon as `LoadLevel` reaches 2. The wish itself
is never changed: a fountain switched off by hand stays off in the morning, and
one that was on comes back.

**Check that a load gets enough hours.** A price threshold of 2 leaves about a
quarter of the day. If a pool does not reach its temperature, lower the
threshold.

**Regulate a charger instead of switching it:**

```
ChargeCurrent = CON_Headroom + current drawn by the charger
below 6 A: pause       above the charger's maximum: use the maximum
```

Do not raise values below 6 A to 6 A, because the car would then keep charging on a full
connection. Leave a charger that regulates itself this way out of the shed level.

## 8: Measurement

![Worksheet 8](worksheets/8-measurement.svg)

Build this sheet first. `CostRemainder` measures everything that has no meter
of its own yet. Each meter you add makes it smaller, until you know what is left.

**Connect `PriceNow` to both `Price` and `FlatPrice`.** The module averages
`FlatPrice` over time, and the average of the actual prices is exactly what a
flat load would have paid. `AvgPrice` looks 24 hours ahead. In a simulation with
rising prices, a perfectly flat load then scored 0.981 instead of 1.000: a
saving that does not exist.

**Why `PowerIfAlive`.** The P1 module holds its last value when the meter is
lost. Without this block, the cost meter would keep counting that value for as
long as the outage lasts. Do the same for every other meter that has a
watchdog.

From version 1.1, module 20503 counts nothing while there is no price. In
version 1.0 that energy was counted as free.

## 9: Load level

![Worksheet 9](worksheets/9-load-level.svg)

Only for [large connections](large-connections.md), and only once module 20504
is available. On a small connection, use `CON_ShedLevel` wherever a sheet asks
for `CON_LoadLevel`.
