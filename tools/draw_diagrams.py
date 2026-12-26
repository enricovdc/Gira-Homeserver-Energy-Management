#!/usr/bin/env python3
"""Draws docs/diagrams/*.svg. Run from the repository root."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from html import escape
from logic import price_levels, percentile, run_shed

OUT = pathlib.Path(__file__).parent.parent / "docs" / "diagrams"
INK, MUT, LINE = "#0f172a", "#475569", "#64748b"
C = {"blue": ("#0369a1", "#e0f2fe"), "amber": ("#b45309", "#fef3c7"), "slate": ("#334155", "#e2e8f0"), "green": ("#15803d", "#dcfce7"), "purple": ("#7e22ce", "#f3e8ff")}


class S:
    def __init__(s, w, h, title):
        s.w, s.h, s.title = w, h, title
        s.o = [f'<rect width="{w}" height="{h}" fill="#fff"/><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0L8,4L0,8z" fill="{LINE}"/></marker></defs>']
    def t(s, x, y, v, size=13, fill=INK, w=400, a="start"):
        s.o.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{w}" text-anchor="{a}" fill="{fill}">{escape(v)}</text>')
    def r(s, x, y, w, h, fill, stroke="none", rx=0, extra=""):
        s.o.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>')
    def p(s, d, stroke=LINE, w=1.6, arrow=False, dash=""):
        s.o.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}"' + (' marker-end="url(#a)"' if arrow else "") + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    def card(s, x, y, w, col, title, lines, tag=None):
        a, b = C[col]; h = 34 + 18 * len(lines) + 6
        s.r(x, y, w, h, b, a, 8); s.t(x + 14, y + 24, title, 14.5, INK, 700)
        for i, l in enumerate(lines): s.t(x + 14, y + 44 + i * 18, l, 12.5, MUT)
        if tag: s.t(x + w - 12, y + 23, tag, 11.5, a, 700, "end")
        return h
    def save(s, name):
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{escape(s.title)}" font-family="Inter,Segoe UI,Helvetica,Arial,sans-serif">' + "\n".join(s.o) + "</svg>\n", encoding="utf-8")


def overview():
    s = S(1200, 560, "System overview")
    s.t(30, 38, "Modules publish figures. The graphical logic editor decides.", 20, INK, 700)
    X = [30, 330, 630, 930]; W = 240
    for x, l in zip(X, ["MEASURE", "INTERPRET", "ONE NUMBER EACH", "ACT"]): s.t(x, 74, l, 12, MUT, 700)
    s.card(X[0], 90, W, "amber", "Day ahead prices", ["LBS 20501", "price, thresholds, look ahead"])
    s.card(X[0], 210, W, "blue", "P1 live meter", ["LBS 20502", "ampere per phase, total power"])
    s.card(X[0], 330, W, "blue", "Modbus TCP meter", ["LBS 20505", "large connections"], "planned")
    s.card(X[1], 90, W, "amber", "Price level", ["worksheets 1 and 2", "cheap, expensive, what follows"])
    s.card(X[1], 210, W, "slate", "Grid budget", ["worksheets 3 and 4", "room on the worst phase"])
    s.card(X[1], 330, W, "slate", "Demand period budget", ["LBS 20504, worksheet 9", "billed quarter hour peak"], "planned")
    s.card(X[2], 90, W, "amber", "PriceLevel 0 to 3", ["changes per price block", "nudges"])
    s.card(X[2], 270, W, "slate", "LoadLevel 0 to 4", ["changes within seconds", "commands"])
    s.card(X[3], 90, W, "green", "Heat pump", ["worksheets 5 and 6", "offset on the comfort setpoint"])
    s.card(X[3], 210, W, "green", "Switchable loads", ["worksheet 7", "pool, fountains, ..."])
    s.card(X[3], 330, W, "green", "Your next load", ["same three blocks", "two new constants"])
    m = lambda y: y + 38
    for y in (90, 210, 330): s.p(f"M{X[0]+W} {m(y)}H{X[1]-3}", arrow=True)
    s.p(f"M{X[1]+W} {m(90)}H{X[2]-3}", arrow=True)
    s.p(f"M{X[1]+W} {m(210)}H{X[2]-36}V{m(270)-10}H{X[2]-3}", arrow=True); s.p(f"M{X[1]+W} {m(330)}H{X[2]-36}V{m(270)+10}H{X[2]-3}", arrow=True)
    s.p(f"M{X[2]+W} {m(90)}H{X[3]-3}", arrow=True); s.p(f"M{X[2]+W} {m(270)}H{X[3]-22}", w=1.6)
    s.p(f"M{X[3]-40} {m(90)}V{m(330)-8}", "#b45309"); s.p(f"M{X[3]-22} {m(90)+14}V{m(330)+10}")
    for y in (210, 330): s.p(f"M{X[3]-40} {m(y)-8}H{X[3]-3}", "#b45309", arrow=True)
    for y in (90, 210, 330): s.p(f"M{X[3]-22} {m(y)+(14 if y==90 else 10)}H{X[3]-3}", arrow=True)
    s.p(f"M{X[3]+W/2} 408V436", arrow=True); s.t(X[3] + W / 2 + 10, 427, "measured power", 12, MUT)
    s.r(30, 440, 1140, 62, C["purple"][1], C["purple"][0], 8)
    s.t(46, 466, "VERIFY   Energy and cost meter, LBS 20503, worksheet 8", 14.5, INK, 700)
    s.t(46, 487, "One meter per load. Ratio below 1.00 means the load ran in cheaper blocks than a flat profile would have.", 12.5, MUT)
    s.t(30, 536, "LoadLevel outranks PriceLevel: a full connection stops a load at any price, and a cheap block never overrides that.", 13, INK, 600)
    s.save("system-overview.svg")


def steps():
    s = S(1200, 330, "The five steps")
    s.t(30, 38, "Five steps, in this order", 20, INK, 700)
    D = [("1  Measure", "blue", ["Find out where the", "energy goes, and what", "still runs at 03:00."], "meters, 20502, 20503"),
         ("2  Remove", "green", ["Switch off what runs", "for nothing. Usually", "the largest saving."], "no module needed"),
         ("3  Shift", "amber", ["Move what can wait", "to cheaper blocks."], "20501, worksheets 1 to 7"),
         ("4  Protect", "slate", ["Keep the connection", "within its limit."], "20502, worksheets 3 and 4"),
         ("5  Verify", "purple", ["Compare with the", "baseline from step 1."], "20503, worksheet 8")]
    W = [205, 265, 205, 205, 205]; x = 30
    for (n, c, l, f), w in zip(D, W):
        a, b = C[c]; big = c == "green"; y, h = (62, 214) if big else (82, 174)
        s.r(x, y, w, h, b, a, 8, 'stroke-width="2.5"' if big else ""); s.t(x + 16, y + 34, n, 19 if big else 17, INK, 700)
        for i, q in enumerate(l): s.t(x + 16, y + 66 + i * 21, q, 14, MUT)
        s.t(x + 16, y + h - 18, f, 12, a, 700)
        x += w
        if n[0] != "5": s.p(f"M{x+1} 169H{x+11}", arrow=True)
        x += 13.75
    s.t(30, 310, "Steering before measuring is the usual mistake: it optimises a load that may not matter.", 13, INK, 600)
    s.save("five-steps.svg")


def price_day():
    d = [.236, .228, .222, .220, .221, .230, .262, .312, .334, .318, .286, .262, .246, .236, .234, .246, .272, .318, .352, .346, .316, .286, .262, .246]
    lv = price_levels(d * 2); s = S(1290, 500, "Price level over one day")
    s.t(30, 36, "Price level over one example day", 20, INK, 700)
    s.t(30, 58, "All in price per hour, invented figures, axis starts at 0.18. Thresholds are recalculated every block over the coming 24 hours.", 13, MUT)
    x0, w, y0, sc = 80, 45.5, 380, 1550
    y = lambda p: y0 - (p - .18) * sc
    col = {0: "#334155", 1: "#cbd5e1", 2: "#86d19b", 3: "#15803d"}
    for v in (.20, .25, .30, .35):
        s.p(f"M{x0} {y(v)}H{x0+24*w}", "#e2e8f0", 1); s.t(x0 - 8, y(v) + 4, f"{v:.2f}", 12, MUT, 400, "end")
    for i, (p, l) in enumerate(zip(d, lv)):
        s.r(x0 + i * w + 2, y(p), w - 4, y0 - y(p), col[l])
        s.t(x0 + i * w + w / 2, y0 + 18, f"{i:02d}", 12, MUT, 400, "middle")
    s.p(f"M{x0} {y0}H{x0+24*w}", LINE, 1)
    lo, hi = percentile(d, 25), percentile(d, 75)
    for v, n in ((lo, "ThrCheap"), (hi, "ThrExpensive")):
        s.p(f"M{x0} {y(v)}H{x0+24*w}", INK, 1.3, dash="6 4"); s.t(x0 + 24 * w + 8, y(v) + 4, n, 12, INK, 700)
    for i, (p, l) in enumerate(zip(d, lv)):
        s.o.append(f'<text x="{x0+i*w+w/2:g}" y="{y(p)-6:g}" font-size="13" font-weight="700" text-anchor="middle" fill="{INK}" stroke="#fff" stroke-width="4" paint-order="stroke">{l}</text>')
    for i, (l, t) in enumerate([(3, "3  cheap, expensive block follows: load up"), (2, "2  cheap: run freely"), (1, "1  normal: do nothing"), (0, "0  expensive: hold back")]):
        xx = [80, 420, 640, 870][i]; s.r(xx, 428, 16, 16, col[l], LINE); s.t(xx + 24, 441, t, 13)
    s.t(80, 478, "Night hours far ahead of the morning peak score 2, the last cheap hours before it score 3. That is where preloading starts.", 13, INK, 600)
    s.save("price-level-day.svg"); return lv


def shed():
    base = lambda t: 15 if 60 <= t < 600 else 5
    r = run_shed(base, [(1, 2), (2, 4), (3, 4)], 1320); s = S(1200, 520, "Shed level behaviour")
    s.t(30, 36, "Shed level: quick to act, slow to release", 20, INK, 700)
    s.t(30, 58, "Simulated 3x25 A connection, limit 22 A. Loads: fountains 2 A (priority 1), pool heater 4 A (2), tub heater 4 A (3).", 13, MUT)
    x0, X = 80, lambda t: 80 + t * 1080 / 1320
    ya = lambda a: 330 - a * 9; yl = lambda l: 455 - l * 24
    s.r(x0, ya(20), 1080, ya(16) - ya(20), "#f1f5f9"); s.t(x0 + 1072, ya(17.4), "dead band: level stays put", 12, MUT, 400, "end")
    for a in (0, 10, 20): s.t(x0 - 10, ya(a) + 4, f"{a} A", 12, MUT, 400, "end"); s.p(f"M{x0} {ya(a)}H1160", "#e2e8f0", 1)
    s.p(f"M{x0} {ya(22)}H1160", "#b91c1c", 1.6, dash="7 4"); s.t(1152, ya(22) - 6, "limit 22 A", 12, "#b91c1c", 700, "end")
    def path(f, i):
        d, last = "", None
        for t, v in enumerate(r):
            q = f(v[i])
            if q != last: d += (f"H{X(t):.1f}V{q:.1f}" if d else f"M{X(t):.1f} {q:.1f}"); last = q
        return d + f"H{X(len(r)):.1f}"
    s.p(path(ya, 0), "#0369a1", 2.4)
    s.t(X(330), ya(19) + 18, "current on the worst phase", 12.5, "#0369a1", 700)
    for l in range(3): s.p(f"M{x0} {yl(l)}H1160", "#e2e8f0", 1); s.t(x0 - 10, yl(l) + 4, str(l), 12, MUT, 400, "end")
    s.p(path(yl, 1), INK, 2.6); s.t(x0 + 8, yl(2) - 8, "ShedLevel", 12.5, INK, 700)
    s.t(X(60) + 26, yl(1) + 3, "+1 per 10 s", 12, MUT); s.t(X(790), yl(1) - 8, "-1 per 180 s", 12, MUT)
    for m in range(0, 23, 4): s.t(X(m * 60), 476, f"{m} min", 12, MUT, 400, "middle")
    s.t(80, 504, "The release threshold (6 A here) must be at least 2 A plus the largest single load, or that load keeps switching on and off.", 13, INK, 600)
    s.save("shed-level.svg")


overview(); steps(); print("levels", price_day()); shed()
