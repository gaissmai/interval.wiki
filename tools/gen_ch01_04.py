#!/usr/bin/env python3
"""Pictures of chapters 1 to 4. Usage: gen_ch01_04.py example.json outdir"""

import sys
from svgkit import Axis, circle, doc, draw_treap, line, load_treap, rect, save, text

src, out = sys.argv[1], sys.argv[2]
root, nodes, order = load_treap(src)


def octet(v):
    return f".{v}"


# ---- chapter 1 ----


def ranges_vs_prefixes():
    W, H = 760, 430
    ax = Axis(150, 700, 0, 256)
    b = [text(20, 30, "Prefixes nest", "tb")]
    rows = [
        (0, 255, "bxa", "10.0.0.0/24"),
        (0, 127, "bxa", "10.0.0.0/25"),
        (64, 95, "bxa", "10.0.0.64/27"),
        (128, 191, "bxa", "10.0.0.128/26"),
        (144, 159, "bxa", "10.0.0.144/28"),
    ]
    y = 56
    for lo, hi, c, lab in rows:
        b += ax.bar(lo, hi, y, 18, c)
        b.append(text(140, y + 4, lab, "ts", "end"))
        y += 26
    b += ax.draw(y + 2, [0, 64, 128, 192, 256], lambda v: f"10.0.0.{v}" if v < 256 else "")
    y0 = y + 56
    b.append(text(20, y0, "Ranges overlap", "tb"))
    rows = [
        (3, 17, "bxw", "build servers"),
        (10, 40, "bxw", "monitoring"),
        (100, 199, "bxw", "DHCP pool"),
        (150, 250, "bxw", "printers"),
    ]
    y = y0 + 26
    for lo, hi, c, lab in rows:
        b += ax.bar(lo, hi, y, 18, c)
        b.append(text(140, y + 4, lab, "ts", "end"))
        y += 26
    b += ax.draw(y + 2, [0, 64, 128, 192, 256], lambda v: f"10.0.0.{v}" if v < 256 else "")
    b.append(text(20, y + 50, "Two prefixes are disjoint or one contains the other. Two ranges can overlap in part.", "ts"))
    save(f"{out}/ranges-vs-prefixes.svg", doc(W, y + 62, "Prefixes nest, ranges overlap", b))


def range_as_prefixes():
    W = 760
    ax = Axis(170, 720, 0, 104)
    b = [text(20, 30, "The range 10.0.0.6–10.0.0.99 as prefixes", "tb")]
    y = 60
    b += ax.bar(6, 99, y, 20, "bxw")
    b.append(text(160, y + 4, "10.0.0.6–10.0.0.99", "ts", "end"))
    y += 34
    for lo, hi, lab in [
        (6, 7, "10.0.0.6/31"),
        (8, 15, "10.0.0.8/29"),
        (16, 31, "10.0.0.16/28"),
        (32, 63, "10.0.0.32/27"),
        (64, 95, "10.0.0.64/27"),
        (96, 99, "10.0.0.96/30"),
    ]:
        b += ax.bar(lo, hi, y, 18, "bxa")
        b.append(text(160, y + 4, lab, "ts", "end"))
        y += 26
    b += ax.draw(y + 2, [0, 16, 32, 48, 64, 80, 96], lambda v: f".{v}")
    b.append(text(20, y + 50, "One range, six prefixes. A prefix table returns a piece, not the range.", "ts"))
    save(f"{out}/range-as-prefixes.svg", doc(W, y + 62, "A range split into six prefixes", b))


def questions():
    W = 760
    ax = Axis(180, 700, 0, 100)
    b = [text(20, 30, "The questions for a query q = [40, 60]", "tb")]
    qx1, qx2 = ax.x(40), ax.x(61)
    rows = [
        (30, 70, "bxa", "covers q", "superset"),
        (40, 60, "bxh", "q itself", "superset and subset"),
        (45, 55, "bxp", "covered by q", "subset"),
        (20, 50, "bxw", "overlaps q in part", "overlapping"),
        (55, 80, "bxw", "overlaps q in part", "overlapping"),
        (5, 25, "bx", "ends before q starts", "before"),
        (75, 95, "bx", "starts after q ends", "after"),
    ]
    top = 52
    y = top + 14
    ys = []
    for lo, hi, c, what, name in rows:
        ys.append(y)
        b += ax.bar(lo, hi, y, 18, c)
        b.append(text(170, y + 4, f"[{lo}, {hi}]", "ts", "end"))
        b.append(text(ax.x(hi + 1) + 8 if hi < 90 else ax.x(lo) - 8, y + 4, name, "tn",
                      "start" if hi < 90 else "end"))
        y += 30
    b.insert(1, rect(qx1, top, qx2 - qx1, y - top - 6, "hl", 2))
    b += ax.draw(y + 2, [0, 20, 40, 60, 80, 100])
    b.append(text(20, y + 48, "All of the first five overlap q. Supersets and subsets are the special cases.", "ts"))
    save(f"{out}/questions.svg", doc(W, y + 60, "Supersets, subsets, overlapping, before and after", b))


# ---- chapter 2 ----


def sort_order():
    W = 760
    ax = Axis(150, 700, 0, 100)
    b = [text(20, 30, "The example intervals in sort order: lo ascending, hi descending", "tb")]
    y = 62
    for k, i in enumerate(order):
        n = nodes[i]
        b += ax.bar(n["lo"], n["hi"], y, 18, "bxa")
        b.append(text(30, y + 4, f"{k + 1}.", "ts"))
        b.append(text(140, y + 4, f'[{n["lo"]}, {n["hi"]}]', "tm", "end"))
        y += 26
    b += ax.draw(y + 2, [0, 20, 40, 60, 80, 100])
    b.append(text(20, y + 48, "An interval comes before the intervals it covers: [0, 30] before [5, 20] before [10, 15].", "ts"))
    save(f"{out}/sort-order.svg", doc(W, y + 60, "The example intervals in sort order", b))


def covering(name, title, items, q, note, last_cls="bxh"):
    """items: list of (lo, hi) in sort order; covering ones highlighted."""
    W = 760
    ax = Axis(150, 700, 0, 100)
    b = [text(20, 30, title, "tb")]
    cov = [(lo, hi) for lo, hi in items if lo <= q[0] and q[1] <= hi]
    top = 52
    y = top + 14
    for k, (lo, hi) in enumerate(items):
        c, tag = "bx", ""
        if (lo, hi) in cov:
            c = "bxa"
            if (lo, hi) == cov[0]:
                tag = "first covering: LookupOuter"
            if (lo, hi) == cov[-1]:
                c, tag = last_cls, "last covering: Lookup"
            if cov[0] == cov[-1] == (lo, hi):
                tag = "Lookup and LookupOuter"
        b += ax.bar(lo, hi, y, 18, c)
        b.append(text(30, y + 4, f"{k + 1}.", "ts"))
        b.append(text(140, y + 4, f"[{lo}, {hi}]", "tm", "end"))
        if tag:
            x = ax.x(hi + 1) + 8
            if x > 560:
                x = max(ax.x(lo), ax.x(q[1] + 1)) + 12  # inside the bar, right of q
            b.append(text(x, y + 4, tag, "tn"))
        y += 26
    qx1, qx2 = ax.x(q[0]), ax.x(q[1] + 1)
    b.insert(1, rect(qx1, top, qx2 - qx1, y - top - 8, "hl", 2))
    b.append(text((qx1 + qx2) / 2, top - 6, f"q = [{q[0]}, {q[1]}]", "ts", "middle"))
    b += ax.draw(y + 2, [0, 20, 40, 60, 80, 100])
    b.append(text(20, y + 48, note, "ts"))
    save(f"{out}/{name}.svg", doc(W, y + 60, title, b))


def ch2():
    sort_order()
    ex = [(nodes[i]["lo"], nodes[i]["hi"]) for i in order]
    covering("lookup-nested", "Nested intervals: the last covering one is the smallest", ex, (12, 14),
             "For nested intervals, like prefixes, the most specific is the smallest covering interval.")
    covering("lookup-overlap", "Overlapping intervals: the last covering one in sort order",
             [(1, 7), (4, 100)], (5, 6),
             "[4, 100] starts later than [1, 7], so it is the most specific, although it is longer.")


# ---- chapter 3 ----


def balanced(ids):
    """A perfectly balanced search tree over ids in sort order."""
    nd = {i: {"id": i, "lo": nodes[i]["lo"], "hi": nodes[i]["hi"], "left": "", "right": ""} for i in ids}

    def build(a, b):
        if a >= b:
            return ""
        m = (a + b) // 2
        nd[ids[m]]["left"] = build(a, m)
        nd[ids[m]]["right"] = build(m + 1, b)
        return ids[m]

    return build(0, len(ids)), nd


def ch3():
    r, nd = balanced(order)
    key = "45,95"
    path, i = set(), r
    while i:
        path.add(i)
        n = nd[i]
        if (45, -95) < (n["lo"], -n["hi"]):
            i = n["left"]
        elif (45, -95) > (n["lo"], -n["hi"]):
            i = n["right"]
        else:
            break
    els, pos = draw_treap(r, nd, order, 50, 70, 74, 66,
                          cls=lambda i: "bxh" if i == key else ("bxa" if i in path else "bx"),
                          edge_cls=lambda p, c: "ac" if p in path and c in path else "ln")
    b = [text(20, 30, "A balanced search tree: the search for [45, 95] visits 4 nodes", "tb")] + els
    save(f"{out}/bst.svg", doc(700, 320, "A balanced binary search tree with a search path", b))

    # sorted inserts: a chain to the right
    chain = {i: {"id": i, "lo": nodes[i]["lo"], "hi": nodes[i]["hi"], "left": "",
                 "right": order[k + 1] if k + 1 < len(order) else ""} for k, i in enumerate(order)}
    els, pos = draw_treap(order[0], chain, order, 50, 70, 74, 40,
                          cls=lambda i: "bxh" if i == key else ("bxa" if order.index(i) < order.index(key) else "bx"),
                          edge_cls=lambda p, c: "ac" if order.index(c) <= order.index(key) else "ln")
    b = [text(20, 30, "The same keys inserted in sort order: a list, the search for [45, 95] visits 6 nodes", "tb")] + els
    save(f"{out}/bst-sorted.svg", doc(700, 70 + 40 * 8 + 40, "A search tree built from sorted input degenerates into a list", b))


# ---- chapter 4 ----


def ch4():
    # the treap in the plane: x = sort order, y = priority
    W, H = 760, 470
    X0, DX = 110, 74
    Y = lambda p: 420 - 3.6 * p  # priority 0..100 to y
    b = [text(20, 30, "The example treap in the plane: sort order to the right, priority upwards", "tb")]
    b.append(line(70, Y(0), 70, Y(100), "ln"))
    for p in range(0, 101, 20):
        b.append(line(66, Y(p), 70, Y(p), "ln"))
        b.append(text(60, Y(p) + 4, p, "ts", "end"))
        b.append(line(72, Y(p), W - 20, Y(p), "lnf"))
    b.append(text(26, Y(100) - 16, "priority", "ts"))
    pos = {i: (X0 + DX * k, Y(nodes[i]["prio"])) for k, i in enumerate(order)}
    nh = 30
    for i, (x, y) in pos.items():
        for c in (nodes[i]["left"], nodes[i]["right"]):
            if c:
                cx, cy = pos[c]
                b.append(line(x, y + nh / 2, cx, cy - nh / 2, "ln"))
    for k, (i, (x, y)) in enumerate(pos.items()):
        n = nodes[i]
        b.append(line(x, y + nh / 2, x, Y(0), "lnd"))
        b.append(rect(x - 29, y - nh / 2, 58, nh, "bxa" if i == root else "bx"))
        b.append(text(x, y + 5, f'{n["lo"]}–{n["hi"]}', "tn", "middle"))
        b.append(text(x, Y(0) + 18, f"{k + 1}.", "ts", "middle"))
    b.append(text(X0 + DX * 4, Y(0) + 40, "sort order →", "ts", "middle"))
    save(f"{out}/treap-plane.svg", doc(W, H + 10, "A treap drawn in the plane of sort order and priority", b))

    els, _ = draw_treap(root, nodes, order, 50, 70, 74, 66,
                        sub=lambda n: f'prio {n["prio"]}',
                        cls=lambda i: "bxa" if i == root else "bx")
    b = [text(20, 30, "The example treap: a search tree by interval, a heap by priority", "tb")] + els
    save(f"{out}/treap-example.svg", doc(700, 320, "The example treap with its priorities", b))


ranges_vs_prefixes()
range_as_prefixes()
questions()
ch2()
ch3()
ch4()
