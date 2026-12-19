"""Small helpers to draw the SVG pictures of the interval wiki.

The style follows the pictures of the BART wiki: GitHub colors, a
transparent background, and a dark variant via prefers-color-scheme.
"""

import json
from html import escape

SANS = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

STYLE = f"""<style>
  .t   {{ font: 14px {SANS}; fill: #1f2328; }}
  .ts  {{ font: 12px {SANS}; fill: #59636e; }}
  .tx  {{ font: 11px {SANS}; fill: #59636e; }}
  .tb  {{ font: bold 14px {SANS}; fill: #1f2328; }}
  .tn  {{ font: bold 13px {SANS}; fill: #1f2328; }}
  .tac {{ font: bold 14px {SANS}; fill: #0969da; }}
  .th  {{ font: bold 14px {SANS}; fill: #1a7f37; }}
  .tw  {{ font: bold 14px {SANS}; fill: #9a6700; }}
  .tr  {{ font: bold 14px {SANS}; fill: #cf222e; }}
  .tm  {{ font: 12.5px {MONO}; fill: #1f2328; white-space: pre; }}
  .tmd {{ font: 12.5px {MONO}; fill: #8c959f; }}
  .ln  {{ stroke: #59636e; stroke-width: 1.5; fill: none; }}
  .lnd {{ stroke: #8c959f; stroke-width: 1.2; fill: none; stroke-dasharray: 4 3; }}
  .lnf {{ stroke: #d0d7de; stroke-width: 1; fill: none; }}
  .ac  {{ stroke: #0969da; stroke-width: 2.5; fill: none; }}
  .ach {{ stroke: #1a7f37; stroke-width: 2.5; fill: none; }}
  .bx  {{ fill: #f6f8fa; stroke: #8c959f; stroke-width: 1.2; }}
  .bxg {{ fill: #f6f8fa; stroke: #d0d7de; stroke-width: 1; stroke-dasharray: 3 2; }}
  .bxa {{ fill: #ddf4ff; stroke: #0969da; stroke-width: 1.5; }}
  .bxh {{ fill: #dafbe1; stroke: #1a7f37; stroke-width: 2; }}
  .bxw {{ fill: #fff8c5; stroke: #9a6700; stroke-width: 1.5; }}
  .bxr {{ fill: #ffebe9; stroke: #cf222e; stroke-width: 1.5; }}
  .bxp {{ fill: #fbefff; stroke: #8250df; stroke-width: 1.5; }}
  .hl  {{ fill: #fff8c5; stroke: #d4a72c; stroke-width: 1; }}
  .pn  {{ fill: none; stroke: #d0d7de; stroke-width: 1; }}
  .dot {{ fill: #59636e; }}
  .dota {{ fill: #0969da; }}
  .doth {{ fill: #1a7f37; }}
  .gray {{ opacity: 0.35; }}
  @media (prefers-color-scheme: dark) {{
    .t, .tb, .tn, .tm {{ fill: #e6edf3; }}
    .ts, .tx, .tmd {{ fill: #9198a1; }}
    .tac {{ fill: #4493f8; }}
    .th {{ fill: #3fb950; }}
    .tw {{ fill: #d29922; }}
    .tr {{ fill: #f85149; }}
    .ln {{ stroke: #9198a1; }}
    .lnd {{ stroke: #6e7681; }}
    .lnf {{ stroke: #3d444d; }}
    .ac {{ stroke: #4493f8; }}
    .ach {{ stroke: #3fb950; }}
    .bx {{ fill: #151b23; stroke: #6e7681; }}
    .bxg {{ fill: #151b23; stroke: #3d444d; }}
    .bxa {{ fill: #0d2a4a; stroke: #4493f8; }}
    .bxh {{ fill: #12361f; stroke: #3fb950; }}
    .bxw {{ fill: #3b2e00; stroke: #d29922; }}
    .bxr {{ fill: #3c1618; stroke: #f85149; }}
    .bxp {{ fill: #2e1f4d; stroke: #a371f7; }}
    .hl {{ fill: #3b2e00; stroke: #9a6700; }}
    .pn {{ stroke: #3d444d; }}
    .dot {{ fill: #9198a1; }}
    .dota {{ fill: #4493f8; }}
    .doth {{ fill: #3fb950; }}
  }}
</style>"""


def doc(w, h, title, body):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title)}">',
            f"<title>{escape(title)}</title>",
            STYLE,
            *body,
            "</svg>",
        ]
    ) + "\n"


def text(x, y, s, cls="t", anchor="start", extra=""):
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}"{a}{extra}>{escape(str(s))}</text>'


def rect(x, y, w, h, cls="bx", rx=6, extra=""):
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"{extra}/>'


def line(x1, y1, x2, y2, cls="ln", extra=""):
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{extra}/>'


def circle(x, y, r, cls="dot"):
    return f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'


def save(path, content):
    with open(path, "w") as f:
        f.write(content)


# ---- treaps ----


def load_treap(path):
    d = json.load(open(path))
    nodes = {n["id"]: n for n in d["nodes"]}
    order = [n["id"] for n in d["nodes"]]  # in order, as exported
    return d["root"], nodes, order


def depths(root, nodes):
    dep = {}

    def walk(i, d):
        if not i:
            return
        dep[i] = d
        walk(nodes[i]["left"], d + 1)
        walk(nodes[i]["right"], d + 1)

    walk(root, 0)
    return dep


def label(n):
    return f'{n["lo"]}–{n["hi"]}'


def draw_treap(root, nodes, order, x0, y0, dx, dy, nw=58, nh=34,
               sub=None, cls=None, ring=None, edge_cls=None, gray=None):
    """Elements of a treap drawing. x by sort order, y by depth.

    sub(n) gives the small second line of a node, cls(id) its box class,
    ring a set of ids with an outline, edge_cls(parent, child) the class
    of an edge, gray a set of ids drawn faded."""
    dep = depths(root, nodes)
    pos = {i: (x0 + dx * k, y0 + dy * dep[i]) for k, i in enumerate(order) if i in dep}
    out = []
    for i, (x, y) in pos.items():
        for c in (nodes[i]["left"], nodes[i]["right"]):
            if c:
                cx, cy = pos[c]
                ec = edge_cls(i, c) if edge_cls else "ln"
                g = ' opacity="0.35"' if gray and (c in gray) else ""
                out.append(line(x, y + nh / 2, cx, cy - nh / 2, ec, g))
    for i, (x, y) in pos.items():
        n = nodes[i]
        g = ' opacity="0.35"' if gray and i in gray else ""
        out.append(f"<g{g}>")
        if ring and i in ring:
            out.append(rect(x - nw / 2 - 4, y - nh / 2 - 4, nw + 8, nh + 8, "ac", 9))
        out.append(rect(x - nw / 2, y - nh / 2, nw, nh, cls(i) if cls else "bx"))
        if sub:
            out.append(text(x, y - 2, label(n), "tn", "middle"))
            out.append(text(x, y + 12, sub(n), "tx", "middle"))
        else:
            out.append(text(x, y + 5, label(n), "tn", "middle"))
        out.append("</g>")
    return out, pos


# ---- number lines ----


class Axis:
    """A horizontal axis from value v0 to v1, drawn from x0 to x1."""

    def __init__(self, x0, x1, v0, v1):
        self.x0, self.x1, self.v0, self.v1 = x0, x1, v0, v1

    def x(self, v):
        return self.x0 + (self.x1 - self.x0) * (v - self.v0) / (self.v1 - self.v0)

    def draw(self, y, ticks, fmt=str, cls="ts"):
        out = [line(self.x0, y, self.x1, y, "ln")]
        for v in ticks:
            x = self.x(v)
            out.append(line(x, y - 4, x, y + 4, "ln"))
            out.append(text(x, y + 18, fmt(v), cls, "middle"))
        return out

    def bar(self, lo, hi, y, h=20, cls="bxa", lab=None, lab_cls="ts", inclusive=1):
        """A bar for the inclusive interval [lo, hi]; inclusive=1 makes it
        reach to the end of the unit hi."""
        x1, x2 = self.x(lo), self.x(hi + inclusive)
        out = [rect(x1, y - h / 2, max(x2 - x1, 3), h, cls, 4)]
        if lab is not None:
            out.append(text(x2 + 8, y + 4, lab, lab_cls))
        return out
