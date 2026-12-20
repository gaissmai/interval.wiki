# 3. Search Trees and Their Worst Case

> **In short:** a binary search tree keeps keys in order and finds a key in
> as many steps as the tree is deep. Balanced, that is about log₂ n, 20
> steps for a million keys. But a search tree takes the shape of its insert
> order, and sorted input turns it into a list with a million steps. IP
> data is sorted more often than not. Classic balanced trees like AVL and
> red-black trees fix this with rotations and bookkeeping; randomness fixes
> it more simply, which leads to the treap.

## Binary search trees

A binary search tree stores one key per node. Everything in the left
subtree of a node sorts before the node, everything in the right subtree
after it. To find a key, start at the root, compare, and go left or right,
until the key is found or the subtree is empty.

![A balanced binary search tree with a search path](images/bst.svg)

The nine example intervals of the previous chapter, in a balanced tree:
the search for `[45, 95]` compares with `[25, 30]`, goes right, compares
with `[70, 90]`, goes left, and so on. It visits one node per level. A
balanced tree with n keys has about log₂ n levels: 10 for a thousand
keys, 20 for a million.

An in-order walk, left subtree, node, right subtree, visits the keys in
sort order. That is how the iterators of `interval` work.

## The worst case: sorted input

A search tree has no shape of its own. A new key is put where the search
for it ends, so the shape is the result of the insert order. Insert the
same nine intervals in sort order, and every new key is larger than all
before it: it always ends up as the right child of the last one.

![A search tree built from sorted input degenerates into a list](images/bst-sorted.svg)

The tree is a list. A search visits half of the keys on average, and an
insert all of them. For a million ranges that is a million steps instead
of twenty.

This is not a rare case. Data from an IPAM, from an ACL file or from a
registry is usually sorted by address, because that is how people read
it. A tree for IP ranges must handle sorted input as well as random input.

## The classic fixes

The classic answer is a search tree that rebalances itself on every
update:

- An **AVL tree** (Adelson-Velsky and Landis, 1962) keeps in every node the
  height of its subtree. If the heights of the two subtrees of a node
  differ by more than one, it restructures the node by rotations.
- A **red-black tree** (Guibas and Sedgewick, 1978) colors the nodes red or
  black and keeps a set of rules for the colors, which bound the depth to
  twice the minimum.

Both guarantee a depth of O(log n) in the worst case. The price is
complexity. An insert or a delete distinguishes many cases of heights or
colors, and each case has its own rotations. Every rotation must also
update the augmented data of [chapter 5](Augmentation), and with
persistence, [chapter 9](Persistence-and-Transactions), every node a
rotation touches must be copied first.

## Randomness

There is a much simpler way. A search tree built from keys in **random**
order is balanced with high probability. Its expected depth is about
2 ln n ≈ 1.39 log₂ n, only 39% more than a perfectly balanced tree, and
very deep trees are extremely unlikely.

But a data structure can't choose the order of its updates: the input
comes sorted, or it comes in whatever order the user has. The trick of the
treap is to give every key a random number, and to shape the tree as if
the keys had been inserted in the order of these numbers, whatever the
real order was. The next chapter shows how.

---

Previous: [2. Sorting Intervals](Sorting-Intervals) ·
Next: [4. Treaps](Treaps)
