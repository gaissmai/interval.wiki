Two treaps
join glues two treaps `a` and `b` together, where every interval of `a`
sorts before every interval of `b`. Here `a` and `b` are the left and the
right part of the split above, without the key: join puts the treap back
together, without `[45, 95]`. That is what a delete does, see below.
%%
[22, 40] wins
Both roots compete for the root of the result, and the higher priority
wins: `[22, 40]` with 90 against 70. All of `b` sorts after `a`, so `b`
belongs into the right subtree of `[22, 40]`. Its left subtree stays as it
is.
%%
Join b into the right subtree
join calls itself with the right subtree of `[22, 40]`, which is
`[25, 30]`, and `b`.
%%
[70, 90] wins
Now `[70, 90]` has the higher priority, 70 against 30, and becomes the root
of this join. `a` sorts before `b`, so `a` belongs into the left subtree of
`[70, 90]`.
%%
Join a into the left subtree
join calls itself with `[25, 30]` and the left subtree of `[70, 90]`,
which is `[50, 55]`.
%%
[25, 30] wins
`[25, 30]` wins, 30 against 20, and `[50, 55]` goes into its right
subtree.
%%
One treap is empty
`[25, 30]` has no right subtree, so the next call joins an empty treap
with `[50, 55]`.
%%
The other one is the result
If one treap is empty, the other one is the result. The recursion ends and
returns `[50, 55]`.
%%
[25, 30] takes the result
Back in the call on `[25, 30]` and `[50, 55]`: the result becomes the
right child of `[25, 30]`. For a moment `[50, 55]` has two parents,
`[70, 90]` still points to it. The `maxHi` of `[25, 30]` is out of date.
%%
Recalculate [25, 30]
`recalc` sets the `maxHi` of `[25, 30]` to 55, the `hi` of its new child.
%%
[70, 90] takes the result
Back in the call on `[25, 30]` and `[70, 90]`: the joined treap becomes the
left child of `[70, 90]`. `[50, 55]` has only one parent again, but now
`[25, 30]` has two: `[22, 40]` still points to it, until the outermost call
takes its result. The `maxHi` of `[70, 90]` is still right, nothing below
it reaches beyond 90.
%%
Recalculate [70, 90]
`recalc` keeps the `maxHi` of `[70, 90]` at 90.
%%
[22, 40] takes the result
Back in the outermost call: the joined treap becomes the right child of
`[22, 40]`, whose `maxHi` of 40 is out of date now.
%%
Recalculate [22, 40]
`recalc` sets the `maxHi` of `[22, 40]` to 90, the `hi` of `[70, 90]`.
%%
The result
One treap with eight intervals, in search tree order and in heap order.
join walked down the right spine of `a`, `[22, 40]` and `[25, 30]`, and
the left spine of `b`, `[70, 90]` and `[50, 55]`, and merged the two by
priority. No node off these two spines was visited.
