# -*- utf-8 -*-
"""Final QA on the title pass: length, character health, duplicate count, sample of live titles."""
import collections, io, json, re
rows = json.load(io.open("dist/products_snapshot.json", encoding="utf-8"))
titles = [((r.get("seo") or {}).get("title") or "") for r in rows]
nonempty = [t for t in titles if t.strip()]
print("products", len(rows), "| with seo title", len(nonempty), "| empty", len(rows) - len(nonempty))
print("max len", max(len(t) for t in nonempty), "| over 70", sum(1 for t in nonempty if len(t) > 70))
print("with double quote", sum(1 for t in nonempty if '"' in t), "| with //", sum(1 for t in nonempty if "''" in t))
c = collections.Counter(t.strip().lower() for t in nonempty)
dups = [k for k, v in c.items() if v > 1]
print("dup groups", len(dups), "| products in them", sum(c[k] for k in dups))
samp = [t for t in nonempty if " - " in t][:5]
for t in samp:
    print("  ", t)
