# -*- coding: utf-8 -*-
"""Show each <h1> on a storefront page with preceding context (find duplicate sources)."""
import re, sys, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for url in sys.argv[1:]:
    html = op.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 ReeWiiQA"}), timeout=90).read().decode("utf-8", "replace")
    print("==", url, "chars", len(html))
    for m in re.finditer(r"<h1[\s>][\s\S]{0,300}?</h1>", html, flags=re.I):
        pre = re.sub(r"\s+", " ", html[max(0, m.start() - 260):m.start()])[-160:]
        tag = re.sub(r"\s+", " ", m.group(0))[:150]
        print("   h1:", tag)
        print("      before:", pre)
