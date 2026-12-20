"""Pictures of an algorithm on a treap, from a trace of wiki_test.go.

A trace is a list of frames; every frame holds the child pointers, maxHi
and color of every node, the current nodes, the call stack, the code lines
that run, and a caption. From a trace this module draws

  - an animation: the treap, the code panel with the running lines, the
    call stack and the caption, frame after frame;
  - one picture per frame with the treap and the call stack only, for the
    step by step pages, and the code excerpt of each step.

Edges are pointers: the edge "right child of X" slides to its new target
when the pointer changes, as in the code. A node may have two parents for
a moment, e.g. in join; it then moves under its new parent at once, and
the old pointer stretches to it until it changes too.
"""

import sys
from html import escape

from svgkit import STYLE

HOLD, MOVE, LAST = 2.8, 0.8, 5.0  # seconds: a step stands still, moves, the end stands still
DX, DY = 62, 64  # node distance by sort order, level distance
NW, NH = 54, 34  # node box
GAP = 20  # space between the parts of a result
LH = 18  # code line height
CLASS = {"": "bx", "before": "bxa", "after": "bxw", "mid": "bxh", "skip": "bxg"}


def load(path):
    """Load a trace; Go writes empty lists as null."""
    import json

    trace = json.load(open(path))
    for f in trace["frames"]:
        f["stack"] = f.get("stack") or []
        f["cur"] = f.get("cur") or []
    trace["stacklabel"] = trace.get("stacklabel") or "call stack"
    # parked nodes: two levels below the deepest node of the final treap
    trace["parklevel"] = 0
    if any(f.get("park") for f in trace["frames"]):
        last = trace["frames"][-1]["ptr"]
        kids = {c for l, r in last.values() for c in (l, r) if c}
        roots = [i for i in last if i not in kids]

        def depth(i):
            l, r = last[i]
            return 1 + max(depth(l) if l else -1, depth(r) if r else -1)

        trace["parklevel"] = max(depth(r) for r in roots) + 2
    return trace


# ---- code ----


def func_source(path, fn):
    """All lines of func fn in the Go file, with its doc comment, as is."""
    import re

    lines = open(path).read().split("\n")
    pat = re.compile(rf"^func (\([^)]*\) )?{fn}[\[(]")
    start = next(i for i, l in enumerate(lines) if pat.match(l))
    end = next(i for i in range(start, len(lines)) if lines[i] == "}")
    # the doc comment above
    doc = start
    while doc > 0 and lines[doc - 1].startswith("//"):
        doc -= 1
    return lines[doc : end + 1]


def panel_code(full):
    """The code for the panel: no comments, the signature on two lines if long."""
    code = [l.replace("\t", "    ") for l in full if not l.strip().startswith("//")]
    if len(code[0]) > 62 and " w writer" in code[0]:
        head, tail = code[0].split(" w writer", 1)
        code = [head, "        w writer" + tail] + code[1:]
    return code


def find_lines(code, pattern):
    """First and last index of the code lines that match pattern: a unique
    substring, or substrings of consecutive lines separated by newlines."""
    parts = [p.strip() for p in pattern.split("\n")]
    hits = [
        i
        for i in range(len(code) - len(parts) + 1)
        if all(parts[j] in code[i + j] for j in range(len(parts)))
    ]
    if len(hits) != 1:
        sys.exit(f"pattern {pattern!r} matches {len(hits)} times")
    first, last = hits[0], hits[0] + len(parts) - 1
    if first == 0 and code[1].startswith("        "):
        last = max(last, 1)  # the signature has two lines
    return first, last


def dedent(lines):
    ind = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return [l[ind:] for l in lines]


# ---- layout ----


def layout(trace, dy=None):
    """Positions of the nodes per frame, and the pointer edges."""
    dy = dy or DY
    order = sorted(trace["nodes"], key=lambda n: (n["lo"], -n["hi"]))
    rank = {n["id"]: i for i, n in enumerate(order)}
    ids = [n["id"] for n in order]

    pos, prev_y, prev_parent, prev_park = [], {}, {}, set()
    for f in trace["frames"]:
        parents = {}
        for p in ids:
            for c in f["ptr"][p]:
                if c:
                    parents.setdefault(c, []).append(p)
        # one parent per node for the layout: with two parents, the new
        # one; the old pointer then stretches to the node's new place
        parent = {}
        for c, ps in parents.items():
            new = [p for p in ps if p != prev_parent.get(c)]
            parent[c] = new[0] if len(ps) > 1 and new else ps[0]
        kids = {}
        for c, p in parent.items():
            kids.setdefault(p, []).append(c)

        result = f.get("result") or []
        part = {}
        for k, (_, r) in enumerate(result):
            if r:
                part[r] = k

        y = {}

        def walk(n, level, k):
            y[n] = level
            part.setdefault(n, k)
            for c in kids.get(n, []):
                walk(c, level + 1, part[n])

        park = set(f.get("park") or [])
        for r in [i for i in ids if i not in parent and i not in park]:
            # a detached root stays where it was; the result, and a node
            # just taken from the parked ones, start at the top
            base = 0 if result or r in prev_park else prev_y.get(r, 0)
            walk(r, base, part.get(r, 0))
        for r in park:
            y[r] = trace["parklevel"]

        fp = {}
        for n in ids:
            gap = GAP * part.get(n, 0) if result else 0
            fp[n] = (DX * rank[n] + gap, dy * y[n])
        pos.append(fp)
        prev_y, prev_parent, prev_park = y, parent, park
    return ids, pos


class Timeline:
    """Frame i stands still from start[i] to start[i]+hold[i], then moves
    to frame i+1; the last frame moves back to frame 0."""

    def __init__(self, n):
        self.n = n
        self.hold = [HOLD] * (n - 1) + [LAST]
        self.start, t = [], 0.0
        for h in self.hold:
            self.start.append(t)
            t += h + MOVE
        self.dur = t

    def smooth(self, values):
        kt, vs, ks = [], [], []
        for i, v in enumerate(values):
            kt += [self.start[i], self.start[i] + self.hold[i]]
            vs += [v, v]
        kt.append(self.dur)
        vs.append(values[0])
        ks = ["0 0 1 1" if i % 2 == 0 else "0.42 0 0.58 1" for i in range(len(kt) - 1)]
        return ";".join(f"{t / self.dur:.5f}" for t in kt), ";".join(vs), ";".join(ks)

    def discrete(self, values):
        kt = [0.0] + [self.start[i] - MOVE for i in range(1, self.n)]
        return ";".join(f"{t / self.dur:.5f}" for t in kt), ";".join(values)


# ---- drawing ----


class Picture:
    """The treap part of the pictures, animated (frame None) or one frame."""

    def __init__(self, trace, frame=None, x0=40, y0=96):
        self.trace, self.frame = trace, frame
        self.frames = trace["frames"]
        self.tl = Timeline(len(self.frames))
        # what the boxes show below the interval: maxHi, or prio and maxHi
        self.show = trace.get("show") or ["maxhi"]
        self.nh = NH if len(self.show) == 1 else NH + 14
        self.ids, rel = layout(trace, DY if len(self.show) == 1 else DY + 10)
        self.pos = [{n: (x0 + x, y0 + y) for n, (x, y) in p.items()} for p in rel]
        self.nodes = {n["id"]: n for n in trace["nodes"]}
        self.y0 = y0

    def anim(self, name, values):
        if self.frame is not None:
            return f' {name}="{values[self.frame]}"', ""
        if len(set(values)) == 1:
            return f' {name}="{values[0]}"', ""
        kt, vs, ks = self.tl.smooth(values)
        return f' {name}="{values[0]}"', (
            f'<animate attributeName="{name}" dur="{self.tl.dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{kt}" values="{vs}" keySplines="{ks}"/>'
        )

    def translate(self, values):
        if self.frame is not None:
            return f' transform="translate({values[self.frame]})"', ""
        kt, vs, ks = self.tl.smooth(values)
        return f' transform="translate({values[0]})"', (
            f'<animateTransform attributeName="transform" type="translate" dur="{self.tl.dur:.2f}s" '
            f'repeatCount="indefinite" calcMode="spline" keyTimes="{kt}" values="{vs}" keySplines="{ks}"/>'
        )

    def visible(self, flags):
        vals = ["1" if f else "0" for f in flags]
        if self.frame is not None or len(set(vals)) == 1:
            v = vals[self.frame] if self.frame is not None else vals[0]
            return f' opacity="{v}"', ""
        kt, vs = self.tl.discrete(vals)
        return f' opacity="{vals[0]}"', (
            f'<animate attributeName="opacity" dur="{self.tl.dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vs}"/>'
        )

    def hidden(self, flags):
        return self.frame is not None and not flags[self.frame]

    def edges(self):
        out = []
        for p in self.ids:
            for side in (0, 1):
                tgt = [f["ptr"][p][side] for f in self.frames]
                flags = [bool(t) for t in tgt]
                if not any(flags) or self.hidden(flags):
                    continue
                ends = []
                for i in range(len(tgt)):
                    c = tgt[i]
                    if not c:  # no edge: the target of the nearest frame with one
                        later = [k for k in range(i, len(tgt)) if tgt[k]]
                        earlier = [k for k in range(i, -1, -1) if tgt[k]]
                        c = tgt[later[0] if later else earlier[0]]
                    px, py = self.pos[i][p]
                    cx, cy = self.pos[i][c]
                    ends.append((px, py + self.nh / 2, cx, cy - self.nh / 2))
                a, anims = "", []
                for k, name in enumerate(("x1", "y1", "x2", "y2")):
                    at, an = self.anim(name, [f"{e[k]:.1f}" for e in ends])
                    a += at
                    anims.append(an)
                op, an = self.visible(flags)
                out.append(f'<line class="ln"{a}{op}>{"".join(anims)}{an}</line>')
        return out

    def nodes_svg(self):
        out = []
        for n in self.ids:
            tr, tan = self.translate([f"{p[n][0]:.1f},{p[n][1]:.1f}" for p in self.pos])
            present = [n in f["ptr"] for f in self.frames]
            g = [f"<g{tr}>{tan}"]
            colors = [f["color"].get(n, "") for f in self.frames]
            for col in sorted(set(colors)):
                flags = [c == col for c in colors]
                if self.hidden(flags):
                    continue
                op, an = self.visible(flags)
                g.append(f'<rect class="{CLASS[col]}" x="{-NW / 2}" y="{-self.nh / 2}" width="{NW}" height="{self.nh}" rx="6"{op}>{an}</rect>')
            flags = [n in (f.get("cur") or []) for f in self.frames]
            if any(flags) and not self.hidden(flags):
                op, an = self.visible(flags)
                g.append(f'<rect class="ac" x="{-NW / 2 - 4}" y="{-self.nh / 2 - 4}" width="{NW + 8}" height="{self.nh + 8}" rx="9"{op}>{an}</rect>')
            nd = self.nodes[n]
            two = len(self.show) > 1
            g.append(f'<text class="tn" x="0" y="{-9 if two else -2}" text-anchor="middle">{nd["lo"]}–{nd["hi"]}</text>')
            if "prio" in self.show:
                g.append(f'<text class="tx" x="0" y="{5 if two else 12}" text-anchor="middle">prio {nd["prio"]}</text>')
            if "maxhi" in self.show:
                maxs = ["?" if f.get("hidemaxhi") else str(f["maxhi"][n]) for f in self.frames]
                for m in sorted(set(maxs)):
                    flags = [x == m for x in maxs]
                    if self.hidden(flags):
                        continue
                    op, an = self.visible(flags)
                    g.append(f'<text class="tx" x="0" y="{18 if two else 12}" text-anchor="middle"{op}>maxHi {m}{an}</text>')
            g.append("</g>")
            out.append("".join(g))
        return out

    def per_frame(self, draw):
        """One group per frame, visible only in its frame; draw(i, f) gives
        the elements of frame i."""
        out = []
        n = len(self.frames)
        for i, f in enumerate(self.frames):
            flags = [k == i for k in range(n)]
            if self.hidden(flags):
                continue
            els = draw(i, f)
            if not els:
                continue
            op, an = self.visible(flags)
            out.append(f"<g{op}>{an}{''.join(els)}</g>")
        return out

    def stack(self, x, y):
        def draw(i, f):
            if not f["stack"]:
                return []
            els = [f'<text class="ts" x="{x}" y="{y}">{escape(self.trace["stacklabel"])}</text>']
            for d, s in enumerate(f["stack"]):
                els.append(f'<text class="tm" x="{x + 14 * d}" y="{y + 18 * (d + 1)}">{escape(s)}</text>')
            return els

        return self.per_frame(draw)

    def results(self):
        def draw(i, f):
            els = []
            for lab, root in f.get("result") or []:
                if root:
                    x, y = self.pos[i][root]
                    els.append(f'<text class="tb" x="{x:.1f}" y="{y - self.nh / 2 - 10:.1f}" text-anchor="middle">{lab}</text>')
            return els

        return self.per_frame(draw)

    def legend(self, x, y):
        out = []
        for col, lab in self.trace["legend"]:
            out.append(f'<rect class="{CLASS[col]}" x="{x}" y="{y - 12}" width="14" height="14" rx="3"/>')
            out.append(f'<text class="ts" x="{x + 20}" y="{y}">{escape(lab)}</text>')
            x += 26 + 7 * len(lab)
        return out

    def depth(self):
        return max(y for p in self.pos for _, y in p.values())

    def right(self):
        return max(x for p in self.pos for x, _ in p.values()) + NW / 2


def svg(w, h, title, body):
    return "\n".join(
        [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
         f'role="img" aria-label="{escape(title)}">', f"<title>{escape(title)}</title>", STYLE, *body, "</svg>"]
    ) + "\n"


def animation(trace, code):
    """The animation: treap, code panel, stack, caption."""
    p = Picture(trace)
    code_x = p.right() + 40
    # wide enough for the longest line: 12.5px monospace is about 7.6px a char
    w = code_x + max(470, 22 + 7.6 * max(len(l) for l in code) + 24)
    stack_y = p.depth() + 70
    stack_h = 18 * (max(len(f["stack"]) for f in p.frames) + 1)
    h = max(64 + LH * len(code) + 20, stack_y + stack_h + 20) + 70
    body = [f'<text class="tb" x="20" y="28">{escape(trace["title"])}</text>']
    body += p.edges() + p.nodes_svg() + p.results()

    # code panel and the highlight
    y0 = 64
    body.append(f'<rect class="pn" x="{code_x - 10}" y="{y0 - LH - 4}" width="{w - code_x}" height="{LH * len(code) + 16}" rx="6"/>')
    spans = []
    for f in p.frames:
        a, b = find_lines(code, f["lines"][0])
        spans.append((a, b))
    ya, yan = p.anim("y", [f"{y0 - LH + 4 + LH * a:.1f}" for a, _ in spans])
    ha, han = p.anim("height", [f"{LH * (b - a + 1):.1f}" for a, b in spans])
    body.append(f'<rect class="hl" x="{code_x - 6}" width="{w - code_x - 8}" rx="3"{ya}{ha}>{yan}{han}</rect>')
    for i, l in enumerate(code):
        body.append(f'<text class="tmd" x="{code_x + 12}" y="{y0 + LH * i}" text-anchor="end">{i + 1}</text>')
        body.append(f'<text class="tm" x="{code_x + 22}" y="{y0 + LH * i}">{escape(l)}</text>')

    body += p.stack(20, stack_y)
    body += p.legend(20, h - 52)
    n = len(p.frames)
    body += p.per_frame(lambda i, f: [f'<text class="t" x="20" y="{h - 22}">{i + 1}/{n}  {escape(f["caption"])}</text>'])
    return svg(w, h, trace["title"] + ", animated", body)


def step_picture(trace, i):
    """Frame i: the treap, the call stack and the legend."""
    p = Picture(trace, frame=i, y0=60)
    w = max(p.right() + 30, 560)
    stack_y = p.depth() + 30 + 30
    stack_h = 18 * (max(len(f["stack"]) for f in p.frames) + 1)
    h = stack_y + stack_h + 40
    body = p.edges() + p.nodes_svg() + p.results() + p.stack(20, stack_y) + p.legend(20, h - 14)
    return svg(w, h, f'{trace["title"]}, step {i + 1} of {len(p.frames)}', body)


def step_code(code, full, frame):
    """The code lines of a frame, from the full source with comments."""
    a, b = find_lines(code, frame["lines"][0])
    lines = code[a : b + 1]
    if a == 0:
        return None  # the signature: no excerpt
    head = lines[0].strip()
    if head.startswith("case ") or head == "default:":
        # a case alone says little: show the switch above it
        sw = max(i for i in range(a) if code[i].strip().startswith("switch "))
        lines = [code[sw]] + (["    // ..."] if sw + 1 < a else []) + lines
        ind = len(code[sw]) - len(code[sw].lstrip())
        lines[1:] = [(" " * ind + l.strip()) if l.strip().startswith(("case ", "default:", "// ...")) else l
                     for l in lines[1:]]
    return "\n".join(dedent(lines))
