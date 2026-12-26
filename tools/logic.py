"""The worksheet logic as plain functions, so it can be checked and plotted."""


def percentile(v, p):
    o = sorted(v); x = (len(o) - 1) * p / 100; i = int(x); j = min(i + 1, len(o) - 1)
    return o[i] + (o[j] - o[i]) * (x - i)


MIN_SPREAD = 0.03      # euro/kWh, the constant on HasSpread


def price_level(now, cheap, exp, max_ahead, alive=True):
    """Worksheets 1 and 2: 1 + preload + cheap - expensive."""
    ok = alive and exp - cheap > MIN_SPREAD
    c, e, a = now <= cheap and ok, now >= exp and ok, max_ahead >= exp
    return 1 + int(c and a) + int(c) - int(e)


def price_levels(prices, hours=24, ahead=6):
    out = []
    for i in range(hours):
        w = prices[i:i + 24]
        out.append(price_level(w[0], percentile(w, 25), percentile(w, 75), max(w[1:ahead + 1])))
    return out


class Shed:
    """Worksheet 4 in 1 second steps."""
    def __init__(s, limit=22.0, over=2.0, spare=6.0, up=10, down=180):
        s.limit, s.over, s.spare, s.up, s.down = limit, over, spare, up, down
        s.level = s.to = s.ts = 0

    def step(s, amps, alive=True):
        if not alive:
            s.level = s.to = s.ts = 0
            return 0
        room = s.limit - amps
        s.to = s.to + 1 if room < s.over else 0
        s.ts = s.ts + 1 if room > s.spare else 0
        if s.to and s.to % s.up == 0 and s.level < 4: s.level += 1
        if s.ts and s.ts % s.down == 0 and s.level > 0: s.level -= 1
        return s.level


def run_shed(base, loads, seconds, **kw):
    """base(t) in A, loads = [(priority, amps)]. Returns [(amps, level)]."""
    c, out, lvl = Shed(**kw), [], 0
    for t in range(seconds):
        amps = base(t) + sum(a for p, a in loads if lvl < p)
        lvl = c.step(amps); out.append((amps, lvl))
    return out
