# -*- utf-8 -*-
"""Add a topic-based "Related guides" block to articles: same-topic siblings (newest first) + the open data hub.
Topics are matched from the headline only, so links stay on-topic instead of riding on generic word overlap."""
import argparse, io, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

MARK = "rw-related-guides"
TOPICS = [
    ("doorway", r"\b(doorway|stairway|stairs|elevator|stair)\b"),
    ("rug", r"\brug"),
    ("bed", r"\b(mattress|bed frame|platform bed|bunk|crib|bed|bedroom)\b"),
    ("sofa", r"\b(sofa|sectional|loveseat|couch|coffee table|ottoman)\b"),
    ("dining", r"\b(dining|bar stool|counter stool|bar table|tablescape|table runner)\b"),
    ("closet", r"\b(closet|wardrobe|walk-in)\b"),
    ("desk", r"\b(desk|monitor|office chair|home office|workstation)\b"),
    ("tv", r"\b(tv|television|media console)\b"),
    ("window", r"\b(curtain|blinds|window treatment|shade)\b"),
    ("wallart", r"\b(wall art|gallery wall|picture ledge|mirror)\b"),
    ("bath", r"\b(bathroom|vanity|shower|bathtub)\b"),
    ("shelf", r"\b(bookshelf|bookcase|shelving|shelf|shelves)\b"),
    ("storage", r"\b(dresser|chest of drawers|storage|organizer|hamper|bin)\b"),
    ("light", r"\b(lighting|lamp|pendant|chandelier|ceiling fan|bulb|light)\b"),
    ("kitchen", r"\b(kitchen|island cookware|cookware|dinnerware|pastry|beater)\b"),
    ("holiday", r"\b(christmas|xmas|holiday|ornament|stocking|wreath|tree skirt|sleigh)\b"),
    ("party", r"\b(party|balloon|marquee|backdrop|photobooth|banner)\b"),
    ("pet", r"\b(cat|dog|pet|aquarium)\b"),
    ("garden", r"\b(patio|outdoor|garden|planter|porch|deck)\b"),
    ("travel", r"\b(travel|luggage|suitcase|carry-on)\b"),
    ("clean", r"\b(cleaning|mop|vacuum|laundry)\b"),
    ("craft", r"\b(craft|sewing|yarn|resin|scrapbook)\b"),
    ("jewelry", r"\b(jewelry|jewellery|ring|necklace)\b"),
    ("photo", r"\b(photo album|picture frame|frame)\b"),
    ("decor", r"\b(decor|decoration|vase|candle|pillow|throw)\b"),
    ("game", r"\b(game|pool table|foosball|air hockey|recreation)\b"),
]

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title body publishedAt } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""


def topic(title):
    t = (title or "").lower()
    for name, pat in TOPICS:
        if re.search(pat, t):
            return name
    return "home"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    for r in rows:
        r["topic"] = topic(r["title"])
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r["topic"]].append(r)
    for k, v in groups.items():
        v.sort(key=lambda x: x.get("publishedAt") or "", reverse=True)
    print("articles", len(rows), "| topics", {k: len(v) for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))})
    targets = [r for r in rows if MARK not in (r.get("body") or "")]
    STOP = set("a an and are as at be by for from how in into is it its of on or the to vs what when where which why with your you do does can should".split())
    def toks(t):
        return {w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2 and w not in STOP}
    plan = []
    for r in targets:
        pool = [o for o in groups[r["topic"]] if o["id"] != r["id"]]
        mine = toks(r["title"])
        scored = sorted(pool, key=lambda o: (-len(mine & toks(o["title"])), o["handle"]))
        picks = [{"handle": o["handle"], "title": o["title"]} for o in scored[:3]]
        if len(picks) < 3:
            # deterministic rotation so neighbouring articles do not all list the same few pages
            idx = groups[r["topic"]].index(r)
            rot = groups[r["topic"]]
            used = {p["handle"] for p in picks} | {r["handle"]}
            k = 1
            while len(picks) < 3 and k <= len(rot):
                o = rot[(idx + k) % len(rot)]
                if o["handle"] not in used:
                    picks.append({"handle": o["handle"], "title": o["title"]})
                    used.add(o["handle"])
                k += 1
        plan.append({"id": r["id"], "handle": r["handle"], "topic": r["topic"], "picks": picks,
                     "body_len": len(r["body"] or "")})
    print("targets", len(plan), "| with 3 picks", sum(1 for p in plan if len(p["picks"]) >= 3))
    for p in plan[:6]:
        print("  %-32s [%s] -> %s" % (p["handle"][:32], p["topic"], [x["handle"][:26] for x in p["picks"]]))
    json.dump(plan, io.open("dist/article_related_topic_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    bodies = {r["id"]: r.get("body") or "" for r in rows}
    from concurrent.futures import ThreadPoolExecutor
    def blk(p):
        if p["picks"]:
            links = " · ".join('<a href="/blogs/all-about-home-decoration/%s">%s</a>' % (x["handle"], x["title"].split(":")[0][:70])
                               for x in p["picks"])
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
