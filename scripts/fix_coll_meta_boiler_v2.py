# -*- utf-8 -*-
"""Second attempt at unique collection meta descriptions: cut answers at clause boundaries.

Only touches descriptions that still use the shared template ("... collection at ReeWii"
/ "collection designed to bring lasting function"), i.e. pages whose meta description
is generic today. Facts come from each collection's own custom.answer_block.
Default is a dry run; --apply writes (and always sends seo.title too, because
collectionUpdate replaces the whole seo object).
"""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) {
  collections(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { id handle title seo { title description }
            ab: metafield(namespace: "custom", key: "answer_block") { value } }
  }
}"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle seo { title description } } userErrors { field message } } }"""
GENERIC = re.compile(r"(collection at ReeWii|collection designed to bring lasting function|collection at ReeWii —)", re.I)


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["collections"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def sq(s):
    return re.sub(r"\s+", " ", s or "").strip()


def fact(ab, cap):
    ab = sq(ab)
    if not ab:
        return ""
    ab = re.sub(r"^What makes .{0,90}? worth it:\s*", "", ab)
    m = re.match(r"(.+?[.!?])(\s|$)", ab)
    s = (m.group(1) if m else ab).rstrip(" .")
    if len(s) <= cap:
        return s
    cut = s[:cap]
    # prefer the last clause boundary so the sentence does not end mid-thought
    for sep in (", ", "; ", " because ", " so ", " which "):
        j = cut.rfind(sep)
        if j > cap * 0.5:
            return cut[:j].rstrip(" ,;:")
    return cut.rsplit(" ", 1)[0].rstrip(" ,;:")


def build(c, cap):
    title = sq(c["title"])
    f = fact((c.get("ab") or {}).get("value"), cap)
    tail = "Free US shipping, 30-day returns."
    if not f:
        return ("%s at ReeWii. %s" % (title, tail))[:160]
    d = "%s — %s. %s" % (title, f, tail)
    if len(d) <= 160:
        return d
    # shrink the fact until it fits
    for shrink in (cap - 10, cap - 20, cap - 30, 45):
        f2 = fact((c.get("ab") or {}).get("value"), shrink)
        d2 = "%s — %s." % (title, f2)
        if len(d2) <= 160:
            return d2
    return ("%s — %s." % (title, fact((c.get("ab") or {}).get("value"), 60)))[:160]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--cap", type=int, default=95)
    a = ap.parse_args()
    rows = fetch_all()
    todo = []
    for c in rows:
        old = sq((c.get("seo") or {}).get("description"))
        if not GENERIC.search(old):
            continue
        todo.append({"id": c["id"], "handle": c["handle"], "title": sq((c.get("seo") or {}).get("title")),
                     "old": old, "new": build(c, a.cap)})
    io.open("dist/coll_meta_boiler_v2.json", "w", encoding="utf-8").write(json.dumps(todo, ensure_ascii=False, indent=1))
    print("generic descriptions:", len(todo), "of", len(rows), "| max len", max(len(t["new"]) for t in todo))
    for t in todo[:10]:
        print("- %-28s %s" % (t["handle"][:28], t["new"]))

    if not a.apply:
        print("dry run; --apply to write")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(t):
        inp = {"id": t["id"], "seo": {"description": t["new"]}}
        if t["title"]:
            inp["seo"]["title"] = t["title"]
        try:
            r = gql(UPD, {"input": inp})
            return t["handle"], r["collectionUpdate"]["userErrors"]
        except Exception as e:
            return t["handle"], "EXC %s" % e
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, todo):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
