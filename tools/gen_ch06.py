#!/usr/bin/env python3
"""Pictures of chapter 6. Usage: gen_ch06.py example.json outdir"""

import sys

from svgkit import doc, draw_treap, load_treap, rect, save, text

src, out = sys.argv[1], sys.argv[2]
root, nodes, order = load_treap(src)

# the example treap with maxHi
els, _ = draw_treap(root, nodes, order, 50, 70, 74, 66, sub=lambda n: f'maxHi {n["maxhi"]}')
b = [text(20, 30, "The example treap with maxHi, the largest hi in each subtree", "tb")] + els
save(f"{out}/maxhi-example.svg", doc(700, 320, "The example treap with maxHi", b))

# the subtrees that can't reach hi = 93
HI = 93
skip = set()


def mark(i, inside):
    if not i:
        return
    n = nodes[i]
    inside = inside or n["maxhi"] < HI
    if inside:
        skip.add(i)
    mark(n["left"], inside)
    mark(n["right"], inside)


mark(root, False)
tops = [i for i in order if i in skip and not any(nodes[p]["left"] == i or nodes[p]["right"] == i for p in skip)]
els, pos = draw_treap(root, nodes, order, 50, 70, 74, 66, sub=lambda n: f'maxHi {n["maxhi"]}',
                      cls=lambda i: "bxg" if i in skip else "bx")
b = [text(20, 30, f"For any query that must reach {HI}: the dashed subtrees can be skipped", "tb")] + els
for i in tops:
    x, y = pos[i]
    b.append(text(x, y + 34, f'{nodes[i]["maxhi"]} < {HI}', "tr", "middle"))
save(f"{out}/maxhi-prune.svg", doc(700, 330, "Subtrees skipped by maxHi", b))

# the memory layout of a node
fields = [("left", 8), ("right", 8), ("lo", 16), ("hi", 16), ("maxHi", 16), ("prio", 4), ("count", 4), ("item", 8)]
X0, S, Y = 20, 8.5, 60
b = [text(20, 30, "A node with a pointer as item: 80 bytes", "tb")]
x = X0
for name, size in fields:
    cls = "bxa" if name in ("maxHi", "count") else ("bxw" if name == "item" else "bx")
    b.append(rect(x, Y, size * S, 40, cls, 3))
    b.append(text(x + size * S / 2, Y + 25, name, "tn" if size > 4 else "tx", "middle"))
    b.append(text(x + size * S / 2, Y + 58, f"{size}", "ts", "middle"))
    x += size * S
b.append(text(20, Y + 90, "Blue: the augmentation. count fills the 4 bytes after prio that alignment would waste.", "ts"))
save(f"{out}/node-layout.svg", doc(x + 30, Y + 104, "The memory layout of a node", b))
