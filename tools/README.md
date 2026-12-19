# Tools for the wiki pictures

The animations are generated from the code of interval, so they can be
renewed when the code changes.

## split

`trace_split_test.go` runs a copy of `split` that records every step on the
example treap, and checks that the copy produces exactly the same treaps as
the real `split`. `gen_split.py` renders the animation `images/split.svg`
and one picture per step, `images/split-step-NN.svg`. The code panel is
read from `write.go`, without its full-line comments.

With the wiki and interval checked out side by side:

```sh
cp tools/trace_split_test.go ../interval/
(cd ../interval && TRACE_OUT=/tmp/split.json go test -run TestTraceSplit . ; rm trace_split_test.go)
python3 tools/gen_split.py /tmp/split.json ../interval/write.go images
```

If `split` changes so much that a highlighted line can't be found any
more, `gen_split.py` stops with the pattern that failed; then the copy of
`split` in `trace_split_test.go` has to follow the change.
