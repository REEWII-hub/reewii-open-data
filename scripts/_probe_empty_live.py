import io, json
from _shop_api import gql
rows = json.loads(io.open("dist/products_snapshot.json", encoding="utf-8").read())
emp = [r for r in rows if not ((r.get("seo") or {}).get("title") or "").strip()]
Q = """query($id:ID!){product(id:$id){handle title seo{title} updatedAt}}"""
n_ok = n_bad = 0
for r in emp[:12]:
    n = gql(Q, {"id": r["id"]})["product"]
    t = (n["seo"]["title"] or "")
    print("%-38s live=%r snap=%r" % (n["handle"][:38], t[:40], ((r.get("seo") or {}).get("title") or "")[:40]))
    n_ok += 1 if t.strip() else 0
print("of 12 sampled, live non-empty:", n_ok)
