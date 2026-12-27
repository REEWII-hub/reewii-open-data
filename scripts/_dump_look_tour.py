# -*- coding: utf-8 -*-
"""抓 look / tour 页的要点：标题、导语、配色/材质小标题、提到的主要商品名。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
LOOKS = ["look-lr-sculpted-statement", "look-lr-warm-terracotta-living", "look-lr-grounded-comfort",
         "look-lr-the-sunlit-lounge", "look-lr-modern-organic", "look-lr-the-conversation-pit",
         "look-br-soft-minimal-calm", "look-br-layered-neutrals", "look-br-the-slow-morning",
         "look-br-the-nordic-rest", "look-br-warm-earth-tones", "look-br-the-canopy-retreat",
         "look-dk-the-long-table", "look-dk-casual-kitchen-corner", "look-dk-dinner-party-ready",
         "look-dk-the-breakfast-nook", "look-dk-sculpted-dining", "look-dk-the-family-hub",
         "look-od-resort-grade-relaxation", "look-od-coastal-breeze-retreat", "look-od-golden-hour-lounge",
         "look-od-the-terrace-social", "look-od-mediterranean-courtyard", "look-od-the-fire-side-circle",
         "look-ho-the-focus-zone", "look-ho-work-from-home-warmth", "look-ho-small-space-studio",
         "look-ho-the-standing-desk-pro", "look-ho-calm-creative-studio", "look-ho-the-executive-corner"]
TOURS = ["room-tour-mayas-sunlit-oakland-living-room", "room-tour-daniels-calm-austin-bedroom",
         "room-tour-rivera-family-dining-nook", "room-tour-priyas-two-desk-corner-office",
         "room-tour-jakes-brooklyn-balcony-lounge", "room-tour-sam-alex-small-space-sectional"]


def txt(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", "\n", h)
    h = h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"')
    lines = [x.strip() for x in h.split("\n")]
    return [x for x in lines if x]


out = {}
for h_ in LOOKS + TOURS:
    u = "https://reewii.com/pages/%s?cb=1" % h_
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print(h_, "ERR", str(e)[:40])
        continue
    main = re.search(r'(?s)<main.*?</main>', html)
    body = main.group(0) if main else html
    h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", body)
    h1t = txt(h1.group(1))[0] if h1 else ""
    h2 = [txt(x)[0] for x in re.findall(r"(?s)<h2[^>]*>(.*?)</h2>", body) if txt(x)]
    h3 = [txt(x)[0] for x in re.findall(r"(?s)<h3[^>]*>(.*?)</h3>", body) if txt(x)]
    paras = [l for l in txt(body) if len(l) > 90][:4]
    prods = [l for l in txt(body) if l.startswith("REEWII")][:6]
    out[h_] = {"h1": h1t, "h2": h2[:6], "h3": h3[:8], "paras": paras, "products": prods}
    print("\n== %s | %s" % (h_, h1t))
    print("   h2:", " / ".join(h2[:5]))
    print("   h3:", " / ".join(h3[:5]))
    if paras:
        print("   lead:", paras[0][:150])

json.dump(out, open("dist/look_tour_text.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n-> dist/look_tour_text.json  (%d 页)" % len(out))
