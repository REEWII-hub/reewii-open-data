# -*- utf-8 -*-
"""Inspect the saved living-room collection HTML: template suffix, title blocks, hero markers."""
import io, re

t = io.open("dist/lr2.html", encoding="utf-8").read()
m = re.search(r"theme-template-suffix-([a-z0-9-]*)", t)
print("suffix:", m.group(1) if m else "not found")
for tag in ["<h1", "<h2", "rw-chero", "rw-collection-hero", "rw-collection-h1"]:
    print("  %-22s %d" % (tag, t.count(tag)))
idx = t.find("collection-title")
print("--- around first collection-title")
print(re.sub(r"\s+", " ", t[max(0, idx - 700): idx + 300]))
# where does the H1 normally live in this theme?
for kw in ["Living Room", "shopify-section-template"]:
    print("  '%s' x%d" % (kw, t.count(kw)))
secs = re.findall(r'shopify-section-template[^\s"]*', t)
print("sections:", len(set(secs)), sorted(set(secs))[:8])
