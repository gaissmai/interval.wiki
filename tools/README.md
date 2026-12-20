# Tools for the wiki pictures

The pictures of the treaps and of the algorithms are generated from the
code of interval, so they can be renewed when the code changes. All tools
are written in Go and need nothing beyond the standard library.

- `wiki_test.go` is copied into a checkout of interval. It builds the
  example treap with the real `insert`, and records traces of the
  algorithms with copies that take a snapshot at every step. Every test
  checks that its copy gives exactly the same treaps as the real
  algorithm; if the code changes, the test fails until the copy follows.
  The output is JSON.
- `genwiki` renders the pictures from the JSON, and writes the generated
  parts of the pages: the code of the functions, read from the Go files,
  and the step by step sections. The generated parts are between
  `<!-- BEGIN generated: NAME -->` and `<!-- END generated: NAME -->`;
  everything else in the pages is written by hand.
- `steps/FN.md` holds the texts of the steps of the function FN, one block
  per step, separated by lines with `%%`; the first line of a block is the
  heading. `genwiki` stops if the number of blocks doesn't match the
  number of steps in the trace.

The files of `genwiki` (`doc.go` describes in detail how they work
together, also readable with `go doc -all` in `tools/genwiki`):

- `main.go`: the order of work, the generated parts of the pages, the
  file helpers.
- `stepper.go`: an algorithm drawn from a trace, the animation with the
  code panel, and one picture per step.
- `svg.go`: the style and small drawing helpers.
- `chapters.go`: the static pictures of chapters 1 to 5 and 9.

With the wiki and interval checked out side by side, from the wiki:

```sh
cp tools/wiki_test.go ../interval/
(cd ../interval && mkdir -p /tmp/wiki && WIKI_OUT=/tmp/wiki go test -run TestWiki . ; rm wiki_test.go)
(cd tools/genwiki && go run . /tmp/wiki ../../../interval ../..)
```

`genwiki` has its own `go.mod`, so it is run from its directory; the
paths are then relative to `tools/genwiki`.

In the chapters about the order of the tree (3, 4, 6 and 8, with
`steps/split.md`, `steps/join.md` and `steps/build.md`) an interval is
written with its lower bound bold, as the pictures show it:

```html
<code>[<b>45</b>, 95]</code>
```

Markdown doesn't render bold inside backticks, hence the HTML. Where
both bounds count, in chapters 1, 2, 5, 7 and 9, an interval stays
`` `[45, 95]` ``.

A code line that a step highlights is found by a unique substring. If it
can't be found any more, or matches twice, `genwiki` stops with the
pattern that failed.
