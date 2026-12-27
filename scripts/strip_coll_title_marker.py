# -*- utf-8 -*-
"""Strip import markers like " (2)" from collection titles and their SEO titles."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title seo { title description } } } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle title seo { title description } } userErrors { field message } } }"""

rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

base_map = {}
for c in rows:
    base_map.setdefault(re.sub(r"\s*\(\d+\)\s*$", "", c["title"] or "").strip().lower(), []).append(c["handle"])

marked = [c for c in rows if re.search(r"\s*\(\d+\)\s*$", c["title"] or "")]
print("marked:", len(marked))
apply = "--apply" in sys.argv
for c in marked:
    new_title = re.sub(r"\s*\(\d+\)\s*$", "", c["title"]).strip()
    colls = base_map.get(new_title.lower(), [])
    clash = len(colls) > 1
    old_seo = ((c.get("seo") or {}).get("title") or "")
    new_seo = re.sub(r"\s*\(\d+\)\s*$", "", re.sub(r"\s*\|\s*ReeWii$", "", old_seo)).strip()
    new_seo = (new_seo + " | ReeWii") if new_seo else old_seo
    desc = ((c.get("seo") or {}).get("description") or "")
    print("  %-32s '%s' -> '%s' | clash=%s | seo '%s' -> '%s'" % (c["handle"][:32], c["title"], new_title, clash, old_seo, new_seo))
    if clash:
        print("      siblings:", colls)
    if apply and not clash:
        inp = {"id": c["id"], "title": new_title, "seo": {"title": new_seo, "description": desc}}
        r = gql(UPD, {"input": inp})
        ue = r["collectionUpdate"]["userErrors"]
        print("      ", "ERR" if ue else "ok", ue if ue else "")
