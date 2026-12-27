# -*- utf-8 -*-
"""Insert the catalog index block into templates/llms.txt.liquid before ## Guides."""
import io

p = "theme_snapshot/pdp/templates__llms.txt.liquid"
t = io.open(p, encoding="utf-8").read()
block = io.open("dist/llms_catalog_block.txt", encoding="utf-8").read()
if "## Catalog index" in t:
    print("already present; skipping")
else:
    i = t.find("## Guides")
    assert i > 0, "Guides heading not found"
    t = t[:i] + block.strip() + "\n\n" + t[i:]
    io.open(p, "w", encoding="utf-8").write(t)
    print("new length", len(t))
