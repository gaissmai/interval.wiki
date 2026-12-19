The treap and the key
The example treap of [chapter 4](Treaps), cut at the key `[45, 95]`. Every
node shows its interval and its `maxHi`, the largest `hi` in its subtree,
see [chapter 6](Augmentation). The key decides at every node; the
priorities play no role in split.
%%
[22, 40] sorts before the key
`cmpKey` compares the root with the key: `[22, 40]` starts earlier, so it
sorts before the key. Its whole left subtree sorts before `[22, 40]`, so
before the key as well. All these nodes end up in the left part, blue.
Only the right subtree of `[22, 40]` can hold intervals on both sides of
the key.
%%
Cut through the right subtree
split calls itself on the right subtree of `[22, 40]`, the treap below
`[70, 90]`. The call stack below the tree shows the recursion: the call on
`[22, 40]` waits for the result.
%%
[70, 90] sorts after the key
`[70, 90]` starts after 45, so it and its whole right subtree belong to the
right part, yellow. The cut continues in its left subtree.
%%
Cut through the left subtree
split calls itself on `[45, 95]`, the left child of `[70, 90]`. The walk
down follows the search path of the key, exactly as a lookup of the key
would.
%%
The key itself
`[45, 95]` is the key. Everything in its left subtree sorts before it,
everything in its right subtree after it: `[25, 30]` is the rest of the
left part, `[50, 55]` the rest of the right part. The walk down ends here.
%%
Cut the key node loose
The key node gives up its children, they are the left and the right part
of this call. The nodes above still point to the key node: nothing has
been relinked yet.
%%
Return the three parts
`recalc` gives the lone key node its own `hi` as `maxHi`. The call returns
three treaps: left `[25, 30]`, mid `[45, 95]` and right `[50, 55]`. Now the
recursion unwinds, and every node on the search path takes the piece for
its side as its new child.
%%
[70, 90] takes the right part
Back in the call on `[70, 90]`, which sorts after the key: the part after
the key, `[50, 55]`, becomes its new left child, the pointer slides from
`[45, 95]` to `[50, 55]`. The `maxHi` of `[70, 90]` still says 95, the `hi`
of the key, which is no longer below it.
%%
Recalculate [70, 90]
`recalc` sets the `maxHi` of `[70, 90]` to 90, the largest `hi` left in its
subtree. `[70, 90]` with its subtree is the right part of this call; the
left part, `[25, 30]`, is passed up unchanged.
%%
[22, 40] takes the left part
Back in the outermost call: the part before the key, `[25, 30]`, becomes
the new right child of `[22, 40]`. `[70, 90]` is no longer below it, but
the `maxHi` of `[22, 40]` still says 95.
%%
Recalculate [22, 40]
`recalc` sets the `maxHi` of `[22, 40]` to 40, its own `hi`: nothing below
it reaches further any more. The outermost call returns `[22, 40]` as the
left part, the key, and `[70, 90]` as the right part.
%%
The result
Three treaps: everything before the key, the key, everything after it.
Each one is a valid treap, in search tree order and in heap order: every
node keeps only nodes that were below it before. split changed four
pointers and recalculated the three nodes on the search path; the rest of
the treap was never visited.
