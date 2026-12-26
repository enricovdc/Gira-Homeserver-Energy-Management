# Adding a module

Write a module only for what standard blocks cannot do: network access, parsing,
lists of values, or totals that survive a restart. Everything else belongs on a
worksheet, where it can be seen and changed without Python.

## Rules

1. **Publish figures, decide nothing.** An `if` that determines what a device
   does belongs on a worksheet.
2. **Publish a heartbeat** that toggles on every success and stops on failure.
   State the interval, so the watchdog can be set to more than two of them.
3. **Describe what the outputs do on failure.** 20501 sets prices to 0, because
   old prices would steer loads to the wrong hours. 20502 holds its last
   values, because 0 A would look like a completely free connection. An answer
   without usable figures is a failure too, not a zero.
4. **Never block the logic engine.** Network work runs in its own thread with a
   timeout. Results return through `run_in_context`.
5. **Use English names,** and start each label with its identifier:
   `PriceNow - all in price this block`.
6. **No `|` or `"` in names and labels.** They corrupt the `.hsl` file.
7. **Ship tests** that run without a HomeServer.

## A new measurement source

Publish these outputs and the worksheets work unchanged:

| Output | Unit | Required |
|---|---|---|
| `PowerTotal` | W, negative is export | yes |
| `CurrentL1`, `CurrentL2`, `CurrentL3` | A | yes |
| `Heartbeat` | 0/1 | yes |
| `ReactivePower` | var | large connections |

## Checking the generated file

Record 5000 is the first line. With generator 0.1.251111 the number of fields is
inputs + outputs + 8:

```
awk -F'|' 'NR==1{print NF}' 20501_price_curve.hsl
```

| Module | Fields |
|---|---|
| 20501 | 29 |
| 20502 | 22 |
| 20503 | 21 |

The configuration keys are `stores` and `timers`, plural.

## Changing the drawings

The drawings are generated. Edit `tools/draw_worksheets.py`, then run:

```
python3 tools/draw_worksheets.py
python3 tools/draw_diagrams.py
python3 tools/check_logic.py
```

The first command fails when a wire crosses a block or two wires lie on top of
each other.
