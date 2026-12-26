# Energy management on the Gira HomeServer

This repository explains how to turn three small logic modules and the standard
blocks in Experte into one energy management system: it shifts loads to cheap
hours, keeps the connection within its limit and shows whether that worked.

There is no module code here. The modules have their own repositories, listed
[below](#modules). Start with this page.

![System overview](docs/diagrams/system-overview.svg)

> **Status:** design and drawings. The modules pass their offline tests and the
> worksheet logic is checked in a simulation (`tools/check_logic.py`). The
> complete system has not been reported running on a real HomeServer yet.
> Follow the [commissioning order](docs/commissioning.md) and measure first.

## Start here

![The five steps](docs/diagrams/five-steps.svg)

| Your situation | Start with |
|---|---|
| You do not know where the energy goes | Step 1, [measure](docs/commissioning.md#phase-1-measure) |
| Something runs all night and nobody knows why | Step 2, no logic needed |
| You have a dynamic contract, settled per hour or quarter hour | Step 3, [price level](docs/worksheets.md#1-and-2-price-level) |
| You have a fixed price | Skip step 3, shifting earns nothing |
| You are adding a charger or heat pump to a small connection | Step 4, [shed level](docs/worksheets.md#4-shed-level) |
| You are billed for your highest quarter hour | [Large connections](docs/large-connections.md) |

**Ask your supplier one question before step 3:** is my variable volume settled
per block against the day ahead price, or against a monthly average? With an
average, price control saves nothing.

## What to expect

One kilowatt that runs all year uses 8,760 kWh. At 0.25 euro per kWh that is
about 2,200 euro. Finding such a load in step 2 is worth far more than
anything the logic does.

Use the price of your last kilowatt hour, not the average on your bill: energy
tax has bands, and fixed costs do not change with consumption.

Price control on a domestic heat pump is modest. Shifting 200 kWh in a winter
month at a 6 cent price difference saves 12 euro, before the extra losses of
storing heat at a higher temperature. Replace these example figures with your
own measurements.

## How it works

Two numbers drive every load:

| Number | Range | Meaning | Changes |
|---|---|---|---|
| `PriceLevel` | 0 to 3 | how attractive this price block is | per block |
| `LoadLevel` | 0 to 4 | how full the connection is | within seconds |

Each load compares them with two constants of its own: a price threshold and a
shed priority. `LoadLevel` always wins. Adding a load means copying three
blocks and choosing two constants; the rest stays untouched.

## Modules

| LBS | Module | What it does | Status |
|---|---|---|---|
| 20501 | [Day ahead price curve](https://github.com/enricovdc/Gira-HomeServer-Day-ahead-price-curve) | fetches prices, publishes thresholds and look ahead | published |
| 20502 | [P1 live meter](https://github.com/enricovdc/Gira-HomeServer-HomeWizard-P1) | reads a HomeWizard P1 meter, current per phase | published |
| 20503 | [Energy and cost meter](https://github.com/enricovdc/Gira-Homeserver-Energy-cost-meter) | shows whether a load ran in cheap blocks | published |
| 20504 | Demand period budget | guards the billed quarter hour peak | planned |
| 20505 | Modbus TCP energy meter | measurement source for large connections | planned |

## Documentation

1. [Worksheets](docs/worksheets.md): all nine drawings, with the settings and the reason behind them
2. [Commissioning](docs/commissioning.md): what to build when, and what to measure
3. [Signals](docs/signals.md): names, sources and users of every signal
4. [Large connections](docs/large-connections.md): quarter hour peak and reactive power
5. [Adding a module](docs/module-contract.md): the rules a new module follows

## Licence

No licence has been chosen yet. The Gira HSL SDK, its generator and its
stylesheet belong to Gira and are not part of this repository.
