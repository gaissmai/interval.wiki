#!/usr/bin/env python3
"""Render the split animation and its steps as SVG.

Input: the trace written by trace_split_test.go (TRACE_OUT) and the source
of split in write.go of an interval checkout. Output: images/split.svg,
the animation, and images/split-step-NN.svg, one picture per step.

    python3 gen_split.py /tmp/split.json ../interval/write.go images/

The code in the pictures is read from write.go, the steps come from the
trace, so the pictures follow the code. Full-line comments are left out
of the code panel to keep it small.
"""

import json
import sys
from html import escape

# ---- timing, in seconds ----
HOLD = 2.8  # a step stands still
MOVE = 0.8  # transition to the next step
LAST = 5.0  # the result stands still before the loop starts again

# ---- layout ----
DX = 62  # horizontal distance of the nodes, by sort order
DY = 64  # vertical distance of the levels
NW, NH = 54, 34  # node box
TREE_X0 = 36  # x of the first node center
TREE_Y0 = 96  # y of the root center
GAP = 20  # extra space between the three parts of the result
CODE_X = 618  # left edge of the code panel
CODE_Y0 = 64  # baseline of the first code line
LH = 18  # code line height
W = 1080

STYLE = """
<style>
  .t  { font: 14px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #1f2328; }
  .tx { font: 11px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #59636e; }
  .ts { font: 12px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #59636e; }
  .tb { font: bold 14px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #1f2328; }
  .tn { font: bold 13px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #1f2328; }
  .tm { font: 12.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #1f2328; white-space: pre; }
  .tmd { font: 12.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #8c959f; }
  .ln { stroke: #59636e; stroke-width: 1.5; fill: none; }
  .ac { stroke: #0969da; stroke-width: 3; fill: none; }
  .bx { fill: #f6f8fa; stroke: #8c959f; stroke-width: 1.2; }
  .bxa { fill: #ddf4ff; stroke: #0969da; stroke-width: 1.5; }
  .bxh { fill: #dafbe1; stroke: #1a7f37; stroke-width: 2; }
  .bxw { fill: #fff8c5; stroke: #9a6700; stroke-width: 1.5; }
  .hl { fill: #fff8c5; stroke: #d4a72c; stroke-width: 1; }
  .pn { fill: none; stroke: #d0d7de; stroke-width: 1; }
  @media (prefers-color-scheme: dark) {
    .t, .tb, .tn, .tm { fill: #e6edf3; }
    .ts, .tx, .tmd { fill: #9198a1; }
    .ln { stroke: #9198a1; }
    .ac { stroke: #4493f8; }
    .bx { fill: #151b23; stroke: #6e7681; }
    .bxa { fill: #0d2a4a; stroke: #4493f8; }
    .bxh { fill: #12361f; stroke: #3fb950; }
    .bxw { fill: #3b2e00; stroke: #d29922; }
    .hl { fill: #3b2e00; stroke: #9a6700; }
    .pn { stroke: #3d444d; }
  }
</style>
"""

COLOR_CLASS = {"": "bx", "before": "bxa", "after": "bxw", "mid": "bxh"}


def split_source(path):
    """The lines of func split, without full-line comments."""
    lines = open(path).read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("func split["))
    end = next(i for i in range(start, len(lines)) if lines[i] == "}")
    code = [l for l in lines[start : end + 1] if not l.strip().startswith("//")]
    code = [l.replace("\t", "    ") for l in code]
    # the signature is too long for the panel: break it after lo, hi
    head, tail = code[0].split(" w writer", 1)
    return [head, "        w writer" + tail] + code[1:]


def find_lines(code, pattern):
    """The first and last index of the code lines matching pattern, a
    unique substring, or several lines separated by newlines."""
    parts = [p.strip() for p in pattern.split("\n")]
    hits = [
        i
        for i in range(len(code) - len(parts) + 1)
        if all(parts[j] in code[i + j] for j in range(len(parts)))
    ]
    if len(hits) != 1:
        sys.exit(f"pattern {pattern!r} matches {len(hits)} times in split")
    return hits[0], hits[0] + len(parts) - 1


def layout(trace):
    """The position of every node in every frame, and the parent edges."""
    order = sorted(trace["nodes"], key=lambda n: (n["lo"], -n["hi"]))
    rank = {n["id"]: i for i, n in enumerate(order)}
    ids = [n["id"] for n in order]

    pos, parent = [], []
    prev_y = {}
    for f in trace["frames"]:
        par = {}
        for p, (l, r) in f["ptr"].items():
            for c in (l, r):
                if c:
                    par[c] = p
        roots = [i for i in ids if i not in par]

        part = {}
        if f.get("result"):
            for k, root in enumerate(f["result"]):
                if root:
                    part[root] = k

        y = {}

        def walk(n, level, k):
            y[n] = level
            part.setdefault(n, k)
            for c in f["ptr"][n]:
                if c:
                    walk(c, level + 1, part[n])

        for r in roots:
            if f.get("result"):
                base = 0  # the result: all roots on top
            elif r in prev_y:
                base = prev_y[r]  # a detached part stays where it was
            else:
                base = 0
            walk(r, base, part.get(r, 0))

        fp = {}
        for n in ids:
            gap = GAP * part.get(n, 0) if f.get("result") else 0
            fp[n] = (TREE_X0 + DX * rank[n] + gap, TREE_Y0 + DY * y[n])
        pos.append(fp)
        parent.append(par)
        prev_y = y
    return ids, pos, parent


class Timeline:
    """Times of the frames: frame i stands still from start[i] to
    start[i]+hold[i], then moves to frame i+1, the last one to frame 0."""

    def __init__(self, n):
        self.n = n
        self.hold = [HOLD] * n
        self.hold[-1] = LAST
        self.start, t = [], 0.0
        for h in self.hold:
            self.start.append(t)
            t += h + MOVE
        self.dur = t

    def smooth(self, values):
        """keyTimes, values and keySplines for a value per frame that holds
        and then moves smoothly to the next frame's value."""
        kt, vs, ks = [], [], []
        for i, v in enumerate(values):
            kt += [self.start[i], self.start[i] + self.hold[i]]
            vs += [v, v]
        kt.append(self.dur)
        vs.append(values[0])
        for i in range(len(kt) - 1):
            ks.append("0 0 1 1" if i % 2 == 0 else "0.42 0 0.58 1")
        kt = ";".join(f"{t / self.dur:.5f}" for t in kt)
        return kt, ";".join(vs), ";".join(ks)

    def discrete(self, values):
        """keyTimes and values for a value per frame that switches at the
        beginning of the move into the frame."""
        kt = [0.0] + [self.start[i] - MOVE for i in range(1, self.n)]
        kt = ";".join(f"{t / self.dur:.5f}" for t in kt)
        return kt, ";".join(values)


class Renderer:
    def __init__(self, trace, code, frame=None):
        """frame None renders the animation, an index renders that frame."""
        self.trace, self.code, self.frame = trace, code, frame
        self.frames = trace["frames"]
        self.tl = Timeline(len(self.frames))
        self.ids, self.pos, self.parent = layout(trace)

    # ---- animation helpers: static value or animate element ----

    def attr_smooth(self, name, values):
        if self.frame is not None:
            return f' {name}="{values[self.frame]}"', ""
        kt, vs, ks = self.tl.smooth(values)
        anim = (
            f'<animate attributeName="{name}" dur="{self.tl.dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{kt}" values="{vs}" keySplines="{ks}"/>'
        )
        return f' {name}="{values[0]}"', anim

    def transform_smooth(self, values):
        if self.frame is not None:
            return f' transform="translate({values[self.frame]})"', ""
        kt, vs, ks = self.tl.smooth(values)
        anim = (
            f'<animateTransform attributeName="transform" type="translate" dur="{self.tl.dur:.2f}s" '
            f'repeatCount="indefinite" calcMode="spline" keyTimes="{kt}" values="{vs}" keySplines="{ks}"/>'
        )
        return f' transform="translate({values[0]})"', anim

    def visible(self, flags):
        """opacity attribute and animation for a per frame on/off flag."""
        vals = ["1" if f else "0" for f in flags]
        if self.frame is not None:
            return f' opacity="{vals[self.frame]}"', ""
        if len(set(vals)) == 1:
            return f' opacity="{vals[0]}"', ""
        kt, vs = self.tl.discrete(vals)
        anim = (
            f'<animate attributeName="opacity" dur="{self.tl.dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vs}"/>'
        )
        return f' opacity="{vals[0]}"', anim

    def skip_hidden(self, flags):
        """True if the element is invisible in the rendered frame."""
        return self.frame is not None and not flags[self.frame]

    # ---- parts of the picture ----

    def edges(self):
        out = []
        for c in self.ids:
            par = [p.get(c) for p in self.parent]
            flags = [bool(p) for p in par]
            if not any(flags) or self.skip_hidden(flags):
                continue
            # endpoints per frame; in a frame without the edge take the
            # parent of the nearest frame with one, but the positions of
            # this frame, so that an appearing edge moves with its nodes
            ends = []
            for i in range(len(par)):
                p = par[i]
                if not p:
                    later = [k for k in range(i, len(par)) if par[k]]
                    earlier = [k for k in range(i, -1, -1) if par[k]]
                    p = par[later[0] if later else earlier[0]]
                px, py = self.pos[i][p]
                cx, cy = self.pos[i][c]
                ends.append((px, py + NH / 2, cx, cy - NH / 2))
            a = ""
            anims = []
            for k, name in enumerate(("x1", "y1", "x2", "y2")):
                at, an = self.attr_smooth(name, [f"{e[k]:.1f}" for e in ends])
                a += at
                anims.append(an)
            op, an = self.visible(flags)
            anims.append(an)
            out.append(f'<line class="ln"{a}{op}>{"".join(anims)}</line>')
        return out

    def nodes(self):
        out = []
        by_id = {n["id"]: n for n in self.trace["nodes"]}
        for n in self.ids:
            tr, tan = self.transform_smooth([f"{p[n][0]:.1f},{p[n][1]:.1f}" for p in self.pos])
            g = [f"<g{tr}>{tan}"]

            # box, one per color, only the color of the frame is visible
            colors = [f["color"].get(n, "") for f in self.frames]
            for col in sorted(set(colors)):
                flags = [c == col for c in colors]
                if self.skip_hidden(flags):
                    continue
                op, an = self.visible(flags)
                g.append(
                    f'<rect class="{COLOR_CLASS[col]}" x="{-NW / 2}" y="{-NH / 2}" width="{NW}" '
                    f'height="{NH}" rx="6"{op}>{an}</rect>'
                )

            # ring around the current node
            flags = [f["cur"] == n for f in self.frames]
            if any(flags) and not self.skip_hidden(flags):
                op, an = self.visible(flags)
                g.append(
                    f'<rect class="ac" x="{-NW / 2 - 4}" y="{-NH / 2 - 4}" width="{NW + 8}" '
                    f'height="{NH + 8}" rx="9"{op}>{an}</rect>'
                )

            lo, hi = by_id[n]["lo"], by_id[n]["hi"]
            g.append(f'<text class="tn" x="0" y="-2" text-anchor="middle">{lo}–{hi}</text>')

            # maxHi, one text per value
            maxs = [f["maxhi"][n] for f in self.frames]
            for m in sorted(set(maxs)):
                flags = [x == m for x in maxs]
                if self.skip_hidden(flags):
                    continue
                op, an = self.visible(flags)
                g.append(f'<text class="tx" x="0" y="12" text-anchor="middle"{op}>maxHi {m}{an}</text>')

            g.append("</g>")
            out.append("".join(g))
        return out

    def code_panel(self):
        out = []
        y0 = CODE_Y0
        out.append(
            f'<rect class="pn" x="{CODE_X - 10}" y="{y0 - LH - 4}" width="{W - CODE_X}" '
            f'height="{LH * len(self.code) + 16}" rx="6"/>'
        )

        # highlight of the current lines
        spans = []
        for f in self.frames:
            first, last = find_lines(self.code, f["lines"][0])
            for extra in f["lines"][1:]:
                last = max(last, find_lines(self.code, extra)[1])
            if first == 0:
                last = max(last, 1)  # the signature has two lines
            spans.append((first, last))
        ys = [f"{y0 - LH + 4 + LH * a:.1f}" for a, _ in spans]
        hs = [f"{LH * (b - a + 1):.1f}" for a, b in spans]
        ya, yan = self.attr_smooth("y", ys)
        ha, han = self.attr_smooth("height", hs)
        out.append(
            f'<rect class="hl" x="{CODE_X - 6}" width="{W - CODE_X - 8}" rx="3"{ya}{ha}>{yan}{han}</rect>'
        )

        for i, line in enumerate(self.code):
            out.append(f'<text class="tm" x="{CODE_X + 22}" y="{y0 + LH * i}">{escape(line)}</text>')
            out.append(f'<text class="tmd" x="{CODE_X + 12}" y="{y0 + LH * i}" text-anchor="end">{i + 1}</text>')
        return out

    def overlays(self):
        """Caption and call stack, one group per frame."""
        out = []
        n = len(self.frames)
        stack_y = TREE_Y0 + DY * 4 + 4
        for i, f in enumerate(self.frames):
            flags = [k == i for k in range(n)]
            if self.skip_hidden(flags):
                continue
            op, an = self.visible(flags)
            g = [f"<g{op}>{an}"]
            g.append(f'<text class="t" x="20" y="{H - 22}">{i + 1}/{n}  {escape(f["caption"])}</text>')
            if f["stack"]:
                g.append(f'<text class="ts" x="20" y="{stack_y}">call stack</text>')
                for d, s in enumerate(f["stack"]):
                    lo, hi = s.split("-")
                    g.append(
                        f'<text class="tm" x="{20 + 14 * d}" y="{stack_y + 18 * (d + 1)}">'
                        f"split(n = [{lo}, {hi}])</text>"
                    )
            if f.get("result"):
                labels = ["left", "mid", "right"]
                for k, root in enumerate(f["result"]):
                    if root:
                        x, y = self.pos[i][root]
                        g.append(
                            f'<text class="tb" x="{x:.1f}" y="{y - NH / 2 - 10:.1f}" '
                            f'text-anchor="middle">{labels[k]}</text>'
                        )
            g.append("</g>")
            out.append("".join(g))
        return out

    def legend(self):
        out, x = [], 20
        for cls, text in (("bxa", "before the key"), ("bxh", "the key"), ("bxw", "after the key")):
            out.append(f'<rect class="{cls}" x="{x}" y="{H - 64}" width="14" height="14" rx="3"/>')
            out.append(f'<text class="ts" x="{x + 20}" y="{H - 52}">{text}</text>')
            x += 130
        return out

    def svg(self):
        key = self.trace["key"]
        title = f"split of a treap at the key [{key[0]}, {key[1]}]"
        if self.frame is not None:
            title += f", step {self.frame + 1} of {len(self.frames)}"
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="{escape(title)}">',
            f"<title>{escape(title)}</title>",
            STYLE,
            f'<text class="tb" x="20" y="28">split(n, lo, hi) with the key [{key[0]}, {key[1]}]</text>',
        ]
        parts += self.edges() + self.nodes() + self.code_panel() + self.overlays() + self.legend()
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


def main():
    trace_path, write_go, outdir = sys.argv[1:4]
    trace = json.load(open(trace_path))
    code = split_source(write_go)

    global H
    H = max(CODE_Y0 + LH * len(code) + 20, TREE_Y0 + DY * 4 + 80) + 70

    with open(f"{outdir}/split.svg", "w") as f:
        f.write(Renderer(trace, code).svg())
    for i in range(len(trace["frames"])):
        with open(f"{outdir}/split-step-{i + 1:02d}.svg", "w") as f:
            f.write(Renderer(trace, code, frame=i).svg())


if __name__ == "__main__":
    main()
