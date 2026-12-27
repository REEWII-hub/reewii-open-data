# -*- utf-8 -*-
"""How many of the generated descriptions carry a scrape-artifact prefix ("About this item", "1.")?"""
import io, json, re, collections
rows = json.load(io.open("dist/products_desc_snapshot.json", encoding="utf-8"))
bad, dup = [], collections.Counter()
for r in rows:
    d = ((r.get("seo") or {}).get("description") or "")
    if not d:
        continue
    dup[d.strip().lower()] += 1
    if re.match(r"^(about this item|product highlights|1\.|specifications)", d.strip(), re.I):
        bad.append(r["handle"])
print("products", len(rows), "| descriptions with artifact prefix", len(bad))
for h in bad[:6]:
    print("  ", h[:50])
print("distinct", len(dup), "| dup groups", sum(1 for v in dup.values() if v > 1),
      "| rows in dup", sum(v for v in dup.values() if v > 1))
