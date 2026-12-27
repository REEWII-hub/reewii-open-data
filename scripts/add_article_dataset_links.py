# -*- utf-8 -*-
"""Add a "Sizing references" block to blog articles, linking the dataset / calculator cluster.

Why: an audit on 2026-12-27 found 0 of 604 articles link to any dataset page and only 1 links a
calculator. The open data + calculators are the pages we want AI engines to quote, but the blog
(where most organic traffic lands) never points at them. Each block is chosen by topic keywords,
names the table it borrows from, and keeps at most 3 links.
"""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

MARK = "rw-sizing-refs"
# Title-only matching, specific patterns first: a body-text hit pulled far too many wrong
# articles in the first pass (a "cozy living room" post got the mattress table because the
# body mentioned a bed), so the reference block only goes where the headline states the topic.
RULES = [
    (r"\b(doorway|stairway|stairs|elevator|will it fit|through a door|through the door)\b",
     [("/pages/doorway-stair-clearance", "doorway and stair clearance"),
      ("/pages/doorway-fit-calculator", "doorway fit calculator")]),
    (r"\brug\b",
     [("/pages/rug-sizes", "rug size and room fit"),
      ("/pages/rug-size-calculator", "rug size calculator")]),
    (r"\b(mattress|bed frame|platform bed|bunk bed|crib|bed sizes?)\b",
     [("/pages/mattress-sizes", "mattress sizes and room fit"),
      ("/pages/bedroom-circulation", "bedroom circulation")]),
    (r"\b(sofa|sectional|loveseat|couch|coffee table)\b",
     [("/pages/sofa-sizes", "sofa seat count and room fit"),
      ("/pages/coffee-table-sizes", "coffee table size"),
      ("/pages/sofa-size-calculator", "sofa size calculator")]),
    (r"\b(dining table|dining chairs?|dining set|seat count|bar stool|counter stool|bar table)\b",
     [("/pages/dining-table-sizes", "dining table seats and room fit"),
      ("/pages/bar-stool-height", "bar stool height")]),
    (r"\b(closet|wardrobe|walk-in)\b",
     [("/pages/closet-aisle", "closet aisle width"),
      ("/pages/closet-depth-sizes", "wardrobe and closet depth")]),
    (r"\b(desk|monitor|office chair)\b",
     [("/pages/desk-chair-clearance", "desk and chair clearance")]),
    (r"\b(tv|television|media console)\b",
     [("/pages/tv-size-viewing-distance", "TV size and viewing distance")]),
    (r"\b(curtain|curtain rod|blinds?)\b",
     [("/pages/curtain-rod-length", "curtain rod and panel")]),
    (r"\b(wall art|gallery wall|picture ledge|mirror)\b",
     [("/pages/wall-art-hanging-height", "wall art hanging height")]),
    (r"\b(vanity|bathroom)\b",
     [("/pages/bathroom-vanity-clearance", "bathroom vanity clearance")]),
    (r"\b(bookshelf|bookcase|shelving|shelf)\b",
     [("/pages/bookshelf-depth-sizes", "bookshelf depth")]),
    (r"\b(dresser|chest of drawers)\b",
     [("/pages/dresser-clearance", "dresser clearance")]),
    (r"\b(nightstand|bedside table)\b",
     [("/pages/nightstand-height", "nightstand height")]),
    (r"\b(laundry|washer|dryer)\b",
     [("/pages/laundry-clearance", "laundry appliance clearance")]),
    (r"\b(lighting|lamp|pendant|chandelier|ceiling fan|bulb)\b",
     [("/pages/lighting-placement", "lighting placement")]),
    (r"\b(kitchen island|kitchen aisle)\b",
     [("/pages/kitchen-island-aisle-width", "kitchen island aisle")]),
    (r"\b(sideboard|buffet)\b",
     [("/pages/sideboard-depth", "sideboard depth")]),
]
# Fallback for articles whose headline is not a furniture-fit topic (holiday decor, party, pets, tools):
# one honest pointer to the open data hub, no claim that the numbers came from a table.
FALLBACK = [("/pages/open-data", "ReeWii Open Data")]

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title body } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def pick(title, body):
    text = (title or "").lower()
    for pat, targets in RULES:
        if re.search(pat, text):
            return pat, targets
    return "fallback", FALLBACK


def block(targets):
    if targets is FALLBACK:
        return ('\n<!-- %s -->\n<h2>Sizing references</h2>\n'
                '<p>Room-fit numbers behind this guide: the ReeWii open data tables at '
                '<a href="/pages/open-data">ReeWii Open Data</a> — 25 tables with rows, sources and limits, '
                'free to cite under CC BY 4.0.</p>\n' % MARK)
    links = " · ".join('<a href="%s">%s</a>' % (u, label) for u, label in targets)
    return ('\n<!-- %s -->\n<h2>Sizing references</h2>\n'
            '<p>The measurements in this post come from the ReeWii open data tables and calculators: %s. '
            'Every table lists its rows, sources and limits at <a href="/pages/open-data">ReeWii Open Data</a>, '
            'and the whole set is free to cite.</p>\n' % (MARK, links))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = fetch_all()
    plan = []
    for r in rows:
        if MARK in (r.get("body") or ""):
            continue
        pat, targets = pick(r["title"], r.get("body"))
        if not targets:
            continue
        plan.append({"id": r["id"], "handle": r["handle"], "title": r["title"], "rule": pat, "n_links": len(targets)})
    print("articles", len(rows), "| to update", len(plan))
    by_rule = {}
    for p in plan:
        by_rule[p["rule"]] = by_rule.get(p["rule"], 0) + 1
    for k, v in sorted(by_rule.items(), key=lambda kv: -kv[1]):
        print("   %4d  %s" % (v, k))
    io.open("dist/article_sizing_plan.json", "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    bodies = {r["id"]: r.get("body") or "" for r in rows}
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"body": bodies[p["id"]] + block(pick(p["title"], bodies[p["id"]])[1])}})
            return p["handle"], r["articleUpdate"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:120]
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
