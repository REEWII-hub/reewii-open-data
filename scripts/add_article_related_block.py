# -*- utf-8 -*-
"""Add a per-article "Related guides + data" block: 3 sibling articles chosen by title-token overlap,
plus the open data hub. Gives every article unique outbound context links instead of one shared boilerplate."""
import argparse, io, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

MARK = "rw-related-guides"
STOP = set("""a an and are as at be by for from how in into is it its of on or the to vs what when where which
why with your you do does can should i my we our this that these those not no best top guide ideas""".split())
Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title body } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""


def toks(t):
    return {w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2 and w not in STOP}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    tt = {r["id"]: toks(r["title"]) for r in rows}
    df = collections.Counter()
    for s in tt.values():
        for w in s:
            df[w] += 1
    n = len(rows)
    print("articles", len(rows))
    targets = [r for r in rows if MARK not in (r.get("body") or "")]
    plan = []
    for r in targets:
        mine = tt[r["id"]]
        cands = []
        for o in rows:
            if o["id"] == r["id"]:
                continue
            shared = mine & tt[o["id"]]
            if not shared:
                continue
            # rare shared words matter; "room"/"furniture" alone must not create a match
            score = sum(1.0 / df[w] for w in shared)
            if score < 0.12:
                continue
            cands.append((round(score, 3), o["handle"], o["title"]))
        cands.sort(key=lambda x: (-x[0], x[1]))
        picks = cands[:3]
        plan.append({"id": r["id"], "handle": r["handle"], "title": r["title"], "picks": picks})
    print("with >=3 sibling picks:", sum(1 for p in plan if len(p["picks"]) >= 3),
          "| 1-2 picks:", sum(1 for p in plan if 1 <= len(p["picks"]) <= 2),
          "| 0 picks:", sum(1 for p in plan if not p["picks"]))
    for p in plan[:5]:
        print("  ", p["handle"][:34], "->", [x[1][:26] for x in p["picks"]])
    json.dump(plan, io.open("dist/article_related_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    bodies = {r["id"]: r.get("body") or "" for r in rows}
    from concurrent.futures import ThreadPoolExecutor
    def blk(p):
        if p["picks"]:
            links = " · ".join('<a href="/blogs/all-about-home-decoration/%s">%s</a>' % (h, t.split(":")[0][:70])
                               for _, h, t in p["picks"])
            return ('\n<!-- %s -->\n<h2>Related guides</h2>\n<p>%s</p>\n'
                    '<p>Sizing tables and limits behind these numbers: '
                    '<a href="/pages/open-data">ReeWii Open Data</a>.</p>\n' % (MARK, links))
        return ('\n<!-- %s -->\n<h2>Related guides</h2>\n<p>More room-fit guides on the '
                '<a href="/blogs/all-about-home-decoration">ReeWii blog</a>, and the sizing tables at '
                '<a href="/pages/open-data">ReeWii Open Data</a>.</p>\n' % MARK)
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"body": bodies[p["id"]] + blk(p)}})
            return p["handle"], r["articleUpdate"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:80]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
