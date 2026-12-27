# -*- coding: utf-8 -*-
"""只抓 home office look 与 room tour 页的要点。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
HS = ["look-ho-the-focus-zone", "look-ho-work-from-home-warmth", "look-ho-small-space-studio",
      "look-ho-the-standing-desk-pro", "look-ho-calm-creative-studio", "look-ho-the-executive-corner",
      "room-tour-mayas-sunlit-oakland-living-room", "room-tour-daniels-calm-austin-bedroom",
      "room-tour-rivera-family-dining-nook", "room-tour-priyas-two-desk-corner-office",
      "room-tour-jakes-brooklyn-balcony-lounge", "room-tour-sam-alex-small-space-sectional"]


def txt(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", "\n", h)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&#39;", "'"), ("&quot;", '"')):
        h = h.replace(a, b)
    return [x.strip() for x in h.split("\n") if x.strip()]


out = {}
for h_ in HS:
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=1" % h_, headers=UA),
                       timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print(h_, "ERR", str(e)[:40])
        continue
    main = re.search(r'(?s)<main.*?</main>', html)
    body = main.group(0) if main else html
    lines = txt(body)
    h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", body)
    h1t = txt(h1.group(1))[0] if h1 else ""
    h3 = [txt(x)[0] for x in re.findall(r"(?s)<h3[^>]*>(.*?)</h3>", body) if txt(x)]
    lead = [l for l in lines if len(l) > 90][:3]
    out[h_] = {"h1": h1t, "h3": h3[:6], "lead": lead}
    print("\n== %s | %s" % (h_, h1t))
    for l in lead[:2]:
        print("   lead:", l[:220])
    print("   h3:", " / ".join(x[:70] for x in h3[:4]))

json.dump(out, open("dist/ho_tour_text.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n-> dist/ho_tour_text.json (%d)" % len(out))
