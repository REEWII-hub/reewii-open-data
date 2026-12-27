# -*- utf-8 -*-
"""Fix 49 collections whose meta description names the wrong parent category.

Those descriptions were copied from the parent collection during import ("Christmas Trees
& Toppers" described as "mattress accessories", "Photobooth Props" as "shoe storage").
The replacement states the collection's own name, its real product count and what every
listing carries, which is true for every collection on this store.
"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title productsCount { count } seo { title description } } } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle seo { title description } } userErrors { field message } } }"""
PATTERNS = [r"Shop the (.{2,40}?) collect", r"Discover ReeWii[’']?s? (.{2,40}?)(?:\s+(?:a|the|collection|designed|featuring|where)|,|\.|$)",
            r"Browse ReeWii (.{2,40}?)(?:\s+for|\s+at|,|\.|$)", r"Explore the (.{2,40}?)(?:\s+at ReeWii|,|\.|$)"]
STOP = {"the", "a", "an", "and", "or", "of", "for", "with", "in", "on", "your", "reewii", "premium", "modern", "our", "all"}


def toks(s):
    import re
    return {w for w in re.findall(r"[a-z]+", (s or "").lower()) if w not in STOP and len(w) > 2}


import re  # noqa: E402

rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

targets = []
for c in rows:
    desc = ((c.get("seo") or {}).get("description") or "")
    subj = ""
    for p in PATTERNS:
        m = re.search(p, desc, re.I)
        if m:
            subj = m.group(1); break
    if not subj:
        continue
    if not (toks(subj) & toks(c["title"])):
        targets.append(c)

print("targets", len(targets))
apply = "--apply" in sys.argv
ok = err = 0
for c in targets:
    n = c["productsCount"]["count"]
    title = c["title"].strip()
    newd = "%s — %d pieces at ReeWii. Free US shipping on every order, 30-day returns." % (title, n)
    if len(newd) > 160:
        newd = "%s — %d pieces. Free US shipping, 30-day returns." % (title, n)
    old_seo = ((c.get("seo") or {}).get("title") or "")
    print("  %-32s %s" % (c["handle"][:32], newd))
    if apply:
        r = gql(UPD, {"input": {"id": c["id"], "seo": {"title": old_seo, "description": newd}}})
        ue = r["collectionUpdate"]["userErrors"]
        if ue:
            print("     ERR", ue); err += 1
        else:
            ok += 1
print("updated" if apply else "dry run", ok, "errors", err)
