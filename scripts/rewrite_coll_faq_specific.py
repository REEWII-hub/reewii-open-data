# -*- utf-8 -*-
"""Give the 53 collections that still share one FAQ a collection-specific FAQ.

Method: keep the three site-policy answers (shipping / returns / open data) that are identical
sitewide by design, and replace the three generic ones with answers drawn from that collection's
own answer_block (its Quick answer numbers) plus the room/fit rule from the sizing tables.
"""
import argparse, html, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title productsCount { count }
    faq: metafield(namespace: "custom", key: "faq_json") { value }
    ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""
UPD = """mutation($mfs: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $mfs) {
  metafields { key } userErrors { field message } } }"""


def clean(s, cap=260):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > cap:
        cut = s[:cap]
        sp = cut.rfind(". ")
        s = (cut[:sp + 1] if sp > 120 else cut.rsplit(" ", 1)[0].rstrip(",;") + ".")
    return s


def site_answers(existing):
    """Reuse the three site-policy answers already present (shipping / returns / open data)."""
    out = []
    for it in existing:
        q = (it.get("q") or "").lower()
        if "shipping" in q or "return" in q or "sizing numbers" in q or "where are the sizing" in q:
            out.append(it)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["collections"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    import collections, hashlib
    g = collections.defaultdict(list)
    for r in rows:
        v = (r.get("faq") or {}).get("value")
        if v:
            g[hashlib.md5(v.encode()).hexdigest()].append(r)
    dups = [v for v in g.values() if len(v) > 1]
    targets = [r for v in dups for r in v]
    print("collections to rewrite", len(targets))
    plan = []
    for r in targets:
        cur = json.loads((r.get("faq") or {}).get("value") or "[]")
        ab = clean((r.get("ab") or {}).get("value"))
        title = r["title"]
        n = r["productsCount"]["count"]
        specific = []
        if ab:
            specific.append({"q": "What sizes and numbers decide a good %s buy?" % title.lower().rstrip("?"),
                             "a": ab})
        specific.append({"q": "How do I check a %s piece will fit before I order?" % title.lower(),
                         "a": ("Measure the doorway, the corridor and the room, then compare with the assembled "
                               "dimensions on the product page. Doorways decide most cases. Guides: "
                               '<a href="/pages/doorway-stair-clearance">doorway clearance</a>, '
                               '<a href="/pages/furniture-clearance-dimensions">walkway chart</a>.')})
        specific.append({"q": "How many %s options are in this collection right now?" % title.lower(),
                         "a": ("%d pieces, sorted into this collection; each product page lists its own dimensions "
                               "and the number of variants available." % n)})
        keep = site_answers(cur)
        if len(keep) < 2:
            keep = [it for it in cur if "shipping" in (it.get("q") or "").lower() or "return" in (it.get("q") or "").lower()]
        faq = keep[:3] + specific
        if len(faq) < 5:
            faq = faq + cur[: 6 - len(faq)]
        plan.append({"id": r["id"], "handle": r["handle"], "faq": faq[:6], "n": n})
    for p in plan[:3]:
        print("###", p["handle"])
        for it in p["faq"]:
            print("  Q:", it["q"])
            print("   A:", it["a"][:150])
    json.dump(plan, io.open("dist/coll_faq_specific_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    if a.limit:
        plan = plan[: a.limit]
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            r = gql(UPD, {"mfs": [{"ownerId": p["id"], "namespace": "custom", "key": "faq_json",
                                   "type": "json", "value": json.dumps(p["faq"], ensure_ascii=False)}]})
            return p["handle"], r["metafieldsSet"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:80]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
