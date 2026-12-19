package interval

// This file is not part of package interval. It lives in the wiki
// repository, in tools/, and is copied into a checkout of interval to
// record the steps of split for the animation in the wiki:
//
//	cp trace_split_test.go ../interval/
//	cd ../interval && TRACE_OUT=/tmp/split.json go test -run TestTraceSplit .
//
// traceSplit is a copy of split that records a frame at every step. The
// test checks that it produces exactly the same treaps as the real split,
// so the animation can't drift away from the code.

import (
	"encoding/json"
	"fmt"
	"os"
	"testing"
)

type trNode = node[struct{}]

type trFrame struct {
	Lines   []string             `json:"lines"` // code lines to highlight, as unique substrings
	Cur     string               `json:"cur"`   // current node, "" for none
	Stack   []string             `json:"stack"` // call stack, outermost first
	Ptr     map[string][2]string `json:"ptr"`   // left and right child per node
	MaxHi   map[string]uint64    `json:"maxhi"`
	Color   map[string]string    `json:"color"` // before, after, mid
	Caption string               `json:"caption"`
	Result  []string             `json:"result,omitempty"` // left, mid, right roots at the end
}

type trTracer struct {
	all    []*trNode
	stack  []string
	color  map[string]string
	frames []trFrame
}

func trID(n *trNode) string {
	if n == nil {
		return ""
	}
	return fmt.Sprintf("%d-%d", n.lo.Lo, n.hi.Lo)
}

func (t *trTracer) snap(cur *trNode, caption string, lines ...string) {
	f := trFrame{
		Lines:   lines,
		Cur:     trID(cur),
		Stack:   append([]string(nil), t.stack...),
		Ptr:     map[string][2]string{},
		MaxHi:   map[string]uint64{},
		Color:   map[string]string{},
		Caption: caption,
	}
	for _, n := range t.all {
		f.Ptr[trID(n)] = [2]string{trID(n.left), trID(n.right)}
		f.MaxHi[trID(n)] = n.maxHi.Lo
	}
	for k, v := range t.color {
		f.Color[k] = v
	}
	t.frames = append(t.frames, f)
}

func (t *trTracer) trPaint(n *trNode, c string) {
	if n == nil {
		return
	}
	t.color[trID(n)] = c
	t.trPaint(n.left, c)
	t.trPaint(n.right, c)
}

func trKey(n *trNode) string { return fmt.Sprintf("[%d, %d]", n.lo.Lo, n.hi.Lo) }

// traceSplit is split with frames, in place (the zero writer).
func (t *trTracer) traceSplit(n *trNode, lo, hi Uint128) (left, mid, right *trNode) {
	if n == nil {
		return nil, nil, nil
	}
	t.stack = append(t.stack, trID(n))
	defer func() { t.stack = t.stack[:len(t.stack)-1] }()

	k := fmt.Sprintf("[%d, %d]", lo.Lo, hi.Lo)
	switch c := cmpKey(n.lo, n.hi, lo, hi); {
	case c < 0:
		t.trPaint(n, "before")
		t.trPaint(n.right, "")
		t.snap(n, fmt.Sprintf("%s sorts before the key %s: it stays in the left part, with its left subtree", trKey(n), k),
			"case c < 0:")
		t.snap(n.right, fmt.Sprintf("the cut runs through the right subtree of %s: split it", trKey(n)),
			"left, mid, right = split(n.right, lo, hi, w)")
		left, mid, right = t.traceSplit(n.right, lo, hi)
		n.right = left
		t.snap(n, fmt.Sprintf("the part before the key becomes the new right child of %s, its maxHi %d is out of date now", trKey(n), n.maxHi.Lo),
			"n.right = left")
		n.recalc()
		t.snap(n, fmt.Sprintf("recalc sets maxHi of %s to %d, return it as the left part", trKey(n), n.maxHi.Lo),
			"n.recalc()\n\t\treturn n, mid, right")
		return n, mid, right
	case c > 0:
		t.trPaint(n, "after")
		t.trPaint(n.left, "")
		t.snap(n, fmt.Sprintf("%s sorts after the key %s: it stays in the right part, with its right subtree", trKey(n), k),
			"case c > 0:")
		t.snap(n.left, fmt.Sprintf("the cut runs through the left subtree of %s: split it", trKey(n)),
			"left, mid, right = split(n.left, lo, hi, w)")
		left, mid, right = t.traceSplit(n.left, lo, hi)
		n.left = right
		t.snap(n, fmt.Sprintf("the part after the key becomes the new left child of %s, its maxHi %d is out of date now", trKey(n), n.maxHi.Lo),
			"n.left = right")
		n.recalc()
		t.snap(n, fmt.Sprintf("recalc sets maxHi of %s to %d, return it as the right part", trKey(n), n.maxHi.Lo),
			"n.recalc()\n\t\treturn left, mid, n")
		return left, mid, n
	default:
		t.color[trID(n)] = "mid"
		t.trPaint(n.left, "before")
		t.trPaint(n.right, "after")
		t.snap(n, fmt.Sprintf("%s is the key: its left subtree is all before, its right subtree all after it", trKey(n)),
			"default:")
		left, right = n.left, n.right
		n.left, n.right = nil, nil
		t.snap(n, "cut the key node loose, its subtrees are the two parts",
			"left, right = n.left, n.right\n\t\tn.left, n.right = nil, nil")
		n.recalc()
		t.snap(n, "recalc: maxHi of the lone key node is its own hi; return the three parts",
			"n.recalc()\n\t\treturn left, n, right")
		return left, n, right
	}
}

// trExample builds the trExample treap with fixed priorities, so that the
// pictures don't depend on the random seed.
func trExample() (root *trNode, all []*trNode) {
	type spec struct {
		lo, hi uint64
		prio   uint32
	}
	for _, s := range []spec{
		{0, 30, 80},
		{5, 20, 60},
		{10, 15, 35},
		{22, 40, 90},
		{25, 30, 30},
		{45, 95, 50},
		{50, 55, 20},
		{70, 90, 70},
		{72, 75, 40},
	} {
		n := newNode(Uint128{0, s.lo}, Uint128{0, s.hi}, struct{}{})
		n.prio = s.prio
		all = append(all, n)
		root = insert(root, n, writer[struct{}]{})
	}
	return root, all
}

func trShape(n *trNode) string {
	if n == nil {
		return "."
	}
	return fmt.Sprintf("(%s %s p%d max%d n%d %s)", trShape(n.left), trID(n), n.prio, n.maxHi.Lo, n.count, trShape(n.right))
}

func TestTraceSplit(t *testing.T) {
	lo, hi := Uint128{0, 45}, Uint128{0, 95}

	// the real split
	root, _ := trExample()
	t.Logf("treap: %s", trShape(root))
	wl, wm, wr := split(root, lo, hi, writer[struct{}]{})

	// the traced copy
	root, all := trExample()
	tr := &trTracer{all: all, color: map[string]string{}}
	tr.snap(nil, fmt.Sprintf("split the treap at the key [%d, %d]", lo.Lo, hi.Lo), "func split")
	l, m, r := tr.traceSplit(root, lo, hi)
	f := tr.frames[len(tr.frames)-1]
	tr.snap(nil, "the result: everything before the key, the key, everything after it", "func split")
	tr.frames[len(tr.frames)-1].Result = []string{trID(l), trID(m), trID(r)}
	_ = f

	if trShape(l) != trShape(wl) || trShape(m) != trShape(wm) || trShape(r) != trShape(wr) {
		t.Fatalf("traced split differs from split:\n%s %s %s\n%s %s %s",
			trShape(l), trShape(m), trShape(r), trShape(wl), trShape(wm), trShape(wr))
	}
	t.Logf("left %s\nmid %s\nright %s", trShape(l), trShape(m), trShape(r))

	out := map[string]any{
		"key": []uint64{lo.Lo, hi.Lo},
		"nodes": func() (ns []map[string]any) {
			for _, n := range all {
				ns = append(ns, map[string]any{"id": trID(n), "lo": n.lo.Lo, "hi": n.hi.Lo, "prio": n.prio})
			}
			return
		}(),
		"frames": tr.frames,
	}
	if p := os.Getenv("TRACE_OUT"); p != "" {
		b, _ := json.MarshalIndent(out, "", " ")
		if err := os.WriteFile(p, b, 0o644); err != nil {
			t.Fatal(err)
		}
	}
}
