import io, json
rows = json.loads(io.open("dist/products_snapshot.json", encoding="utf-8").read())
emp = [r for r in rows if not ((r.get("seo") or {}).get("title") or "").strip()]
print("rows", len(rows), "| empty seo.title", len(emp))
for r in emp[:6]:
    print("  %-46s ptitle=%r" % (r["handle"][:46], (r.get("title") or "")[:50]))
long_ = [r for r in rows if len(((r.get("seo") or {}).get("title") or "")) > 70]
print("seo.title >70 chars", len(long_))
