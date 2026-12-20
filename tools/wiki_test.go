package interval

// This file is not part of package interval. It lives in the wiki
// repository, in tools/, and is copied into a checkout of interval to
// export the example treaps and the traces of the algorithms as JSON,
// see tools/README.md:
//
//	cp tools/wiki_test.go ../interval/
//	(cd ../interval && WIKI_OUT=/tmp/wiki go test -run TestWiki . ; rm wiki_test.go)
//
// The treaps are built by the real insert, with fixed priorities instead
// of the hashes, so the pictures don't depend on the random seed.
//
// A trace is recorded by a copy of the algorithm that takes a snapshot at
// every step. Every test checks that the copy gives exactly the same
// treaps as the real algorithm, so the pictures can't drift away from the
// code: if the code changes, the test fails until the copy follows.

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"testing"
)

type wkNodeT = node[struct{}]

type wkSpec struct {
	lo, hi uint64
	prio   uint32
}

// wkExample is the example treap of the wiki: nine intervals with small
// priorities for readability.
var wkExample = []wkSpec{
	{0, 30, 80},
	{5, 20, 60},
	{10, 15, 35},
	{22, 40, 90},
	{25, 30, 30},
	{45, 95, 50},
	{50, 55, 20},
	{70, 90, 70},
	{72, 75, 40},
}

func wkLeaf(s wkSpec) *wkNodeT {
	n := newNode(Uint128{0, s.lo}, Uint128{0, s.hi}, struct{}{})
	n.prio = s.prio
	return n
}

// wkBuild inserts the specs one by one and returns the root and all nodes.
func wkBuild(specs []wkSpec) (*wkNodeT, []*wkNodeT) {
	var root *wkNodeT
	var all []*wkNodeT
	for _, s := range specs {
		n := wkLeaf(s)
		all = append(all, n)
		root = insert(root, n, writer[struct{}]{})
	}
	return root, all
}

func wkID(n *wkNodeT) string {
	if n == nil {
		return ""
	}
	return fmt.Sprintf("%d,%d", n.lo.Lo, n.hi.Lo)
}

func wkKey(n *wkNodeT) string {
	if n == nil {
		return "nil"
	}
	return fmt.Sprintf("[%d, %d]", n.lo.Lo, n.hi.Lo)
}

// wkShape is a canonical text of a treap, to compare two treaps.
func wkShape(n *wkNodeT) string {
	if n == nil {
		return "."
	}
	return fmt.Sprintf("(%s %s p%d m%d c%d %s)", wkShape(n.left), wkID(n), n.prio, n.maxHi.Lo, n.count, wkShape(n.right))
}

func wkWrite(t *testing.T, name string, v any) {
	t.Helper()
	dir := os.Getenv("WIKI_OUT")
	if dir == "" {
		t.Skip("WIKI_OUT not set")
	}
	b, err := json.MarshalIndent(v, "", " ")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, name), b, 0o644); err != nil {
		t.Fatal(err)
	}
}

// ---- export of a treap ----

type wkNodeJSON struct {
	ID    string `json:"id"`
	Lo    uint64 `json:"lo"`
	Hi    uint64 `json:"hi"`
	Prio  uint32 `json:"prio"`
	MaxHi uint64 `json:"maxhi"`
	Count uint32 `json:"count"`
	Left  string `json:"left"`
	Right string `json:"right"`
}

func wkNodes(root *wkNodeT) (out []wkNodeJSON) {
	var walk func(n *wkNodeT)
	walk = func(n *wkNodeT) {
		if n == nil {
			return
		}
		walk(n.left)
		out = append(out, wkNodeJSON{wkID(n), n.lo.Lo, n.hi.Lo, n.prio, n.maxHi.Lo, n.count, wkID(n.left), wkID(n.right)})
		walk(n.right)
	}
	walk(root)
	return out
}

func TestWikiExample(t *testing.T) {
	root, _ := wkBuild(wkExample)

	// the shape must not depend on the order of the inserts
	rev := make([]wkSpec, len(wkExample))
	for i, s := range wkExample {
		rev[len(rev)-1-i] = s
	}
	r2, _ := wkBuild(rev)
	if wkShape(root) != wkShape(r2) {
		t.Fatal("shape depends on the insert order")
	}

	wkWrite(t, "example.json", map[string]any{"root": wkID(root), "nodes": wkNodes(root)})
}

// ---- traces ----

type wkFrame struct {
	Lines   []string             `json:"lines"`   // code lines to highlight, unique substrings
	Cur     []string             `json:"cur"`     // the current nodes
	Stack   []string             `json:"stack"`   // call stack, outermost first
	Ptr     map[string][2]string `json:"ptr"`     // left and right child per node
	MaxHi   map[string]uint64    `json:"maxhi"`   // maxHi per node
	Color   map[string]string    `json:"color"`   // color per node
	Caption string               `json:"caption"` // one line for the animation
	Result  [][2]string          `json:"result,omitempty"`
	Park    []string             `json:"park,omitempty"` // nodes drawn below the treap

	// HideMaxHi: maxHi is not computed yet in this frame, the pictures
	// show it as unknown
	HideMaxHi bool `json:"hidemaxhi,omitempty"`
}

type wkTracer struct {
	fn         string   // the traced function
	stackLabel string   // heading of the stack, default "call stack"
	show       []string // what the boxes show: "maxhi" (default), "prio"
	all        []*wkNodeT
	stack      []string
	color      map[string]string
	frames     []wkFrame
}

func (t *wkTracer) snap(caption string, lines string, cur ...*wkNodeT) {
	f := wkFrame{
		Lines:   []string{lines},
		Stack:   append([]string(nil), t.stack...),
		Ptr:     map[string][2]string{},
		MaxHi:   map[string]uint64{},
		Color:   map[string]string{},
		Caption: caption,
	}
	for _, n := range cur {
		if n != nil {
			f.Cur = append(f.Cur, wkID(n))
		}
	}
	for _, n := range t.all {
		f.Ptr[wkID(n)] = [2]string{wkID(n.left), wkID(n.right)}
		f.MaxHi[wkID(n)] = n.maxHi.Lo
	}
	for k, v := range t.color {
		f.Color[k] = v
	}
	t.frames = append(t.frames, f)
}

func (t *wkTracer) paint(n *wkNodeT, c string) {
	if n == nil {
		return
	}
	t.color[wkID(n)] = c
	t.paint(n.left, c)
	t.paint(n.right, c)
}

// stale describes maxHi of n after a change of its children, before recalc.
func stale(n *wkNodeT) string {
	c := *n
	c.recalc()
	if c.maxHi == n.maxHi {
		return fmt.Sprintf("its maxHi %d is still right", n.maxHi.Lo)
	}
	return fmt.Sprintf("its maxHi %d is out of date now", n.maxHi.Lo)
}

// recalced describes maxHi of n after recalc, old is the value before.
func recalced(n *wkNodeT, old uint64) string {
	if n.maxHi.Lo == old {
		return fmt.Sprintf("recalc keeps maxHi of %s at %d", wkKey(n), old)
	}
	return fmt.Sprintf("recalc sets maxHi of %s to %d", wkKey(n), n.maxHi.Lo)
}

func (t *wkTracer) push(call string) { t.stack = append(t.stack, call) }
func (t *wkTracer) pop()             { t.stack = t.stack[:len(t.stack)-1] }

func (t *wkTracer) write(tb *testing.T, name string, legend [][2]string, title string) {
	wkWrite(tb, name, map[string]any{
		"fn":         t.fn,
		"stacklabel": t.stackLabel,
		"show":       t.show,
		"title":      title,
		"legend":     legend,
		"nodes": func() (ns []map[string]any) {
			for _, n := range t.all {
				ns = append(ns, map[string]any{"id": wkID(n), "lo": n.lo.Lo, "hi": n.hi.Lo, "prio": n.prio})
			}
			return
		}(),
		"frames": t.frames,
	})
}

// ---- split ----

// traceSplit is split with snapshots, in place.
func (t *wkTracer) traceSplit(n *wkNodeT, lo, hi Uint128) (left, mid, right *wkNodeT) {
	if n == nil {
		return nil, nil, nil
	}
	t.push(fmt.Sprintf("split(n = %s)", wkKey(n)))
	defer t.pop()

	k := fmt.Sprintf("[%d, %d]", lo.Lo, hi.Lo)
	switch c := cmpKey(n.lo, n.hi, lo, hi); {
	case c < 0:
		t.paint(n, "before")
		t.paint(n.right, "")
		t.snap(fmt.Sprintf("%s sorts before the key %s: it stays in the left part, with its left subtree", wkKey(n), k),
			"case c < 0:", n)
		t.snap(fmt.Sprintf("the cut runs through the right subtree of %s: split it", wkKey(n)),
			"left, mid, right = split(n.right, lo, hi, w)", n.right)
		left, mid, right = t.traceSplit(n.right, lo, hi)
		n.right = left
		t.snap(fmt.Sprintf("the part before the key becomes the new right child of %s, %s", wkKey(n), stale(n)),
			"n.right = left", n)
		old := n.maxHi.Lo
		n.recalc()
		t.snap(recalced(n, old)+", return it as the left part",
			"n.recalc()\nreturn n, mid, right", n)
		return n, mid, right
	case c > 0:
		t.paint(n, "after")
		t.paint(n.left, "")
		t.snap(fmt.Sprintf("%s sorts after the key %s: it stays in the right part, with its right subtree", wkKey(n), k),
			"case c > 0:", n)
		t.snap(fmt.Sprintf("the cut runs through the left subtree of %s: split it", wkKey(n)),
			"left, mid, right = split(n.left, lo, hi, w)", n.left)
		left, mid, right = t.traceSplit(n.left, lo, hi)
		n.left = right
		t.snap(fmt.Sprintf("the part after the key becomes the new left child of %s, %s", wkKey(n), stale(n)),
			"n.left = right", n)
		old := n.maxHi.Lo
		n.recalc()
		t.snap(recalced(n, old)+", return it as the right part",
			"n.recalc()\nreturn left, mid, n", n)
		return left, mid, n
	default:
		t.color[wkID(n)] = "mid"
		t.paint(n.left, "before")
		t.paint(n.right, "after")
		t.snap(fmt.Sprintf("%s is the key: its left subtree is all before, its right subtree all after it", wkKey(n)),
			"default:", n)
		left, right = n.left, n.right
		n.left, n.right = nil, nil
		t.snap("cut the key node loose, its subtrees are the two parts",
			"left, right = n.left, n.right\nn.left, n.right = nil, nil", n)
		n.recalc()
		t.snap("recalc: maxHi of the lone key node is its own hi; return the three parts",
			"n.recalc()\nreturn left, n, right", n)
		return left, n, right
	}
}

var wkSplitKey = [2]uint64{45, 95}

func TestWikiSplit(t *testing.T) {
	lo, hi := Uint128{0, wkSplitKey[0]}, Uint128{0, wkSplitKey[1]}

	root, _ := wkBuild(wkExample)
	wl, wm, wr := split(root, lo, hi, writer[struct{}]{})

	root, all := wkBuild(wkExample)
	tr := &wkTracer{fn: "split", all: all, color: map[string]string{}}
	tr.snap(fmt.Sprintf("split the treap at the key [%d, %d]", lo.Lo, hi.Lo), "func split", root)
	l, m, r := tr.traceSplit(root, lo, hi)
	tr.snap("the result: everything before the key, the key, everything after it", "func split")
	tr.frames[len(tr.frames)-1].Result = [][2]string{{"left", wkID(l)}, {"mid", wkID(m)}, {"right", wkID(r)}}

	if wkShape(l) != wkShape(wl) || wkShape(m) != wkShape(wm) || wkShape(r) != wkShape(wr) {
		t.Fatalf("traced split differs from split:\n%s %s %s\n%s %s %s",
			wkShape(l), wkShape(m), wkShape(r), wkShape(wl), wkShape(wm), wkShape(wr))
	}
	tr.write(t, "split.json", [][2]string{{"before", "before the key"}, {"mid", "the key"}, {"after", "after the key"}},
		fmt.Sprintf("split(n, lo, hi) with the key [%d, %d]", lo.Lo, hi.Lo))
}

// ---- join ----

// traceJoin is join with snapshots, in place.
func (t *wkTracer) traceJoin(a, b *wkNodeT) *wkNodeT {
	t.push(fmt.Sprintf("join(a = %s, b = %s)", wkKey(a), wkKey(b)))
	defer t.pop()

	if a == nil {
		t.snap(fmt.Sprintf("a is empty: the result is b, %s", wkKey(b)), "if a == nil {\nreturn b", b)
		return b
	}
	if b == nil {
		t.snap(fmt.Sprintf("b is empty: the result is a, %s", wkKey(a)), "if b == nil {\nreturn a", a)
		return a
	}

	if above(a, b) {
		t.snap(fmt.Sprintf("%s has the higher priority, %d > %d: it is the root of the result", wkKey(a), a.prio, b.prio),
			"if above(a, b) {", a, b)
		t.snap(fmt.Sprintf("b sorts after a and its left subtree: join b with the right subtree of %s", wkKey(a)),
			"a.right = join(a.right, b, w)", a.right, b)
		r := t.traceJoin(a.right, b)
		a.right = r
		t.snap(fmt.Sprintf("the joined treap becomes the right child of %s, %s", wkKey(a), stale(a)),
			"a.right = join(a.right, b, w)", a)
		old := a.maxHi.Lo
		a.recalc()
		t.snap(recalced(a, old)+", return it",
			"a.recalc()\nreturn a", a)
		return a
	}

	t.snap(fmt.Sprintf("%s has the higher priority, %d > %d: it is the root of the result", wkKey(b), b.prio, a.prio),
		"if above(a, b) {", a, b)
	t.snap(fmt.Sprintf("a sorts before b and its right subtree: join a with the left subtree of %s", wkKey(b)),
		"b.left = join(a, b.left, w)", a, b.left)
	l := t.traceJoin(a, b.left)
	b.left = l
	t.snap(fmt.Sprintf("the joined treap becomes the left child of %s, %s", wkKey(b), stale(b)),
		"b.left = join(a, b.left, w)", b)
	old := b.maxHi.Lo
	b.recalc()
	t.snap(recalced(b, old)+", return it",
		"b.recalc()\nreturn b", b)
	return b
}

func TestWikiJoin(t *testing.T) {
	key := func() (Uint128, Uint128) { return Uint128{0, wkSplitKey[0]}, Uint128{0, wkSplitKey[1]} }

	// the parts of the split, joined again without the key
	root, _ := wkBuild(wkExample)
	lo, hi := key()
	wl, _, wr := split(root, lo, hi, writer[struct{}]{})
	want := join(wl, wr, writer[struct{}]{})

	root, all := wkBuild(wkExample)
	l, m, r := split(root, lo, hi, writer[struct{}]{})
	var rest []*wkNodeT
	for _, n := range all {
		if n != m {
			rest = append(rest, n)
		}
	}
	tr := &wkTracer{fn: "join", show: []string{"prio", "maxhi"}, all: rest, color: map[string]string{}}
	tr.paint(l, "before")
	tr.paint(r, "after")
	tr.snap(fmt.Sprintf("join a = %s and b = %s, all of a sorts before all of b", wkKey(l), wkKey(r)), "func join", l, r)
	got := tr.traceJoin(l, r)
	tr.snap("the result: one treap, in search tree order and in heap order", "func join")
	tr.frames[len(tr.frames)-1].Result = [][2]string{{"result", wkID(got)}}

	if wkShape(got) != wkShape(want) {
		t.Fatalf("traced join differs from join:\n%s\n%s", wkShape(got), wkShape(want))
	}
	tr.write(t, "join.json", [][2]string{{"before", "treap a"}, {"after", "treap b"}},
		"join(a, b), the parts of the split without the key")
}

// ---- lookup ----

// traceLookup is lookup with snapshots; it marks the visited nodes, the
// subtrees skipped by maxHi, and the result.
func (t *wkTracer) traceLookup(n *wkNodeT, lo, hi Uint128) *wkNodeT {
	t.push(fmt.Sprintf("lookup(n = %s)", wkKey(n)))
	defer t.pop()
	for n != nil {
		t.color[wkID(n)] = "before"
		if less(n.maxHi, hi) {
			t.paint(n, "skip")
			t.snap(fmt.Sprintf("maxHi of %s is %d < %d: no interval in this subtree reaches %d, skip it", wkKey(n), n.maxHi.Lo, hi.Lo, hi.Lo),
				"if less(n.maxHi, hi) {\nreturn nil", n)
			return nil
		}
		t.snap(fmt.Sprintf("maxHi of %s is %d >= %d: an interval below may cover q", wkKey(n), n.maxHi.Lo, hi.Lo),
			"if less(n.maxHi, hi) {", n)

		c := cmpKey(n.lo, n.hi, lo, hi)
		if c > 0 {
			t.snap(fmt.Sprintf("%s sorts after q: it and its right subtree can't cover q, go left", wkKey(n)),
				"if c > 0 {", n)
			n = n.left
			continue
		}
		if c == 0 {
			t.color[wkID(n)] = "mid"
			t.snap(fmt.Sprintf("%s is q itself: it covers q, and nothing after it can", wkKey(n)), "if c == 0 {\nreturn n", n)
			return n
		}

		t.snap(fmt.Sprintf("%s sorts before q: the right subtree sorts after it, search there first", wkKey(n)),
			"if r := lookup(n.right, lo, hi); r != nil {", n, n.right)
		if r := t.traceLookup(n.right, lo, hi); r != nil {
			t.snap(fmt.Sprintf("the right subtree of %s found %s: that is the last covering interval", wkKey(n), wkKey(r)),
				"if r := lookup(n.right, lo, hi); r != nil {\nreturn r", n, r)
			return r
		}
		if n.covers(lo, hi) {
			t.color[wkID(n)] = "mid"
			t.snap(fmt.Sprintf("nothing in the right subtree, but %s covers q: it is the result", wkKey(n)),
				"if n.covers(lo, hi) {\nreturn n", n)
			return n
		}
		t.color[wkID(n)] = "after"
		t.snap(fmt.Sprintf("nothing in the right subtree, and %s doesn't cover q: %d < %d", wkKey(n), n.hi.Lo, hi.Lo),
			"if n.covers(lo, hi) {", n)
		t.snap(fmt.Sprintf("only the left subtree of %s is left, it sorts before %s", wkKey(n), wkKey(n)),
			"n = n.left\n}\nreturn nil", n, n.left)
		n = n.left
	}
	return nil
}

var wkLookupQ = [2]uint64{91, 93}

func TestWikiLookup(t *testing.T) {
	lo, hi := Uint128{0, wkLookupQ[0]}, Uint128{0, wkLookupQ[1]}
	root, all := wkBuild(wkExample)
	want := lookup(root, lo, hi)

	tr := &wkTracer{fn: "lookup", all: all, color: map[string]string{}}
	tr.snap(fmt.Sprintf("Lookup of q = [%d, %d]: the last interval in sort order that covers q", lo.Lo, hi.Lo), "func lookup", root)
	got := tr.traceLookup(root, lo, hi)
	tr.snap(fmt.Sprintf("the result is %s; the left subtree of the root was never visited", wkKey(got)), "func lookup")
	tr.frames[len(tr.frames)-1].Result = [][2]string{{"result", wkID(got)}}

	if got != want {
		t.Fatalf("traced lookup found %s, lookup %s", wkKey(got), wkKey(want))
	}
	tr.write(t, "lookup.json", [][2]string{{"before", "visited"}, {"after", "visited, doesn't cover q"}, {"skip", "skipped by maxHi"}, {"mid", "result"}},
		fmt.Sprintf("lookup(n, lo, hi) for q = [%d, %d]", lo.Lo, hi.Lo))
}

// ---- build ----

// traceBuild is build with snapshots. The stack shows the spine; the
// nodes not built yet are parked below the treap.
func (t *wkTracer) traceBuild(ns []*wkNodeT) *wkNodeT {
	park := map[string]bool{}
	for _, n := range ns {
		park[wkID(n)] = true
		t.color[wkID(n)] = "skip"
	}
	spineKeys := func(spine []*wkNodeT) []string {
		var out []string
		for _, s := range spine {
			out = append(out, wkKey(s))
		}
		return out
	}
	// snap colors the spine, the new node fresh and the parked nodes
	snap := func(spine []*wkNodeT, fresh *wkNodeT, caption, lines string, cur ...*wkNodeT) {
		for _, n := range ns {
			if !park[wkID(n)] {
				t.color[wkID(n)] = ""
			}
		}
		for _, s := range spine {
			t.color[wkID(s)] = "before"
		}
		if fresh != nil {
			t.color[wkID(fresh)] = "mid"
		}
		t.stack = spineKeys(spine)
		t.snap(caption, lines, cur...)
		f := &t.frames[len(t.frames)-1]
		for _, n := range ns {
			if park[wkID(n)] {
				f.Park = append(f.Park, wkID(n))
			}
		}
	}

	spine := make([]*wkNodeT, 0, 64)
	snap(spine, nil, "the nodes arrive in sort order, none is built yet; the spine is empty", "func build")
	for _, n := range ns {
		park[wkID(n)] = false
		var last *wkNodeT
		var popped []string
		for len(spine) > 0 && above(n, spine[len(spine)-1]) {
			last = spine[len(spine)-1]
			spine = spine[:len(spine)-1]
			popped = append(popped, wkKey(last))
		}
		if last != nil {
			snap(spine, n, fmt.Sprintf("%s has a higher priority than the end of the spine: pop %s", wkKey(n), joinKeys(popped)),
				"for len(spine) > 0 && above(n, spine[len(spine)-1]) {\nlast = spine[len(spine)-1]\nspine = spine[:len(spine)-1]", n, last)
		}
		n.left = last
		if len(spine) > 0 {
			spine[len(spine)-1].right = n
		}
		spine = append(spine, n)
		var caption string
		switch {
		case last != nil && len(spine) > 1:
			caption = fmt.Sprintf("%s takes %s as its left child and becomes the right child of %s", wkKey(n), wkKey(last), wkKey(spine[len(spine)-2]))
		case last != nil:
			caption = fmt.Sprintf("%s takes %s as its left child and becomes the new root", wkKey(n), wkKey(last))
		case len(spine) > 1:
			caption = fmt.Sprintf("%s has a lower priority than %s: it becomes its right child", wkKey(n), wkKey(spine[len(spine)-2]))
		default:
			caption = fmt.Sprintf("%s is the first node: the root, and the whole spine", wkKey(n))
		}
		snap(spine, n, caption, "n.left = last\nif len(spine) > 0 {\nspine[len(spine)-1].right = n\n}\nspine = append(spine, n)", n)
	}
	root := spine[0]
	recalcAll(root)
	snap(spine, nil, "all nodes are built; recalcAll sets maxHi and count, children before parents", "root := spine[0]\nrecalcAll(root)", root)
	return root
}

func joinKeys(ks []string) string {
	out := ""
	for i, k := range ks {
		if i > 0 {
			out += ", "
		}
		out += k
	}
	return out
}

func TestWikiBuild(t *testing.T) {
	leaves := func() []*wkNodeT {
		var ns []*wkNodeT
		for _, s := range wkExample {
			ns = append(ns, wkLeaf(s))
		}
		return ns // wkExample is in sort order
	}
	want := build(leaves())

	ns := leaves()
	tr := &wkTracer{fn: "build", stackLabel: "spine, root first", show: []string{"prio", "maxhi"}, all: ns, color: map[string]string{}}
	got := tr.traceBuild(ns)
	// before recalcAll, the last frame of traceBuild, maxHi isn't computed
	for i := range len(tr.frames) - 1 {
		tr.frames[i].HideMaxHi = true
	}
	tr.snap("the result: the same treap that the inserts give, built without a single search", "func build")
	tr.frames[len(tr.frames)-1].Result = [][2]string{{"result", wkID(got)}}

	if wkShape(got) != wkShape(want) {
		t.Fatalf("traced build differs from build:\n%s\n%s", wkShape(got), wkShape(want))
	}
	if r, _ := wkBuild(wkExample); wkShape(got) != wkShape(r) {
		t.Fatalf("build differs from the inserts:\n%s\n%s", wkShape(got), wkShape(r))
	}
	tr.write(t, "build.json", [][2]string{{"before", "on the spine"}, {"mid", "new node"}, {"skip", "not built yet"}},
		"build(ns): the example treap from its nodes in sort order")
}

// ---- persistence ----

// TestWikiPersist exports the example treap and a persistent insert into
// it: which nodes of the new version are copies, which are shared with
// the old one.
func TestWikiPersist(t *testing.T) {
	old, _ := wkBuild(wkExample)
	before := wkShape(old)
	oldNodes := map[*wkNodeT]bool{}
	var walk func(n *wkNodeT)
	walk = func(n *wkNodeT) {
		if n != nil {
			oldNodes[n] = true
			walk(n.left)
			walk(n.right)
		}
	}
	walk(old)

	fresh := wkLeaf(wkSpec{60, 65, 45})
	nu := insert(old, fresh, writer[struct{}]{persist: true})
	if wkShape(old) != before {
		t.Fatal("the persistent insert changed the old version")
	}

	kind := map[string]string{}
	var mark func(n *wkNodeT)
	mark = func(n *wkNodeT) {
		if n == nil {
			return
		}
		switch {
		case n == fresh:
			kind[wkID(n)] = "new"
		case oldNodes[n]:
			kind[wkID(n)] = "shared"
			return // all below is shared too
		default:
			kind[wkID(n)] = "copy"
		}
		mark(n.left)
		mark(n.right)
	}
	mark(nu)

	wkWrite(t, "persist.json", map[string]any{
		"old":  map[string]any{"root": wkID(old), "nodes": wkNodes(old)},
		"new":  map[string]any{"root": wkID(nu), "nodes": wkNodes(nu)},
		"kind": kind,
	})
}

// ---- dump ----

// TestWikiDump exports the dump of the example treap, with its fixed
// priorities, for chapter 10.
func TestWikiDump(t *testing.T) {
	var root *node[ival]
	for _, s := range wkExample {
		it := mk(0, s.lo, s.hi)
		n := &node[ival]{lo: it.lo, hi: it.hi, maxHi: it.hi, prio: s.prio, count: 1, item: it}
		root = insert(root, n, writer[ival]{})
	}
	tree := &Tree[ival]{roots: []*node[ival]{root}}
	wkWrite(t, "dump.json", tree.dumpString(dumpOptions[ival]{}))
}
