# -*- utf-8 -*-
"""Replace boilerplate collection meta descriptions with category-specific copy.

Source of the fact is each collection's own custom.answer_block (996 of 1,008 have it,
990 distinct), so the numeric sentence is per-category and traceable to the open dataset.
Template found on live store: descriptions all start with Shop/Discover/Explore/Browse
+ "<parent collection> collection at ReeWii" and are truncated to ~158 chars, which makes
hundreds of pages read the same. --apply writes; default is a dry run.
"""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) {
  collections(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { id handle title seo { description }
            ab: metafield(namespace: "custom", key: "answer_block") { value } }
  }
}"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) { collection { handle } userErrors { field message } } }"""
BOILER = re.compile(r"^(Shop the|Discover ReeWii|Explore the|Browse ReeWii)", re.I)


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["collections"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def squeeze(s):
    return re.sub(r"\s+", " ", s or "").strip()


def fact_from(ab, cap):
    ab = squeeze(ab)
    if not ab:
        return ""
    # some answer_blocks open with "What makes X worth it:" — keep the substance after the colon
    ab = re.sub(r"^What makes .{0,80}? worth it:\s*", "", ab)
    m = re.match(r"(.+?[.!?])(\s|$)", ab)
    s = m.group(1) if m else ab
    s = s.rstrip(" .")
    if len(s) > cap:
        s = s[:cap].rsplit(" ", 1)[0].rstrip(",;:- ")
        s = re.sub(r"\s*(and|or|the|a|of|to|with|in)$", "", s)
    return s.rstrip(" .")


def build(c, cap):
    title = squeeze(c["title"])
    fact = fact_from((c.get("ab") or {}).get("value"), cap)
    if fact:
        d = "%s — %s. Free US shipping, 30-day returns." % (title, fact)
    else:
        d = "%s at ReeWii. Free US shipping and 30-day returns on every order." % title
    if len(d) > 160:
        d = "%s — %s." % (title, fact_from((c.get("ab") or {}).get("value"), max(40, cap - (len(d) - 160))))
        if len(d) > 160:
            d = d[:160].rsplit(" ", 1)[0] + "."
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--cap", type=int, default=100)
    a = ap.parse_args()
    rows = fetch_all()
    out = []
    for c in rows:
        old = squeeze((c.get("seo") or {}).get("description"))
        if not BOILER.match(old):
            continue
        new = build(c, a.cap)
        out.append({"id": c["id"], "handle": c["handle"], "old": old, "new": new})
    io.open("dist/coll_meta_boiler.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
    print("boilerplate descriptions found:", len(out), "of", len(rows))
    for r in out[:6]:
        print("-", r["handle"])
        print("   old:", r["old"][:90])
        print("   new:", r["new"])
    print("max new len", max(len(r["new"]) for r in out))

    if not a.apply:
        print("dry run; --apply to write")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(r):
        try:
            res = gql(UPD, {"input": {"id": r["id"], "seo": {"description": r["new"]}}})
            ue = res["collectionUpdate"]["userErrors"]
            return (r["handle"], ue)
        except Exception as e:
            return (r["handle"], "EXC %s" % e)
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, out):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
