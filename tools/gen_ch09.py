#!/usr/bin/env python3
"""Pictures of chapter 9. Usage: gen_ch09.py persist.json outdir"""

import json
import sys

from svgkit import doc, draw_treap, save, text

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
kind = d["kind"]


def treap(v):
    nodes = {n["id"]: n for n in v["nodes"]}
    return v["root"], nodes, [n["id"] for n in v["nodes"]]


# both versions on the same x scale, by the sort order of all intervals
r_new, n_new, o_new = treap(d["new"])
r_old, n_old, _ = treap(d["old"])
DX, X0 = 60, 40
b = [text(20, 30, "A persistent insert of [60, 65] copies one path", "tb")]

b.append(text(20, 62, "old version", "ts"))
els, _ = draw_treap(r_old, n_old, [i for i in o_new if i in n_old], X0, 90, DX, 58, nw=52,
                    sub=lambda n: f'prio {n["prio"]}', cls=lambda i: "bx")
b += els

Y1 = 90 + 58 * 4 + 50
b.append(text(20, Y1 - 28, "new version", "ts"))


def cls(i):
    return {"copy": "bxa", "new": "bxh", "shared": "bxg"}.get(kind.get(i, "shared"), "bxg")


els, _ = draw_treap(r_new, n_new, o_new, X0, Y1, DX, 58, nw=52, sub=lambda n: f'prio {n["prio"]}', cls=cls)
b += els
y = Y1 + 58 * 5 + 10
for c, lab in (("bxa", "copied: the path of the insert"), ("bxh", "the new node"),
               ("bxg", "shared: the very nodes of the old version")):
    b.append(f'<rect class="{c}" x="20" y="{y - 12}" width="14" height="14" rx="3"/>')
    b.append(text(40, y, lab, "ts"))
    y += 22
save(f"{out}/persist-insert.svg", doc(X0 + DX * len(o_new) + 20, y + 4, "Path copying: a persistent insert copies one path", b))
