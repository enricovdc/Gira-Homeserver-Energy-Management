#!/usr/bin/env python3
"""Draws docs/worksheets/*.svg. Run from the repository root."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gle import Block as B, Sheet

OUT = pathlib.Path(__file__).parent.parent / "docs" / "worksheets"
G = ["A1", "A2 neg", "A3 (sbc)", "A4 neg (sbc)"]          # comparators and gates


def cmp(k, c, name, op, a, b):
    n = {"<=": ("Less or equal", 9023), ">=": ("Greater or equal", 9021), "<": ("Less", 9022), ">": ("Greater", 9020)}[op]
    return B(k, c, name, f"{n[0]} [{n[1]}]", [("E1", a), ("E2", b)], G)


def gate(k, c, name, *src):
    n, i = (2, 9002) if len(src) == 2 else (4, 9003)
    src = list(src) + [None] * (n - len(src))
    return B(k, c, name, f"AND, {n} in [{i}]", [(f"E{j+1}", s) for j, s in enumerate(src)], G)


def two(k, c, name, kind, a, b): return B(k, c, name, kind, [("E1", a), ("E2", b)], ["A1"])
def add(k, c, n, a, b): return two(k, c, n, "Addition [9035]", a, b)
def sub(k, c, n, a, b): return two(k, c, n, "Subtraction [9036]", a, b)
def mul(k, c, n, a, b): return two(k, c, n, "Multiplication [9037]", a, b)
def mx(k, c, n, a, b): return two(k, c, n, "Maximum, comparing [9055]", a, b)
def mn(k, c, n, a, b): return two(k, c, n, "Minimum, comparing [9053]", a, b)
def delay(k, c, n, on, off, s): return B(k, c, n, "On and off delay [9017]", [("E1 on, s", on), ("E2 off, s", off), ("E3 signal", s)], ["A1", "A2 neg"])
def dog(k, c, n, sec, s): return B(k, c, n, "Watchdog [9031]", [("E1 cycle, s", sec), ("E2 on", 1), ("E3 reset", s)], ["A1 lost", "A2 alive"])
def osc(k, c, n, cyc, s): return B(k, c, n, "Oscillator [9029]", [("E1 pulse, s", 1), ("E2 cycle, s", cyc), ("E3 on", s)], ["A1", "A2 falling"])
def inp(names, name="Input box"): return B("in", 0, name, "", [], names, "in")
def con(c, pairs, k="con", name="Connector out"): return B(k, c, name, "", pairs, [], "con")
def outb(c, pairs, k="out", name="Output box"): return B(k, c, name, "", pairs, [], "out")


def price(suffix, block, ahead):
    return [
        B("m", 0, f"PriceCurve{suffix}", "Day ahead price curve [20501]",
          [("Trigger", None), ("SourceUrl", None), ("IntervalParam", None), ("BlockMinutes", block), ("Surcharge", 0.12),
           ("Vat", 21), ("LookAhead", ahead), ("PctCheap", 25), ("PctExpensive", 75)],
          ["PriceNow", "ThrCheap", "ThrExpensive", "MaxAhead", "MinAhead", "AvgPrice", "Rank", "BlocksKnown",
           "StepMinutes", "DataAge", "Heartbeat", "Status"]),
        cmp("ch", 1, "Cheap", "<=", "m.PriceNow", "m.ThrCheap"),
        cmp("ex", 1, "Expensive", ">=", "m.PriceNow", "m.ThrExpensive"),
        cmp("ah", 1, "ExpensiveAhead", ">=", "m.MaxAhead", "m.ThrExpensive"),
        sub("sd", 1, "Spread", "m.ThrExpensive", "m.ThrCheap"),
        dog("wd", 1, "PriceAlive", 9000, "m.Heartbeat"),
        cmp("sp", 2, "HasSpread", ">", "sd.A1", 0.03),
        gate("co", 3, "CheapOk", "ch.A3 (sbc)", "sp.A3 (sbc)", "wd.A2 alive"),
        gate("pr", 3, "Preload", "ch.A3 (sbc)", "ah.A3 (sbc)", "sp.A3 (sbc)", "wd.A2 alive"),
        gate("eo", 3, "ExpensiveOk", "ex.A3 (sbc)", "sp.A3 (sbc)", "wd.A2 alive"),
        add("a", 4, "OnePlusPreload", 1, "pr.A3 (sbc)"),
        sub("s", 4, "CheapMinusExpensive", "co.A3 (sbc)", "eo.A3 (sbc)"),
        add("l", 5, "LevelRaw", "a.A1", "s.A1"),
        delay("st", 6, "Settle", 1, 1, "l.A1"),
        con(7, [(f"CON_PriceLevel{suffix}", "st.A1"), (f"CON_PriceNow{suffix}", "m.PriceNow"),
                (f"CON_PriceAlive{suffix}", "wd.A2 alive")]),
    ]


SHEETS = {
 "1-price-level-slow": Sheet("Worksheet 1 - Price level slow", "60 minute control blocks, for heat pumps and other thermal loads. Result 0 to 3, or 1 without usable prices.", price("Slow", 60, 6), 184),
 "2-price-level-fast": Sheet("Worksheet 2 - Price level fast", "15 minute control blocks, for loads that may switch often. Same logic as worksheet 1.", price("Fast", 15, 3), 184),
 "3-grid-budget": Sheet("Worksheet 3 - Grid budget", "Amperes left on the most loaded phase. Limit (22) is an example for a 3x25 A connection.", [
    B("m", 0, "P1Meter", "P1 live meter [20502]", [("Trigger", None), ("Url", None), ("PollSeconds", 2), ("NominalVoltage", 230)],
      ["CurrentL1", "CurrentL2", "CurrentL3", "PowerL1", "PowerL2", "PowerL3", "PowerTotal", "MonthlyPeak", "Heartbeat", "Status"]),
    mx("a", 1, "MaxL1L2", "m.CurrentL1", "m.CurrentL2"), dog("wd", 1, "GridAlive", 30, "m.Heartbeat"),
    mx("w", 2, "WorstPhase", "a.A1", "m.CurrentL3"), sub("h", 3, "Headroom", 22, "w.A1"),
    con(4, [("CON_Headroom", "h.A1"), ("CON_WorstPhase", "w.A1"), ("CON_PowerTotal", "m.PowerTotal"), ("CON_GridAlive", "wd.A2 alive"), ("CON_GridLost", "wd.A1 lost")])]),
 "4-shed-level": Sheet("Worksheet 4 - Shed level", "One step up per 10 s while over the limit, one step down per 180 s while there is room. Set 6.0 to at least 2.0 plus the largest single load you shed.", [
    inp(["CON_Headroom", "CON_GridAlive", "CON_GridLost"]),
    cmp("ov", 1, "OverLimit", "<", "in.CON_Headroom", 2.0), cmp("sp", 1, "SpareCapacity", ">", "in.CON_Headroom", 6.0),
    delay("oh", 2, "OverHeld", 10, 0, "ov.A3 (sbc)"), cmp("bm", 2, "BelowMax", "<", "c.Count", 4),
    cmp("am", 2, "AboveMin", ">", "c.Count", 0), delay("sh", 2, "SpareHeld", 180, 0, "sp.A3 (sbc)"),
    gate("mr", 3, "MayRaise", "oh.A1", "bm.A3 (sbc)", "in.CON_GridAlive"), gate("ml", 3, "MayLower", "sh.A1", "am.A3 (sbc)", "in.CON_GridAlive"),
    osc("ro", 4, "RaisePulse", 10, "mr.A3 (sbc)"), osc("lo", 4, "LowerPulse", 180, "ml.A3 (sbc)"),
    B("c", 5, "ShedCounter", "Counter [9028]", [("E1 +1", "ro.A1"), ("E2 -1", "lo.A1"), ("E3 reset", "in.CON_GridLost"), ("E4 on", 1)], ["Count"]),
    con(6, [("CON_ShedLevel", "c.Count")])]),
 "5-heat-pump-offset": Sheet("Worksheet 5 - Heat pump offset", "+2 K when cheap, +5 K when an expensive block follows, -3 K when expensive. Lowering needs all comfort checks, raising needs a free connection.", [
    inp(["CON_PriceLevelSlow", "CON_LoadLevel", "HP_DhwTemp", "HP_BufferTemp", "HP_OutdoorTemp"]),
    cmp("p", 1, "IsPreload", ">=", "in.CON_PriceLevelSlow", 3), cmp("c", 1, "IsCheap", ">=", "in.CON_PriceLevelSlow", 2),
    cmp("n", 1, "NotShed", "<", "in.CON_LoadLevel", 4), cmp("e", 1, "IsExpensive", "<", "in.CON_PriceLevelSlow", 1),
    cmp("d", 1, "DhwOk", ">=", "in.HP_DhwTemp", 42.0), cmp("b", 1, "BufferOk", ">=", "in.HP_BufferTemp", 28.0), cmp("o", 1, "OutdoorOk", ">=", "in.HP_OutdoorTemp", -5.0),
    gate("gp", 2, "MayPreload", "p.A3 (sbc)", "n.A3 (sbc)"), gate("gc", 2, "MayRaise", "c.A3 (sbc)", "n.A3 (sbc)"),
    gate("gl", 2, "MayLower", "e.A3 (sbc)", "d.A3 (sbc)", "b.A3 (sbc)", "o.A3 (sbc)"),
    mul("mp", 3, "PreloadStep", "gp.A3 (sbc)", 3.0), mul("mc", 3, "CheapStep", "gc.A3 (sbc)", 2.0), mul("ml", 3, "ExpensiveStep", "gl.A3 (sbc)", 3.0),
    add("r", 4, "Raise", "mp.A1", "mc.A1"), sub("of", 5, "Offset", "r.A1", "ml.A1"),
    con(6, [("CON_HpOffset", "of.A1"), ("CON_HpPreload", "gp.A3 (sbc)")])]),
 "6-heat-pump-setpoint": Sheet("Worksheet 6 - Heat pump setpoint", "The offset is added to the comfort setpoint and clamped. Keep this sheet deactivated until the offset has been logged for a while.", [
    inp(["HP_BaseSetpointDhw", "CON_HpOffset", "CON_HpPreload", "HP_CompressorPower"]),
    add("a", 1, "BasePlusOffset", "in.HP_BaseSetpointDhw", "in.CON_HpOffset"), cmp("i", 1, "PumpIdle", "<", "in.HP_CompressorPower", 300),
    mx("lo", 2, "LowerLimit", "a.A1", 45.0), gate("g", 2, "PreloadButIdle", "in.CON_HpPreload", "i.A3 (sbc)"),
    mn("hi", 3, "UpperLimit", "lo.A1", 55.0), delay("nr", 3, "NoResponse", 1200, 0, "g.A3 (sbc)"),
    outb(4, [("HP_DhwSetpoint", "hi.A1"), ("GA_HpNoResponse", "nr.A1")])]),
 "7-switchable-consumers": Sheet("Worksheet 7 - Switchable consumers", "The template, drawn twice: price check, load check and one AND. The pool only belongs here when it is heated with electricity.", [
    inp(["GA_Daylight", "GA_Presence", "FTN_Wish", "CON_PriceLevelFast", "CON_LoadLevel", "POOL_HeatWish", "POOL_CoverClosed"]),
    gate("v", 1, "FountainVisible", "in.GA_Daylight", "in.GA_Presence"),
    cmp("fp", 1, "FountainPriceOk", ">=", "in.CON_PriceLevelFast", 0), cmp("fl", 1, "FountainNotShed", "<", "in.CON_LoadLevel", 1),
    cmp("pp", 1, "PoolPriceOk", ">=", "in.CON_PriceLevelFast", 2), cmp("pl", 1, "PoolNotShed", "<", "in.CON_LoadLevel", 3),
    gate("fr", 2, "FountainRun", "in.FTN_Wish", "fp.A3 (sbc)", "fl.A3 (sbc)", "v.A3 (sbc)"),
    gate("pr", 2, "PoolRun", "in.POOL_HeatWish", "pp.A3 (sbc)", "pl.A3 (sbc)", "in.POOL_CoverClosed"),
    outb(3, [("FTN_PumpSwitch", "fr.A3 (sbc)"), ("POOL_HeatSwitch", "pr.A3 (sbc)")])]),
 "8-measurement": Sheet("Worksheet 8 - Measurement", "Runs from day one. One cost meter per load, plus one for everything that is not metered yet.", [
    inp(["CON_PowerTotal", "CON_GridAlive", "HP_CompressorPower", "FTN_Power", "CON_PriceNowSlow", "CON_PriceNowFast", "GA_MonthReset"]),
    mul("g", 1, "PowerIfAlive", "in.CON_PowerTotal", "in.CON_GridAlive"),
    sub("a", 2, "MinusHeatPump", "g.A1", "in.HP_CompressorPower"), sub("b", 3, "MinusFountains", "a.A1", "in.FTN_Power"),
    *[B(k, 4, n, "Energy and cost meter [20503]", [("Power", p), ("Price", pr), ("FlatPrice", pr), ("Reset", "in.GA_MonthReset")],
        ["EnergyKwh", "CostEur", "WeightedPrice", "FlatAvgPrice", "Ratio", "SavingEur", "Days", "Heartbeat", "Status"]) for k, n, p, pr in
      [("h", "CostHeatPump", "in.HP_CompressorPower", "in.CON_PriceNowSlow"), ("t", "CostHouse", "g.A1", "in.CON_PriceNowFast"), ("r", "CostRemainder", "b.A1", "in.CON_PriceNowFast")]],
    outb(5, [("GA_HeatPumpRatio", "h.Ratio"), ("GA_HeatPumpSaving", "h.SavingEur"), ("GA_HouseKwh", "t.EnergyKwh"), ("GA_HouseRatio", "t.Ratio"), ("GA_RemainderKwh", "r.EnergyKwh"), ("GA_RemainderCost", "r.CostEur")])], 178),
 "9-load-level": Sheet("Worksheet 9 - Load level", "Large connections only: adds the billed quarter hour peak. On a small connection, use CON_ShedLevel as CON_LoadLevel.", [
    inp(["GRD_PowerSite", "CON_GridAlive", "CON_ShedLevel"]),
    B("m", 1, "DemandBudget", "Demand period budget [20504]", [("Power", "in.GRD_PowerSite"), ("PeriodMinutes", 15), ("TargetKw", 40), ("MarginKw", 5), ("ResetMonth", None)],
      ["AverageKw", "ProjectedKw", "AllowedKw", "EnergyKwh", "RemainingS", "PeakLevel", "MonthPeakKw", "Heartbeat", "Status"]),
    mul("v", 2, "PeakLevelIfAlive", "m.PeakLevel", "in.CON_GridAlive"), mx("l", 3, "LoadLevel", "v.A1", "in.CON_ShedLevel"),
    con(4, [("CON_LoadLevel", "l.A1"), ("CON_AllowedKw", "m.AllowedKw"), ("CON_MonthPeakKw", "m.MonthPeakKw")])], 184),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); bad = 0
    for name, s in SHEETS.items():
        e = s.check(); bad += len(e)
        print(f"{name:26} {s.width:5g} x {s.height:4g}  crossings {s.crossings:3}  problems {len(e)}", *e[:4])
        (OUT / f"{name}.svg").write_text(s.svg(), encoding="utf-8")
    sys.exit(bool(bad))
