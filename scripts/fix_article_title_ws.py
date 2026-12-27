# -*- utf-8 -*-
"""Audit and fix article titles: trailing/leading whitespace, embedded newlines, doubled spaces, stray ampersand codes."""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle title } userErrors { field message } } }"""


def norm(t):
    n = t.replace("\u00a0", " ")
    n = re.sub(r"\s+", " ", n).strip()
    n = n.replace("&amp;", "&") if n.count("&amp;") else n
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    plan = [{"id": r["id"], "handle": r["handle"], "old": r["title"], "new": norm(r["title"])}
            for r in rows if norm(r["title"]) != r["title"]]
    print("titles needing whitespace fix:", len(plan), "of", len(rows))
    for p in plan[:10]:
        print("  %-34s %r -> %r" % (p["handle"][:34], p["old"][-40:], p["new"][-40:]))
    json.dump([{k: v for k, v in p.items()} for p in plan],
              open("dist/article_title_ws_fix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"title": p["new"]}})
            return p["handle"], r["articleUpdate"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:80]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("fixed", ok, "errors", err)


if __name__ == "__main__":
    main()
