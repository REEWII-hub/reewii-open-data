# -*- utf-8 -*-
"""Write a quick-answer block for the 12 collections that still have none (sale hubs, new-in, misc buckets)."""
import argparse, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

AB = {
 "big-sale": "The sale hub mirrors live prices: every markdown shown is the price in the cart, with no code needed. All US orders ship free with no minimum, unused items can go back within 30 days, and a piece that sells out drops off the grid rather than staying listed at a stale price.",
 "on-sale-now": "On-sale-now is the working copy of the same sale grid: prices update as markdowns change, stock is live, and free US shipping applies with no minimum. If a piece disappears between visits it sold out; 30-day returns still apply to unused items.",
 "sale": "Upcoming promotions live here: the page mirrors the price grid the store will run, so what you see is what the cart charges once the promotion is live. Free US shipping with no minimum and 30-day returns on unused items apply either way.",
 "new-in": "New-in collects the most recent arrivals across every department, newest first. Stock and prices are live, all US orders ship free with no minimum, and unused items can be returned within 30 days, so a piece can be tried at home before the next drop lands.",
 "w5281-product": "New arrivals land here first, newest first, mixing furniture, decor and small parts. Prices and stock are live, shipping is free across the US with no minimum, and unused items can go back within 30 days.",
 "other": "Other holds the pieces that do not fit a single department: spares, odd lots, one-off finishes and mixed accessories. Each listing still carries its own dimensions and stock, ships free in the US with no minimum, and follows the same 30-day return window.",
 "accessories-装饰": "Decorations covers seasonal and year-round accents that finish a room rather than furnish it: candle holders, garlands, small ornaments and table pieces. Sizes are given per item, shipping is free in the US with no minimum, and unused pieces return within 30 days.",
 "other-everything-else": "Everything-else is the catch-all shelf: hardware, craft bits, pet pieces and spares that do not belong to one department. Every listing keeps its own measurements and live stock, ships free in the US, and returns within 30 days unused.",
 "office-storage-wreath": "Office storage for wreaths keeps rings flat and dust-free between seasons: stackable boxes sized so a decorated wreath is not crushed by the lid above it. Free US shipping with no minimum, 30-day returns on unused boxes.",
 "decor-accents-cat2": "Decor accents are the small pieces that change how a shelf reads: candle holders, trays, bookends and small sculptures. Each listing gives its own footprint, shipping is free in the US with no minimum, and unused items return within 30 days.",
 "top-deals": "Top deals is the short list of the deepest current markdowns, refreshed as stock moves. The price shown is the cart price with no code, US shipping is free with no minimum, and unused items still return within 30 days.",
 "featured-deals": "Featured deals are hand-picked markdowns across departments rather than one category. Prices are live, free US shipping applies with no minimum, and a returned piece needs to be unused and in its original packaging.",
}

Q = """query { collections(first: 20, query: "handle:%s") { nodes { id handle } } }"""
UPD = """mutation($mfs: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $mfs) { metafields { key } userErrors { field message } } }"""

ap = argparse.SimpleNamespace() if False else None
apply_ = "--apply" in sys.argv
ok = err = 0
for h, txt in AB.items():
    d = gql(Q % h, {})["collections"]["nodes"]
    if not d:
        print("MISS", h); err += 1; continue
    if not apply_:
        print("ok  ", h, len(txt))
        continue
    r = gql(UPD, {"mfs": [{"ownerId": d[0]["id"], "namespace": "custom", "key": "answer_block",
                           "type": "multi_line_text_field", "value": txt}]})
    ue = r["metafieldsSet"]["userErrors"]
    if ue:
        print("ERR", h, ue); err += 1
    else:
        ok += 1
print("done", ok, "errors", err)
