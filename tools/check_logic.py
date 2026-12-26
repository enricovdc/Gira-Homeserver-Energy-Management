#!/usr/bin/env python3
"""Checks the worksheet logic. Run: python3 tools/check_logic.py"""
import math
from logic import price_level, price_levels, run_shed, Shed

# price level
assert price_level(.18, .20, .30, .35) == 3      # cheap, expensive block ahead
assert price_level(.18, .20, .30, .25) == 2      # cheap
assert price_level(.25, .20, .30, .35) == 1      # normal
assert price_level(.32, .20, .30, .35) == 0      # expensive
assert price_level(.25, .25, .25, .25) == 1      # flat day
assert price_level(.249, .249, .251, .252) == 1  # nearly flat day: not worth shifting
assert price_level(0, 0, 0, 0) == 1              # module has no valid data: all outputs 0
assert price_level(.18, .20, .30, .35, alive=False) == 1

# shed level: rises until the overload is gone, holds in the dead band, returns to 0
base = lambda t: 15 if 60 <= t < 600 else 5
r = run_shed(base, [(1, 2), (2, 4), (3, 4)], 1500)
assert r[59][1] == 0 and max(l for _, l in r) == 2 and r[-1][1] == 0
assert all(l == 2 for _, l in r[100:600])
# a constant overload reaches 4 and stays there
assert run_shed(lambda t: 30, [], 100)[-1][1] == 4
# losing the meter resets
c = Shed(); [c.step(30) for _ in range(30)]; assert c.level == 3 and c.step(30, alive=False) == 0


def changes(spare):
    x = [l for _, l in run_shed(lambda t: 14, [(1, 10)], 3600, spare=spare)]
    return sum(a != b for a, b in zip(x, x[1:]))


hunting, calm = changes(6), changes(12)
assert hunting > 10 and calm == 1                # 6 A is too small for a 10 A load

# cost meter reference: a perfectly flat load must score exactly 1.00
price = [.25 + .06 * math.sin(i / 24 * 6.283) + .0006 * i for i in range(24 * 15)]
n = 24 * 14
weighted = sum(price[:n]) / n
avg_ahead = sum(sum(price[i:i + 24]) / 24 for i in range(n)) / n
assert abs(weighted / weighted - 1) < 1e-12 and abs(weighted / avg_ahead - 1) > .01
print(f"all checks passed. 10 A load, one hour: {hunting} level changes at 6 A, {calm} at 12 A. "
      f"Flat load, rising prices: ratio 1.000 with PriceNow, {weighted/avg_ahead:.3f} with AvgPrice as reference")
