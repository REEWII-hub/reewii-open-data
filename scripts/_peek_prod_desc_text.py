# -*- utf-8 -*-
"""Peek at the first 400 chars of descriptionHtml for a few products missing seo.description."""
import io, json, re, sys
rows = json.load(io.open("dist/products_desc_snapshot.json", encoding="utf-8"))
n = 0
for r in rows:
    d = ((r.get("seo") or {}).get("description") or "")
    if d.strip():
        continue
    t = re.sub(r"<[^>]+>", " ", r.get("descriptionHtml") or "")
    t = re.sub(r"\s+", " ", t).strip()
    print("===", r["handle"][:40], "| html chars", len(r.get("descriptionHtml") or ""))
    print("   ", t[:360])
    n += 1
    if n >= 4:
        break
