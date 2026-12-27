# -*- utf-8 -*-
"""Rewrite FAQ for 6 collections still sharing one boilerplate FAQ, ranked by product count.

Every answer carries a number or a policy fact this store can actually stand behind
(free US shipping, 30-day returns) and the sizing numbers come from the v2.4.0 tables.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

FAQ = {
 "shop-living-room": [
   ("What sofa size fits a 10 by 10 ft living room?",
    "A 58 in loveseat fits with a 36 in walkway; an 84 in three-seater leaves about 18 in at each end in a 120 in wide room, which is tight but workable. Measure the room width first, then subtract 6 in at each end and 36 in in front."),
   ("How far should the coffee table sit from the sofa?",
    "18 in from the sofa front is the working gap, with 24 in of walkway behind the table. For an 84 in three-seater the table runs 42 to 56 in long, 24 in deep and about 16 in high, so the setting needs roughly 104 in of depth."),
   ("What rug size goes under an 84 in sofa?",
    "A 6 by 9 ft rug covers an 84 in sofa when the front legs sit on it and 8 in of rug shows past each end. An 8 by 10 ft rug covers the whole seating group once a coffee table and two chairs are added."),
   ("How much room does an L-shaped sectional need?",
    "An L runs about 120 in along the long side and 90 in on the return, so the room wants 132 in across plus a 36 in walkway in front of the return. Anything narrower and the return blocks the path to the window or door."),
   ("Can two armchairs and a coffee table share a small room?",
    "Yes: a pair of 62 in wide armchairs takes a 31 to 41 in coffee table with an 18 in gap and a 24 in walkway, which is 102 in of run in total. Keep the pair on one wall rather than facing each other across the table."),
   ("Does ReeWii ship living room furniture free?",
    "Standard shipping is free on every US order with no minimum, and returns are accepted within 30 days. Oversized pieces ship by freight and the carrier calls to book a delivery window."),
 ],
 "furniture-sets": [
   ("What size room does a bedroom furniture set need?",
    "A queen set needs 36 in on each side of the bed and 36 in at the foot, or 132 by 116 in of usable floor. A full set is planned at 126 by 111 in, and a king at 148 by 116 in."),
   ("What room does a dining set for six need?",
    "A 72 by 36 in table seats six at 24 in per place, and the room needs 144 by 108 in once 36 in of pull-out aisle is added on every side."),
   ("How wide is a living room set with a sofa and two chairs?",
    "An 84 in sofa with two 30 in chairs and a 42 to 56 in coffee table runs about 150 in along the wall, and needs 104 in of depth once the 18 in table gap and 24 in walkway are counted."),
   ("Should I buy the set or the pieces separately?",
    "Buy the set when the room is already measured and the pieces share one finish; buy separately when one dimension is binding, because a set is priced and shipped as one unit and substituting a single piece usually costs more than it saves."),
   ("Do sets ship together or in separate boxes?",
    "Bedroom and dining sets ship as multiple cartons on one freight booking, and the carrier books one delivery window for all of them. Living room sets can split across parcel and freight depending on the piece."),
   ("What is the return window on a set?",
    "30 days from delivery, and standard US shipping is free with no minimum order. Keep the cartons until the set is assembled, since a partial return is easier with the original packaging."),
 ],
 "living-room-cozy": [
   ("How do I make a small living room feel cozy without adding furniture?",
    "Layer three things instead of buying more: a rug that reaches 8 in past each end of the sofa, one throw at 50 by 60 in on the seat, and lighting at 60 to 64 in above the floor beside the sofa."),
   ("What is the right rug size for a cozy living room?",
    "A 6 by 9 ft rug under an 84 in sofa with 8 in showing at each end, or an 8 by 10 ft when a coffee table and chairs join the group. A 5 by 8 ft rug only works when the sofa is under 72 in."),
   ("How far should the coffee table be from the sofa for a cozy layout?",
    "18 in is the gap that lets you reach a drink without standing, and 24 in of walkway behind the table keeps the path clear. Tables 42 to 56 in long suit an 84 in sofa; anything longer starts to read as a second sofa."),
   ("Where should a floor lamp sit next to a sofa?",
    "Put the lamp 12 to 18 in off the sofa arm, with the shade bottom at 60 to 64 in above the floor so the light lands on the seat rather than over the shoulder of whoever sits there."),
   ("How many pillows look right on an 84 in sofa?",
    "Three to five: two 20 in squares at the arms and two 18 in or one 12 by 20 in lumbar in the middle. More than five and the seat depth of 38 in starts to disappear."),
   ("Does free shipping apply to cozy living room pieces?",
    "Standard shipping is free on every US order with no minimum, and returns are accepted within 30 days of delivery."),
 ],
 "big-sale": [
   ("How long do the Big Sale prices last?",
    "Prices run for the published event window and are not extended afterwards, so the cart price is the price. Sale pages show the markdown, and the checkout total confirms it before you pay."),
   ("Can a discount code be used on already-reduced items?",
    "One code per order, and codes do not stack on top of an event markdown unless the code says so on the sale page. The cart shows the code discount separately from the markdown."),
   ("Do sale items still ship free?",
    "Yes. Standard shipping is free on every US order with no minimum, sale items included, and oversized pieces ship by freight with a booked delivery window."),
   ("Can I return a sale item?",
    "Sale items follow the same 30 day return window as full price stock, as long as the piece comes back in its original carton. Clearance items marked final sale on the product page are the exception."),
   ("Will a sold-out sale item come back?",
    "Only if the vendor restocks the same SKU. Sale pages do not hold inventory, so a size or colour that shows sold out is gone from that event unless it returns in a later one."),
   ("Where do I check a sale price after the event ends?",
    "Prices revert to the regular price on the product page, and the order confirmation keeps the price you paid. Save that email if you need it for a price adjustment question."),
 ],
 "on-sale-now": [
   ("What is marked down right now?",
    "On Sale Now lists every piece with a live markdown across furniture, lighting and decor. The product page shows the current price and the strike-through regular price, so the saving is visible before the cart."),
   ("Is the discount already in the price?",
    "Yes. On Sale Now prices are already reduced, so no code is needed. An extra code only applies where the page says it does, one code per order."),
   ("Does free shipping apply to marked-down pieces?",
    "Standard shipping is free on every US order with no minimum, including marked-down stock. Freight pieces still get a booked delivery window."),
   ("How often does the on-sale list change?",
    "It changes when stock or the markdown ends, not on a fixed calendar. A piece that disappears from the list has either sold out or gone back to regular price."),
   ("Can I return something bought on sale?",
    "Yes, within 30 days of delivery in the original carton. Items marked final sale on the product page cannot be returned."),
   ("Do sale and clearance ever combine?",
    "Clearance sits in its own collection with deeper markdowns and is usually final sale. A clearance piece does not take an additional sale code."),
 ],
 "sale": [
   ("What are upcoming promotions?",
    "Upcoming Promotions previews the events being prepared, such as seasonal clearances and holiday markdowns. A preview does not lock a price, the price applies when the event goes live."),
   ("Can I buy at the preview price now?",
    "No. The preview lists what is being prepared; the discounted price starts on the event date shown on the page, and the cart charges the live price at checkout."),
   ("Will the pieces in the preview still be in stock?",
    "Not guaranteed. Preview lists are built from current stock, and a piece can sell out before the event starts. Buying at regular price before the date is the only way to be sure of the item."),
   ("Do promotions include free shipping?",
    "Standard shipping is free on every US order with no minimum, during promotions as well. Oversized pieces ship by freight with a booked window."),
   ("How do I hear about a promotion first?",
    "The email list gets the event date before the page changes, and the sale pages update on the day. Check the product page for the live price rather than a cached search result."),
   ("Are promotion purchases returnable?",
    "Yes, within 30 days of delivery, unless the product page marks the item final sale. Keep the carton until you have lived with the piece."),
 ],
}

Q = """mutation($mfs: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $mfs) { metafields { key } userErrors { field message } } }"""
GID = """query($h: String!) { collections(first: 1, query: $h) { nodes { id handle } } }"""

ok = err = 0
for h, items in FAQ.items():
    assert len(items) == 6, h
    n = gql(GID, {"h": "handle:" + h})["collections"]["nodes"]
    if not n:
        print("MISS", h); err += 1; continue
    value = json.dumps([{"q": q, "a": a} for q, a in items], ensure_ascii=False)
    r = gql(Q, {"mfs": [{"ownerId": n[0]["id"], "namespace": "custom", "key": "faq_json",
                         "type": "json", "value": value}]})
    ue = r["metafieldsSet"]["userErrors"]
    print("%-24s n=%d userErrors=%s" % (h, len(items), ue))
    if ue: err += 1
    else: ok += 1
print("written", ok, "errors", err)
