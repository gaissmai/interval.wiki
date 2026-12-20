// Command genwiki generates the pictures of the interval wiki and the
// generated parts of its pages.
//
//	go run ./tools/genwiki /tmp/wiki ../interval .
//
// The first argument is the directory with the JSON files of wiki_test.go,
// the second a checkout of interval, the third the wiki repository.
//
// The generated parts of a page are between the lines
// <!-- BEGIN generated: NAME --> and <!-- END generated: NAME -->, the
// rest of the page is written by hand. The texts of the steps are in
// tools/steps/FN.md, one block per step, separated by lines with %%.
package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

var data, src, wiki, images string

func main() {
	if len(os.Args) != 4 {
		fatal("usage: genwiki JSONDIR INTERVALDIR WIKIDIR")
	}
	data, src, wiki = os.Args[1], os.Args[2], os.Args[3]
	images = filepath.Join(wiki, "images")

	algorithm("split", "write.go", "Split-and-Join.md")
	algorithm("join", "write.go", "Split-and-Join.md")
	for _, fn := range []string{"insert", "remove", "union"} {
		codeBlock(fn, "write.go", "Split-and-Join.md")
	}

	codeBlock("recalc", "node.go", "Augmentation.md")

	algorithm("build", "write.go", "Building-in-Linear-Time.md")
	codeBlock("New", "tree.go", "Building-in-Linear-Time.md")

	codeBlock("writable", "write.go", "Persistence-and-Transactions.md")

	var dump string
	readJSON(filepath.Join(data, "dump.json"), &dump)
	replaceBlock("Testing-a-Treap.md", "dump output", "```text\n"+strings.TrimRight(dump, " \t\n\r")+"\n```")

	algorithm("lookup", "query.go", "Queries-Step-by-Step.md")
	for _, fn := range []string{"lookupOuter", "overlaps", "supersets"} {
		codeBlock(fn, "query.go", "Queries-Step-by-Step.md")
	}

	// the pictures of chapters 1 to 4, 5 and 9
	chapters1to4(filepath.Join(data, "example.json"))
	chapter5(filepath.Join(data, "example.json"))
	chapter9(filepath.Join(data, "persist.json"))
}

func readFile(path string) string {
	b, err := os.ReadFile(path)
	if err != nil {
		fatal(err)
	}
	return string(b)
}

func replaceBlock(page, name, content string) {
	path := filepath.Join(wiki, page)
	text := readFile(path)
	begin, end := "<!-- BEGIN generated: "+name+" -->", "<!-- END generated: "+name+" -->"
	a, b := strings.Index(text, begin), strings.Index(text, end)
	if a < 0 || b < 0 {
		fatal(page + ": markers for " + name + " not found")
	}
	text = text[:a+len(begin)] + "\n" + strings.TrimRight(content, " \t\n\r") + "\n" + text[b:]
	save(path, text)
}

func algorithm(fn, gofile, page string) {
	t := loadTrace(filepath.Join(data, fn+".json"))
	full := funcSource(filepath.Join(src, gofile), fn)
	code := panelCode(full)

	save(filepath.Join(images, fn+".svg"), animation(t, code))

	texts := strings.Split(readFile(filepath.Join(wiki, "tools", "steps", fn+".md")), "\n%%\n")
	if len(texts) != len(t.Frames) {
		fatal(fmt.Sprintf("%s: %d steps in the trace, %d texts in tools/steps/%s.md", fn, len(t.Frames), len(texts), fn))
	}

	var md []string
	for i, f := range t.Frames {
		name := fmt.Sprintf("%s-step-%02d.svg", fn, i+1)
		save(filepath.Join(images, name), stepPicture(t, i))
		head, body, _ := strings.Cut(strings.TrimSpace(texts[i]), "\n")
		md = append(md, fmt.Sprintf("### Step %d: %s\n", i+1, strings.TrimSpace(head)))
		md = append(md, fmt.Sprintf("![%s, step %d](images/%s)\n", fn, i+1, name))
		if excerpt := stepCode(code, f); excerpt != "" {
			md = append(md, "```go\n"+excerpt+"\n```\n")
		}
		md = append(md, strings.TrimSpace(body)+"\n")
	}
	replaceBlock(page, fn+" steps", strings.Join(md, "\n"))
	replaceBlock(page, fn+" code", "```go\n"+strings.Join(full, "\n")+"\n```")
}

func codeBlock(fn, gofile, page string) {
	full := funcSource(filepath.Join(src, gofile), fn)
	replaceBlock(page, fn+" code", "```go\n"+strings.Join(full, "\n")+"\n```")
}
