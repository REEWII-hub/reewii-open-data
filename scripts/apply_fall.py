# -*- coding: utf-8 -*-
"""Fall cleanup + copy.
1. template collection.fall-decor.json: hero button shop-fall-decor -> fall-decor-under-20
2. fall-decor-under-20 / fall-decor-20-50: switch price rules from stale tags to VARIANT_PRICE
3. merge shop-fall-decor into fall-decor (301 + delete)
4. body + FAQ for the three surviving fall collections
Usage: python apply_fall.py [--apply]
"""
import http.client, io, json, re, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("  GQLERR", json.dumps(d["errors"])[:400])
    return d.get("data") or {}


def asset_get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


def asset_put(key, value):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": value}}).encode(), headers=H)
    r = C.getresponse(); r.read(); return r.status


COPY = {
    "fall-decor": dict(
        title="Fall Decorations & Autumn Home Accents",
        html="""<p>Autumn pieces for the rooms you actually sit in: 58 throw pillow covers from 12x20 lumbar to 26x26 square, 49 dried stems and dried orange slices, 31 flameless candles, 21 wreaths, 18 throw blankets, plus table runners, kitchen towels, doormats and centerpieces.</p>
<p>Most fall decor is bought too fast and returned for one reason - size. Pillow covers are sized to the insert, not to the old cover, so measure the insert flat and pick a cover the same size; a 20 inch insert in an 18 inch cover strains the zipper within a season. Wreaths are measured across the widest point, and a 24 inch wreath on a 36 inch door leaves the right margin without covering the viewer. Flameless candles need to match the lantern or holder height you already own, since glow height reads as flame height.</p>
<ul>
<li>Throw pillow covers: lumbar, square and oversized</li>
<li>Dried stems, grasses and orange slices</li>
<li>Flameless candles and lantern fillers</li>
<li>Wreaths, garlands and door accents</li>
<li>Throw blankets, runners, towels and doormats</li>
</ul>
<p>Working room by room? The <a href="https://reewii.com/collections/fall-living-room">fall living room</a> and <a href="https://reewii.com/collections/fall-front-door">front door</a> edits narrow this shelf to one space at a time.</p>""",
        faq=[("How do I pick the right pillow cover size?",
              "Measure the insert, not the old cover. Inserts are sold as 18x18, 20x20, 22x22, 24x24 and 26x26, and covers are cut to that insert size. A cover one size smaller than the insert looks overstuffed and splits at the seam."),
             ("What size wreath fits a standard front door?",
              "A 24 inch wreath suits most 36 inch doors. On a 32 inch door go to 20 or 22 inches so the wreath does not touch the frame, and hang the center at eye level rather than at the top of the door."),
             ("Do flameless candles need batteries included?",
              "Most run on AA or AAA cells and some ship with a remote and timer. Check the listing for battery type before ordering, because a 3 inch pillar usually takes two AA cells and a 6 inch pillar often takes three."),
             ("Will dried stems drop leaves indoors?",
              "Some shedding is normal in the first week. A light mist of hairspray on the seed heads sets them, and keeping the arrangement away from doorways and forced-air vents stops the rest."),
             ("How long can fall decor stay up?",
              "Through Thanksgiving is the usual run, and the neutral pieces - blankets, plaid covers, dried grasses - carry into winter without looking dated. Swap the orange and leaf motifs first when the season turns.")]),
    "fall-decor-under-20": dict(
        title="Fall Decor Under $20",
        html="""<p>The entry band of the fall shelf: 107 pieces that refresh a room without replacing anything - 27 pillow covers, 22 dried stems and orange slices, 15 flameless candles, plus table runners, kitchen towels, party banners and doormats.</p>
<p>At this band the useful move is a single focal swap rather than five small ones. One plaid cover on the sofa pillow you already own changes the room more than three new objects on a shelf. Check two numbers before you buy: the insert size on pillow covers, and the mat size on doormats - a 18x30 mat sits inside a 36 inch door swing, while a 24x36 mat needs a wider landing or it catches the door.</p>
<ul>
<li>Pillow covers from lumbar to 22 inch square</li>
<li>Flameless candles and tea light sets</li>
<li>Dried stems, grasses and orange slices</li>
<li>Kitchen towels, runners and doormats</li>
<li>Banners and small table accents</li>
</ul>
<p>Need the larger statement pieces - wreaths, arrangements, trees - see the <a href="https://reewii.com/collections/fall-decor-20-50">fall decor $20 to $50</a> band.</p>""",
        faq=[("What can I change for under twenty dollars?",
              "Pillow covers, tea light and flameless candle sets, dried stems, kitchen towels, table runners and doormats all sit in this band. A single cover swap on an existing insert gives the most visible change for the least spend."),
             ("Are these pillow covers sold with inserts?",
              "The covers are sold on their own. Reuse the insert from a cover you already own, and match the insert measurement exactly - an 18 inch insert needs an 18 inch cover."),
             ("What size doormat fits a standard doorway?",
              "18x30 fits inside most 32 to 36 inch door swings. A 24x36 mat is better on a porch or a wide landing, where the door does not sweep across it."),
             ("How many flameless candles do I need for a centerpiece?",
              "Three heights - roughly 3, 4 and 6 inches - grouped together read as a real arrangement. Matching heights in a row look like a display rather than decor."),
             ("Do dried orange slices come ready to hang?",
              "They arrive dried and drilled or pre-strung depending on the pack. For garlands, order by piece count rather than weight, since slice diameter varies and the count is what determines coverage.")]),
    "fall-decor-20-50": dict(
        title="Fall Decor $20 to $50",
        html="""<p>The mid band is where the bigger fall pieces sit: 24 dried flower arrangements, 19 wreaths, 30 pillow covers, 13 throw blankets and 9 artificial trees, along with doormats, banners, centerpieces and flameless candles.</p>
<p>This is the band for one anchor object per room. Two measurements decide whether it works. Wreaths are sized to the door - 24 inches on a 36 inch door, 30 to 36 inches only on a double or garage door. Artificial trees are sized to the ceiling, not the floor: leave at least 6 inches of clearance above the tip so the top does not flatten against the ceiling, and check the base spread against the table or corner it will stand in.</p>
<ul>
<li>Dried flower arrangements and preserved stems</li>
<li>Wreaths from 20 to 24 inch</li>
<li>Throw blankets in throw and oversized cuts</li>
<li>Artificial trees and tabletop trees</li>
<li>Centerpieces, banners and candle groups</li>
</ul>
<p>Building the room from smaller pieces? The <a href="https://reewii.com/collections/fall-decor-under-20">under $20 band</a> covers covers, candles and stems.</p>""",
        faq=[("What size wreath should I buy for a front door?",
              "24 inches on a standard 36 inch door, 20 to 22 inches on a 32 inch door. Measure the door width first and keep at least 4 inches of clearance on each side so the wreath does not scrape the frame."),
             ("How tall should an artificial fall tree be?",
              "Leave 6 inches between the tip and the ceiling. In a room with 8 foot ceilings that means a 6 to 6.5 foot tree, and on a console or entry table a 3 to 4 foot tree."),
             ("What is the difference between a throw and an oversized throw?",
              "A standard throw runs about 50x60 inches, which covers one seated adult. An oversized throw runs 60x80 and reads as a shared blanket on a sofa or the foot of a bed."),
             ("Do dried flower arrangements arrive arranged?",
              "Most are packed as a tied bundle rather than a finished arrangement, so the vase and the shaping are yours. Cut the stems to the vase height and open the bundle outward before placing it."),
             ("How do I keep a wreath from fading on a covered porch?",
              "Sun and moisture do the damage. A covered porch is fine in fall, but bring the wreath inside when rain is forecast for several days, and store it flat in a bag rather than hanging it in a garage.")]),
}

RULE_FIX = {
    "fall-decor-under-20": [("TAG", "EQUALS", "season:shop-fall-decor"),
                            ("TAG", "EQUALS", "rwfall-price:under20")],
    "fall-decor-20-50": [("TAG", "EQUALS", "season:shop-fall-decor"),
                         ("TAG", "EQUALS", "rwfall-price:20to50")],
}


def main():
    # 1. template button link
    key = "templates/collection.fall-decor.json"
    raw = asset_get(key)
    doc = json.loads(raw)
    hero = doc["sections"]["fall_hero"]["settings"]
    old = hero.get("button_link")
    hero["button_link"] = "shopify://collections/fall-decor-under-20"
    print("1) template button_link: %s -> %s" % (old, hero["button_link"]))
    if APPLY:
        print("   put:", asset_put(key, json.dumps(doc, ensure_ascii=True, indent=2)))
        print("   readback:", json.loads(asset_get(key))["sections"]["fall_hero"]["settings"]["button_link"])

    # 2. price rules
    for handle, rules in RULE_FIX.items():
        c = gql("""query($h:String!){ collectionByHandle(handle:$h){ id title ruleSet{ rules{ column relation condition } } } }""",
                {"h": handle})["collectionByHandle"]
        print("2) %-22s %s" % (handle, " | ".join("%s %s %s" % (r["column"], r["relation"], r["condition"])
                                                  for r in c["ruleSet"]["rules"])))
        new_rules = [{"column": col, "relation": rel, "condition": cond} for col, rel, cond in rules]
        if APPLY:
            d = gql("""mutation($input: CollectionInput!){ collectionUpdate(input:$input){
              collection{ handle ruleSet{ rules{ column relation condition } } }
              userErrors{ field message } } }""",
                    {"input": {"id": c["id"], "ruleSet": {"appliedDisjunctively": False,
                                                          "rules": new_rules}}})
            res = (d.get("collectionUpdate") or {})
            print("   ->", "OK" if not res.get("userErrors") else res["userErrors"])
            if res.get("collection"):
                print("   new:", " | ".join("%s %s %s" % (r["column"], r["relation"], r["condition"])
                                            for r in res["collection"]["ruleSet"]["rules"]))

    # 3. merge shop-fall-decor -> fall-decor
    src = gql("""query{ collectionByHandle(handle:"shop-fall-decor"){ id } }""")["collectionByHandle"]
    if src:
        print("3) shop-fall-decor id:", src["id"])
        if APPLY:
            d = gql("""mutation($input:UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$input){
              urlRedirect{ path target } userErrors{ field message } } }""",
                    {"input": {"path": "/collections/shop-fall-decor", "target": "/collections/fall-decor"}})
            r = d.get("urlRedirectCreate") or {}
            print("   redirect:", r.get("urlRedirect"), r.get("userErrors") or "")
            d = gql("""mutation($input:CollectionDeleteInput!){ collectionDelete(input:$input){
              deletedCollectionId userErrors{ field message } } }""",
                    {"input": {"id": src["id"]}})
            print("   delete:", d.get("collectionDelete"))
    else:
        print("3) shop-fall-decor already gone")

    # 4. copy
    for handle, spec in COPY.items():
        c = gql("""query($h:String!){ collectionByHandle(handle:$h){ id title productsCount{count} } }""",
                {"h": handle}).get("collectionByHandle")
        if not c:
            print("4) %-22s MISSING" % handle); continue
        words = len(" ".join(re.sub("<[^>]+>", " ", spec["html"]).split()).split())
        print("4) %-22s %d items | body_words=%d | faq=%d" % (handle, c["productsCount"]["count"], words, len(spec["faq"])))
        if not APPLY:
            continue
        seo_desc = " ".join(re.sub("<[^>]+>", " ", spec["html"]).split())[:150].rsplit(" ", 1)[0]
        d = gql("""mutation($input: CollectionInput!){ collectionUpdate(input:$input){
          collection{ handle } userErrors{ field message } } }""",
                {"input": {"id": c["id"], "descriptionHtml": spec["html"],
                           "seo": {"title": spec["title"] + " | ReeWii", "description": seo_desc}}})
        print("   body ->", "OK" if not (d.get("collectionUpdate") or {}).get("userErrors")
              else d["collectionUpdate"]["userErrors"])
        faq = {"items": [{"q": q, "a": a} for q, a in spec["faq"]]}
        d = gql("""mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
          metafields{ key } userErrors{ field message } } }""",
                {"mf": [{"ownerId": c["id"], "namespace": "custom", "key": "faq_json",
                         "type": "json", "value": json.dumps(faq, ensure_ascii=False)}]})
        print("   faq  ->", "OK" if not (d.get("metafieldsSet") or {}).get("userErrors")
              else d["metafieldsSet"]["userErrors"])
        time.sleep(1)

    if APPLY:
        print("\nreadback:")
        for handle in COPY:
            b = gql("""query($h:String!){ collectionByHandle(handle:$h){ descriptionHtml
              seo{title description} metafield(namespace:"custom", key:"faq_json"){ value } } }""",
                    {"h": handle})["collectionByHandle"]
            txt = " ".join(re.sub("<[^>]+>", " ", b["descriptionHtml"] or "").split())
            n = len(json.loads(b["metafield"]["value"])["items"]) if b.get("metafield") else 0
            print("  %-22s body=%d chars faq=%d seo=%s" % (handle, len(txt), n, (b["seo"]["title"] or "")[:44]))


if __name__ == "__main__":
    main()
