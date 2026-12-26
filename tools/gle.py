"""Small layout and routing engine for Experte style worksheet drawings.

Blocks are placed in columns. Every net gets its own vertical lane, long nets
get their own horizontal track below the blocks. check() proves that no wire
crosses a block and that two different nets never lie on top of each other.
"""
import random
from html import escape

ROW, HDR, GAP, BW, LANE = 16, 32, 22, 172, 8
GREEN, RED, BLUE = "#4f9c4f", "#d9534f", "#3a6ea5"
FONT = "Inter,Segoe UI,Tahoma,Arial,sans-serif"


class Block:
    def __init__(s, key, col, name, kind, ins=(), outs=(), box=None):
        s.key, s.col, s.name, s.kind, s.box = key, col, name, kind, box
        s.ins, s.outs = list(ins), list(outs)     # ins: (label, source|const|None[, "neg"])
        s.rows = max(len(s.ins), len(s.outs))
        s.hdr = 20 if box else HDR
        s.h = s.hdr + s.rows * ROW + 6


class Sheet:
    def __init__(s, title, note, blocks, width=BW):
        s.title, s.note, s.b = title, note, blocks
        s.bk = {b.key: b for b in blocks}
        s.ncol = max(b.col for b in blocks) + 1
        s.w = width
        s._place(); s._nets(); s._route()

    def _place(s):
        s.top = 66
        cols = [[b for b in s.b if b.col == c] for c in range(s.ncol)]
        hs = [sum(b.h for b in c) + GAP * (len(c) - 1) for c in cols]
        tall = max(hs)
        for c, col in enumerate(cols):
            y = s.top + (tall - hs[c]) / 2
            for b in col:
                want = (c % 2) * ROW / 2          # pins of neighbours never share a y
                b.y = y + (want - (y + b.hdr + ROW / 2)) % ROW
                y = b.y + b.h + GAP
        s.bottom = max(b.y + b.h for b in s.b)

    def _nets(s):
        s.nets = {}
        for b in s.b:
            for i, pin in enumerate(b.ins):
                src = pin[1]
                if isinstance(src, str) and "." in src and src.split(".")[0] in s.bk:
                    k, o = src.split(".", 1)
                    names = [x for x in s.bk[k].outs]
                    assert o in names, (b.key, src)
                    s.nets.setdefault((k, names.index(o)), []).append((b.key, i))

    def py(s, b, i):
        return b.y + b.hdr + i * ROW + ROW / 2

    def _route(s):
        s.cor = {c: [] for c in range(-1, s.ncol)}
        long = []
        for n, ts in s.nets.items():
            c0 = s.bk[n[0]].col
            use = set()
            for k, _ in ts:
                d = s.bk[k].col
                use.add(d - 1)
                if d != c0 + 1:
                    use.add(c0)
                    if n not in long: long.append(n)
            for c in use: s.cor[c].append(n)
        s.track = {n: s.bottom + 14 + i * 9 for i, n in enumerate(long)}
        s.height = s.bottom + 14 + len(long) * 9 + 14
        const = {c: any(b.col == c + 1 and any(isinstance(p[1], (int, float)) for p in b.ins)
                        for b in s.b) for c in range(-1, s.ncol)}
        x, s.x = 24, {}
        s.lx0 = {}
        for c in range(s.ncol):
            left = c - 1
            wid = len(s.cor[left]) * LANE + (48 if const[left] else 14) + (12 if c else 0)
            s.lx0[left] = x + (12 if c else 0)
            x += wid if (c or s.cor[left] or const[left]) else 0
            s.x[c] = x
            x += s.w
        s.lx0[s.ncol - 1] = x + 12
        s.width = x + (len(s.cor[s.ncol - 1]) * LANE + 12 if s.cor[s.ncol - 1] else 0) + 24
        rnd = random.Random(4)
        best = s._cross()
        for _ in range(4):
            for c, l in s.cor.items():
                for i in range(len(l)):
                    for j in range(i + 1, len(l)):
                        l[i], l[j] = l[j], l[i]
                        v = s._cross()
                        if v < best: best = v
                        else: l[i], l[j] = l[j], l[i]
            rnd.shuffle(long)
        s.crossings = best

    def lane(s, c, n):
        return s.lx0[c] + s.cor[c].index(n) * LANE

    def segs(s, n):
        b = s.bk[n[0]]; c0 = b.col; ys = s.py(b, n[1]); xs = s.x[c0] + s.w
        per = {}
        for k, i in s.nets[n]:
            per.setdefault(s.bk[k].col, []).append((s.x[s.bk[k].col], s.py(s.bk[k], i)))
        out, dots = [], []
        lv = {}
        for d, pts in per.items():
            c = d - 1; L = s.lane(c, n)
            lv.setdefault(c, (L, []))[1].extend(y for _, y in pts)
            for x, y in pts: out.append((L, y, x, y))
        if n in s.track:
            t = s.track[n]
            lv.setdefault(c0, (s.lane(c0, n), []))
            for c in lv: lv[c][1].append(t)
            xs_ = [v[0] for v in lv.values()]
            out.append((min(xs_), t, max(xs_), t))
            for v in xs_:
                if min(xs_) < v < max(xs_): dots.append((v, t))
        L0 = lv[c0][0]; lv[c0][1].append(ys); out.append((xs, ys, L0, ys))
        for L, yy in lv.values():
            out.append((L, min(yy), L, max(yy)))
            dots += [(L, y) for y in yy if min(yy) < y < max(yy)]
        return out, dots

    def _all(s):
        return {n: s.segs(n)[0] for n in s.nets}

    def _cross(s):
        a = s._all(); h, v = [], []
        for n, ss in a.items():
            for x1, y1, x2, y2 in ss:
                (h if y1 == y2 else v).append((n, min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        return sum(1 for n, x1, y, x2, _ in h for m, x, a1, _, a2 in v if n != m and x1 < x < x2 and a1 < y < a2)

    def check(s):
        err = []; a = [(n, g) for n, ss in s._all().items() for g in ss]
        for n, (x1, y1, x2, y2) in a:
            lo, hi, t, u = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
            for b in s.b:
                bx = s.x[b.col]
                if lo < bx + s.w - 1 and hi > bx + 1 and t < b.y + b.h and u > b.y:
                    err.append(("through block", n, b.key))
            for m, (p1, q1, p2, q2) in a:
                if m <= n: continue
                if y1 == y2 == q1 == q2 and min(hi, max(p1, p2)) - max(lo, min(p1, p2)) > 0: err.append(("overlap", n, m))
                if x1 == x2 == p1 == p2 and min(u, max(q1, q2)) - max(t, min(q1, q2)) > 0: err.append(("overlap", n, m))
        bs = s.b
        for i, b in enumerate(bs):
            for c in bs[i + 1:]:
                if b.col == c.col and b.y < c.y + c.h and c.y < b.y + b.h: err.append(("blocks", b.key, c.key))
            for r in range(b.rows):
                li = len(b.ins[r][0]) if r < len(b.ins) else 0
                lo = len(b.outs[r]) if r < len(b.outs) else 0
                if (li + lo) * 5.9 + 24 > s.w: err.append(("text", b.key, r))
            if len(b.kind) * 5.7 + 12 > s.w or len(b.name) * 6.6 + 24 > s.w: err.append(("title", b.key))
        return err

    def svg(s):
        W, H = s.width, s.height; o = []
        def t(x, y, v, size=10.5, fill="#1f2937", w=400, a="start"):
            o.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{w}" text-anchor="{a}" fill="{fill}">{escape(str(v))}</text>')
        o.append(f'<rect width="{W:g}" height="{H:g}" fill="#fff"/><rect x=".5" y=".5" width="{W-1:g}" height="{H-1:g}" fill="none" stroke="#cbd5e1"/>')
        o.append(f'<rect x="1" y="1" width="{W-2:g}" height="44" fill="#f1f5f9"/>')
        t(24, 20, s.title, 14, "#0f172a", 700); t(24, 37, s.note, 11, "#475569")
        for n in s.nets:
            g, d = s.segs(n); col = "#c0392b" if s.bk[n[0]].box else "#64748b"
            p = " ".join(f"M{a:g} {b:g}L{c:g} {e:g}" for a, b, c, e in g)
            o.append(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="1.3" stroke-linecap="square"/>')
            for x, y in d: o.append(f'<circle cx="{x:g}" cy="{y:g}" r="2.6" fill="{col}"/>')
        for b in s.b:
            x, y = s.x[b.col], b.y
            o.append(f'<rect x="{x:g}" y="{y:g}" width="{s.w}" height="{b.h:g}" fill="#fff" stroke="#52525b"/>')
            c = {"in": GREEN, "out": RED, "con": BLUE, None: "#e5e7eb"}[b.box]
            o.append(f'<rect x="{x+.5:g}" y="{y+.5:g}" width="{s.w-1}" height="{b.hdr-1}" fill="{c}"/>')
            t(x + 7, y + 14, b.name, 11, "#fff" if b.box else "#111827", 700)
            if not b.box: t(x + 7, y + 27, b.kind, 10, "#374151")
            for i, p in enumerate(b.ins):
                yy = s.py(b, i)
                o.append(f'<rect x="{x-4:g}" y="{yy-4:g}" width="8" height="8" fill="#5cb85c"/>')
                t(x + 9, yy + 3.6, p[0], 10)
                if isinstance(p[1], (int, float)):
                    o.append(f'<rect x="{x-43:g}" y="{yy-6.5:g}" width="37" height="13" fill="#fff6d8" stroke="#d9a300"/>')
                    t(x - 24.5, yy + 3.6, p[1], 10, "#5b4636", 400, "middle")
            for i, p in enumerate(b.outs):
                yy = s.py(b, i)
                o.append(f'<rect x="{x+s.w-4:g}" y="{yy-4:g}" width="8" height="8" fill="#e0685f"/>')
                t(x + s.w - 9, yy + 3.6, p, 10, a="end")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}" width="{W:g}" height="{H:g}" '
                f'role="img" aria-label="{escape(s.title)}" font-family="{FONT}">' + "\n".join(o) + "</svg>\n")
