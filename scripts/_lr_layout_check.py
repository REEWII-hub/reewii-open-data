# -*- utf-8 -*-
"""Check whether the live page was rendered by our edited layout/theme.liquid."""
import io
t = io.open("dist/lr2.html", encoding="utf-8").read()
for kw in ["x-header-container", "aside-group", "header-group", "rw-collection-h1", "rwchero", "rw-collection-hero"]:
    print("%-22s %d" % (kw, t.count(kw)))
