#!/usr/bin/env python3
"""Generate the pictures of the wiki and the generated parts of its pages.

    python3 tools/gen_wiki.py /tmp/wiki ../interval .

The first argument is the directory with the JSON files of wiki_test.go,
the second a checkout of interval, the third the wiki repository.

The generated parts of a page are between the lines
<!-- BEGIN generated: NAME --> and <!-- END generated: NAME -->, the rest
of the page is written by hand. The texts of the steps are in
tools/steps/FN.md, one block per step, separated by lines with %%.
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

import stepper  # noqa: E402

data, src, wiki = sys.argv[1:4]
images = os.path.join(wiki, "images")


def replace_block(page, name, content):
    path = os.path.join(wiki, page)
    text = open(path).read()
    begin, end = f"<!-- BEGIN generated: {name} -->", f"<!-- END generated: {name} -->"
    a, b = text.find(begin), text.find(end)
    if a < 0 or b < 0:
        sys.exit(f"{page}: markers for {name} not found")
    text = text[: a + len(begin)] + "\n" + content.rstrip() + "\n" + text[b:]
    open(path, "w").write(text)


def algorithm(fn, gofile, page):
    trace = stepper.load(os.path.join(data, f"{fn}.json"))
    full = stepper.func_source(os.path.join(src, gofile), fn)
    code = stepper.panel_code(full)

    with open(os.path.join(images, f"{fn}.svg"), "w") as f:
        f.write(stepper.animation(trace, code))

    texts = open(os.path.join(wiki, "tools", "steps", f"{fn}.md")).read().split("\n%%\n")
    frames = trace["frames"]
    if len(texts) != len(frames):
        sys.exit(f"{fn}: {len(frames)} steps in the trace, {len(texts)} texts in tools/steps/{fn}.md")

    md = []
    for i, (frame, txt) in enumerate(zip(frames, texts)):
        name = f"{fn}-step-{i + 1:02d}.svg"
        with open(os.path.join(images, name), "w") as f:
            f.write(stepper.step_picture(trace, i))
        head, _, body = txt.strip().partition("\n")
        md.append(f"### Step {i + 1}: {head.strip()}\n")
        md.append(f"![{fn}, step {i + 1}](images/{name})\n")
        excerpt = stepper.step_code(code, full, frame)
        if excerpt:
            md.append(f"```go\n{excerpt}\n```\n")
        md.append(body.strip() + "\n")
    replace_block(page, f"{fn} steps", "\n".join(md))
    replace_block(page, f"{fn} code", "```go\n" + "\n".join(full) + "\n```")


def code_block(fn, gofile, page):
    full = stepper.func_source(os.path.join(src, gofile), fn)
    replace_block(page, f"{fn} code", "```go\n" + "\n".join(full) + "\n```")


algorithm("split", "write.go", "Split-and-Join.md")
algorithm("join", "write.go", "Split-and-Join.md")
for fn in ("insert", "remove", "union"):
    code_block(fn, "write.go", "Split-and-Join.md")

code_block("recalc", "node.go", "Augmentation.md")

algorithm("build", "write.go", "Building-in-Linear-Time.md")
code_block("New", "tree.go", "Building-in-Linear-Time.md")

code_block("writable", "write.go", "Persistence-and-Transactions.md")

dump = json.load(open(os.path.join(data, "dump.json")))
replace_block("Testing-a-Treap.md", "dump output", "```text\n" + dump.rstrip() + "\n```")

algorithm("lookup", "query.go", "Queries-Step-by-Step.md")
for fn in ("lookupOuter", "overlaps", "supersets"):
    code_block(fn, "query.go", "Queries-Step-by-Step.md")

# the pictures of chapters 1 to 4
here = os.path.dirname(os.path.abspath(__file__))
for script, inp in (("gen_ch01_04.py", "example.json"), ("gen_ch06.py", "example.json"), ("gen_ch09.py", "persist.json")):
    subprocess.run([sys.executable, os.path.join(here, script), os.path.join(data, inp), images], check=True)
