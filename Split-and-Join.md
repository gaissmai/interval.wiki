> **Applies to interval v0.11.0 and later.**

# Split and Join

**In short:** `split` cuts a treap at a key into three parts: everything
before the key, the key itself, and everything after it. `join` glues two
treaps back together whose keys don't interleave. Insert, delete and union
are built on these two operations: insert splits the subtree that the new
node takes over, delete joins the two subtrees of the removed node, union
splits one treap at the root of the other.

## Split

`split(n, lo, hi)` walks down from the root along the search path of the
key `[lo, hi]`. At every node it asks one question: does this node sort
before or after the key?

- **Before the key:** the node and its whole left subtree belong to the
  left part. Only its right subtree can still hold keys after the key, so
  the cut continues there.
- **After the key:** the mirror image. The node and its right subtree
  belong to the right part, the cut continues in its left subtree.
- **The key itself:** its left subtree is the rest of the left part, its
  right subtree the rest of the right part. The walk ends.

On the way back up, every node takes the piece that the recursive call
returned for its side as its new child, and `recalc` updates its `maxHi`.
Between these two lines the `maxHi` of the node is out of date for a
moment; that is why `recalc` follows every change of a child.

The animation runs `split` on a treap of nine intervals, with the key
`[45, 95]`. The code panel shows the real code of `split`, without its
comments; the highlighted lines are the ones that run.

![split of a treap at the key [45, 95], animated](images/split.svg)

Notice what does *not* happen: every node on the search path is compared
with the key only once, no subtree off the path is visited, and no
priority is looked at.
The parts keep the heap order of the priorities, because every node keeps
the nodes below it that it had before, or loses some of them. A split
costs one walk down and one walk back up the search path, O(log n) in
expectation.

<details>
<summary><b>Step by step</b>, the same 13 steps as still pictures</summary>

![step 1](images/split-step-01.svg)
![step 2](images/split-step-02.svg)
![step 3](images/split-step-03.svg)
![step 4](images/split-step-04.svg)
![step 5](images/split-step-05.svg)
![step 6](images/split-step-06.svg)
![step 7](images/split-step-07.svg)
![step 8](images/split-step-08.svg)
![step 9](images/split-step-09.svg)
![step 10](images/split-step-10.svg)
![step 11](images/split-step-11.svg)
![step 12](images/split-step-12.svg)
![step 13](images/split-step-13.svg)

</details>

## Join

*Follows in the same style.*

---

The pictures are generated from the code: `tools/trace_split_test.go`
records the steps of `split` on the example and checks that they lead to
exactly the same treaps as the real `split`; `tools/gen_split.py` renders
the animation and the steps. See `tools/README.md`.
