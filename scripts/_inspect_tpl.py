# -*- coding: utf-8 -*-
"""Inspect a Shopify template JSON: section types + search for a keyword."""
import io, json, re, sys

raw = io.open(sys.argv[1], encoding="utf-8-sig").read()
for kw in sys.argv[2:]:
    print(kw, "-", raw.count(kw))
body = re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S).strip()
try:
    d = json.loads(body)
except Exception as e:
    print("parse error:", e)
    raise SystemExit
for sk, sv in d.get("sections", {}).items():
    print("  ", sk, "|", sv.get("type"))
print("order:", d.get("order"))
