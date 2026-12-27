# -*- utf-8 -*-
"""Remove body-embedded BlogPosting / BreadcrumbList / FAQPage scripts (duplicates of the theme's central schema)."""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle body } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""
PAT = re.compile(r"(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>\s*")
DUP = ('"@type": "BlogPosting"', '"@type":"BlogPosting"', '"@type": "FAQPage"', '"@type":"FAQPage"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    plan = []
    for r in rows:
        b = r["body"] or ""
        if not PAT.search(b):
            continue
        new = PAT.sub(lambda m: "" if any(k in m.group(1) for k in DUP) else m.group(0), b)
        if new == b:
            continue
        plan.append({"id": r["id"], "handle": r["handle"], "old_len": len(b), "new_len": len(new), "body": new})
    print("articles to strip body schema:", len(plan))
    for p in plan[:6]:
        print("  %-40s %d -> %d" % (p["handle"][:40], p["old_len"], p["new_len"]))
    json.dump([{k: v for k, v in p.items() if k != "body"} for p in plan],
              open("dist/article_body_schema_strip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"body": p["body"]}})
            return p["handle"], r["articleUpdate"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:90]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("stripped", ok, "errors", err)


if __name__ == "__main__":
    main()
