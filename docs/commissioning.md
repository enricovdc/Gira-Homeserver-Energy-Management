# Commissioning

Build in this order. Each phase answers a question the next one depends on.

## Phase 1: Measure

**Build:** worksheets 1, 3 and 8. Nothing is steered yet. Add worksheet 2 when a
load needs quarter hour blocks, and worksheet 4 only when the worst phase
turns out to come close to the fuse. In worksheet 8, use `CON_PriceNowSlow`
everywhere as long as worksheet 2 does not exist. Without worksheet 4,
set `CON_LoadLevel` to a fixed 0 on the sheets that ask for it.
**Duration:** at least two weeks, including cold days if a heat pump is involved.

Log `CON_PriceLevelSlow`, `CON_WorstPhase`, the power of every
metered load, and the tank and buffer temperatures. Then answer:

| Question | Sets |
|---|---|
| What runs at 03:00 when everyone is asleep? | what to look for in phase 2 |
| How high does the worst phase get? | whether you need step 4 at all |
| What is the largest single load per phase? | the release threshold in worksheet 4 |
| How long does the buffer last after the compressor stops? | `LookAhead` |
| What does the COP lose at a 5 K higher temperature? | whether preloading pays |

Calculate what steering can bring before you build the rest:

```
saving per year = kWh you can shift x price difference x share settled per block
```

If that is a few tens of euros, stop after phase 2. Also check whether the heat
pump, its gateway or the charger already has price control of its own. Then use
that and leave the matching worksheet out.

Write down the `Ratio` per load. This is your baseline, and it is usually close
to 1.00.

## Phase 2: Remove

Look for loads that run all the time: circulation pumps, fountains, ventilation
at a high setting, a hot tub without a good cover, old equipment. Move a meter from group to
group, a week at a time, and watch the remainder shrink.

An average is not a base load. A house that uses 1,200 kWh in a summer month
averages 1.7 kW, but part of that is cooking, cooling and hot water. The reading
at 03:00 is the better clue.

## Phase 3: Fountains and other harmless loads

Activate worksheet 7 for a load where a mistake does no damage. Check these cases:

- switch the wish off by hand: it stays off the next morning
- leave the wish on overnight: it comes back by itself
- unplug the meter: `CON_ShedLevel` goes to 0 within a minute
- restart the HomeServer while the load should be off: it stays off
- block internet access and restart: `CON_PriceLevelSlow` goes to or stays at 1
  once the stored prices have run out

## Phase 4: Preload the heat pump

First run worksheet 5 for a week and only log `CON_HpOffset`. Then activate
worksheet 6 with `ExpensiveStep` set to 0, so the pump loads up but is never
held back.

Preloading pays when the price difference is larger than the loss:

```
price in the expensive block / price now   >   COP now / COP at the higher setpoint
```

If the COP drops from 4.0 to 3.5, the expensive block must cost more than
1.14 times the current price. Heat lost from the tank comes on top.

## Phase 5: Hold back in expensive blocks

Set `ExpensiveStep` to 3 only after preloading has proved itself over a heating season.
Holding back without preloading mostly moves the same consumption to a later moment.

## Did it work?

Compare `Ratio` per load with the baseline from phase 1.

| Ratio | Meaning |
|---|---|
| clearly below the baseline | the load moved to cheaper blocks |
| about the same | no effect: check whether the load responds at all |
| above the baseline | the load catches up in expensive blocks |

Judge each load on its own meter. In the house total, everything you do not
steer hides the effect. Also check total kWh: a better ratio with much higher
consumption is not a saving.
