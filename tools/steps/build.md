The nodes, in sort order
The nine leaves of the example arrive in sort order, dashed below: not
built yet. Their priorities decide everything that follows. `maxHi` is
shown as unknown: while the shape grows it isn't kept up to date, `build`
computes it once at the end. The spine, the path from the root always to
the right, is empty.
%%
[0, 30]: the first node
The first node is the whole treap so far: the root, and the whole spine.
%%
[5, 20] goes below [0, 30]
`[5, 20]` sorts after everything built so far, so it belongs on the right
spine. Its priority, 60, is lower than that of the spine end, `[0, 30]`
with 80, so nothing is popped: it becomes the right child of `[0, 30]`.
%%
[10, 15] goes below [5, 20]
The same again: priority 35 is lower than 60, `[10, 15]` becomes the
right child of the spine end and the new spine end.
%%
[22, 40] pops the whole spine
`[22, 40]` has the priority 90, higher than every node on the spine. The
heap order puts all of them below it: the loop pops `[10, 15]`, `[5, 20]`
and `[0, 30]`. The last one popped, `[0, 30]`, is the highest of them, and
still holds the other two below it.
%%
[22, 40] becomes the root
The popped chain sorts before `[22, 40]`, so `[0, 30]` with everything
below it becomes the left child of `[22, 40]`. The spine is empty, so
`[22, 40]` is the new root, and the spine is just `[22, 40]`.
%%
[25, 30] goes below [22, 40]
Priority 30 is lower than 90: right child of `[22, 40]`.
%%
[45, 95] pops [25, 30]
Priority 50 is higher than the 30 of the spine end `[25, 30]`, but lower
than the 90 of `[22, 40]`. Only `[25, 30]` is popped.
%%
[45, 95] takes [25, 30]
`[25, 30]` becomes the left child of `[45, 95]`, and `[45, 95]` the new
right child of `[22, 40]`, in the place of `[25, 30]`.
%%
[50, 55] goes below [45, 95]
Priority 20 is lower than 50: right child of `[45, 95]`.
%%
[70, 90] pops two nodes
Priority 70 is higher than 20 and 50: `[50, 55]` and `[45, 95]` are
popped, `[22, 40]` with 90 stays.
%%
[70, 90] takes [45, 95]
`[45, 95]`, with `[25, 30]` and `[50, 55]` below it, becomes the left child
of `[70, 90]`, and `[70, 90]` the right child of `[22, 40]`.
%%
[72, 75] goes below [70, 90]
Priority 40 is lower than 70: right child of `[70, 90]`. All nine nodes
are in place.
%%
recalcAll
The shape is final, but `maxHi` and `count` are not computed yet: every
node still holds the values it got as a leaf, its own `hi` and 1.
`recalcAll` walks the treap once, children before parents, and calls
`recalc` on every node: now `maxHi` is known everywhere, and the root
knows that `[45, 95]` reaches 95.
%%
The result
The same treap that nine inserts give, see [chapter 4](Treaps), built
without a single search and without a single split: every node was
pushed once and popped at most once.
