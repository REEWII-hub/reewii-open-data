# -*- coding: utf-8 -*-
"""Fetch /llms.txt and /llms-full.txt, report size, head, and structural differences."""
import re, sys, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; ReeWiiQA/1.0)"})
    r = op.open(req, timeout=60)
    return r.geturl(), r.read().decode("utf-8", "replace")

for u in ("https://reewii.com/llms.txt", "https://reewii.com/llms-full.txt"):
    try:
        final, txt = get(u)
        print("==", u, "->", final, "| chars", len(txt), "| lines", txt.count("\n"))
        print(txt[:600].replace("\n", " / ")[:600])
        print("   headings:", len(re.findall(r"\n#\s", txt)), "| links:", len(re.findall(r"\]\(", txt)))
    except Exception as e:
        print("==", u, "ERROR", e)
