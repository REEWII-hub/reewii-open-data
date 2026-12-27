# -*- utf-8 -*-
"""Apply the safe subset of generated collection meta descriptions (clean sentence endings).

Also audit collection titles that still carry an import duplicate marker like " (2)".
"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

BAD_END = re.compile(r"(\bthe|\ba|\ban|\bof|\bto|\bat|\bfor|\bin|\band|\bor|\bwith|\bthat|\bwhich|\bis|\bare|,|;|:)$", re.I)
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle seo { title description } } userErrors { field message } } }"""

todo = json.load(io.open("dist/coll_meta_boiler_v2.json", encoding="utf-8"))
safe, risky = [], []
for t in todo:
    body = t["new"].split(" — ", 1)[1] if " — " in t["new"] else ""
    fact = re.sub(r"\. Free US shipping, 30-day returns\.$", "", body).strip()
    if fact and not BAD_END.search(fact) and len(fact) >= 40:
        safe.append(t)
    else:
        risky.append(t)
print("safe", len(safe), "risky", len(risky), "of", len(todo))
for t in risky[:6]:
    print("  RISKY", t["handle"], "|", t["new"][:110])
if "--apply" not in sys.argv:
    print("dry run")
    raise SystemExit(0)

ok = err = 0
for t in safe:
    inp = {"id": t["id"], "seo": {"description": t["new"]}}
    if t["title"]:
        inp["seo"]["title"] = t["title"]
    r = gql(UPD, {"input": inp})
    ue = r["collectionUpdate"]["userErrors"]
    if ue:
        print("ERR", t["handle"], ue); err += 1
    else:
        ok += 1
print("updated", ok, "errors", err)

# --- titles carrying an import duplicate marker
Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title seo { title } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
marked = [c for c in rows if re.search(r"\s*\(\d+\)\s*$", c["title"] or "")]
print("titles with ' (N)' marker:", len(marked))
for c in marked[:10]:
    print("   ", c["handle"], "|", c["title"])
io.open("dist/coll_title_marker.json", "w", encoding="utf-8").write(json.dumps(
    [{"id": c.get("id"), "handle": c["handle"], "title": c["title"]} for c in marked], ensure_ascii=False))
