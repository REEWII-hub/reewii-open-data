# -*- utf-8 -*-
"""Add a "Sizing references" block to the articles that still have none, choosing the dataset page by topic.
Topic comes from the headline via the same classifier used for related links, so the pointer always fits."""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
from add_article_topical_links import TOPICS, topic

MARK = "rw-sizing-refs"
MAP = {
    "doorway": [("/pages/doorway-stair-clearance", "doorway and stair clearance"),
                ("/pages/doorway-fit-calculator", "doorway fit calculator")],
    "rug": [("/pages/rug-sizes", "rug size and room fit"), ("/pages/rug-size-calculator", "rug size calculator")],
    "bed": [("/pages/mattress-sizes", "mattress sizes"), ("/pages/bedroom-circulation", "bedroom circulation")],
    "sofa": [("/pages/sofa-sizes", "sofa sizes"), ("/pages/sofa-size-calculator", "sofa size calculator")],
    "dining": [("/pages/dining-table-sizes", "dining table sizes"), ("/pages/bar-stool-height", "bar stool height")],
    "closet": [("/pages/closet-aisle", "closet aisle width"), ("/pages/closet-depth-sizes", "closet depth")],
    "desk": [("/pages/desk-chair-clearance", "desk and chair clearance")],
    "tv": [("/pages/tv-size-viewing-distance", "TV size and viewing distance")],
    "window": [("/pages/curtain-rod-length", "curtain rod and panel sizes")],
    "wallart": [("/pages/wall-art-hanging-height", "wall art hanging height")],
    "bath": [("/pages/bathroom-vanity-clearance", "bathroom vanity clearance")],
    "shelf": [("/pages/bookshelf-depth-sizes", "bookshelf depth")],
    "storage": [("/pages/dresser-clearance", "dresser clearance")],
    "light": [("/pages/lighting-placement", "lighting placement")],
    "kitchen": [("/pages/kitchen-island-aisle-width", "kitchen island aisle width")],
}
Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title body } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""


def block(targets):
    if targets:
        links = " · ".join('<a href="%s">%s</a>' % (u, l) for u, l in targets)
        return ('\n<!-- %s -->\n<h2>Sizing references</h2>\n'
                '<p>Numbers in this guide follow the ReeWii open data tables: %s. '
                'Each table lists its rows, sources and limits at <a href="/pages/open-data">ReeWii Open Data</a> '
                '(25 tables, CC BY 4.0).</p>\n' % (MARK, links))
    return ('\n<!-- %s -->\n<h2>Sizing references</h2>\n'
            '<p>Room-fit numbers behind this guide: the <a href="/pages/open-data">ReeWii Open Data</a> tables '
            '(25 tables with rows, sources and limits, free to cite) and the '
            '<a href="/pages/furniture-clearance-dimensions">room clearance chart</a>.</p>\n' % MARK)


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
        if MARK in (r.get("body") or ""):
            continue
        tp = topic(r["title"])
        plan.append({"id": r["id"], "handle": r["handle"], "topic": tp, "targets": MAP.get(tp),
                     "body": r.get("body") or ""})
    print("to update", len(plan), "| with dataset links",
          sum(1 for p in plan if p["targets"]), "| open-data only", sum(1 for p in plan if not p["targets"]))
    from collections import Counter
    print(Counter(p["topic"] for p in plan).most_common())
    json.dump([{k: v for k, v in p.items() if k != "body"} for p in plan],
              io.open("dist/article_data_refs_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"body": p["body"] + block(p["targets"])}})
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
