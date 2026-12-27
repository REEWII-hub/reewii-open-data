# -*- utf-8 -*-
"""看 help-center / returns 等页面的 title_tag 与线上 <title>，定位 14-Day 出处。"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) {
  pages(first: 3, query: $q) {
    nodes { id handle title
      metafields(first: 5, keys: ["global.title_tag", "global.description_tag"]) { nodes { key value } } }
  }
}
"""
for h in ["help-center-returns", "help-center", "faq", "about-us", "about", "refund-policy", "shipping-policy"]:
    n = gql(Q, {"q": "handle:%s" % h})["pages"]["nodes"][0]
    mf = {m["key"].split(".")[-1]: m["value"] for m in n["metafields"]["nodes"]}
    print("==", h, "| title:", n["title"])
    print("   title_tag:", mf.get("title_tag"))
    print("   desc_tag :", mf.get("description_tag"))

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ["https://reewii.com/pages/help-center-returns", "https://reewii.com/pages/help-center"]:
    h = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    t = re.search(r"<title>([^<]*)</title>", h)
    d = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
    print("LIVE", u)
    print("   <title>:", t.group(1) if t else None)
    print("   desc:", d.group(1) if d else None)
    for m in re.finditer(r"14[-\s]Day|14[-\s]day", h):
        print("    hit:", re.sub(r"\s+", " ", h[max(0, m.start() - 120):m.end() + 120]))
