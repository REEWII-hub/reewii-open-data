# -*- utf-8 -*-
"""Build the 'Catalog index' block for llms.txt from live counts + answer_block headlines."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

H = ["furniture", "bedroom-furniture", "lighting", "bedroom", "shop-living-room", "sofas", "beds",
     "chairs", "tables", "outdoor", "home-decor-shop", "dining-room"]
counts = {d["handle"]: d for d in json.load(io.open("dist/coll_product_counts.json", encoding="utf-8"))}
Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { handle title
      ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""


def first_sentence(ab, cap=150):
    ab = re.sub(r"\s+", " ", ab or "").strip()
    ab = re.sub(r"^What makes .{0,90}? worth it:\s*", "", ab)
    m = re.match(r"(.+?[.!?])(\s|$)", ab)
    s = (m.group(1) if m else ab).strip()
    if len(s) > cap:
        cut = s[:cap]
        j = max(cut.rfind(", "), cut.rfind("; "))
        s = (cut[:j] if j > 60 else cut.rsplit(" ", 1)[0]).rstrip(" ,;:") + "."
    return s


lines = []
for h in H:
    c = gql(Q, {"h": "handle:" + h})["collections"]["nodes"]
    if not c:
        print("MISS", h); continue
    c = c[0]
    n = counts.get(h, {}).get("n")
    fact = first_sentence(((c.get("ab") or {}).get("value")))
    line = "- [%s](https://reewii.com/collections/%s) — %s SKUs. %s" % (c["title"], h, ("{:,}".format(n) if n else "?"), fact)
    lines.append(line)
    print(line)

block = """
## Catalog index — where to look, by room

Product counts are the live Shopify counts on 2026-12-27; the sentence after each link is the
category's own quick answer, so an agent can quote a number before opening the page.

""" + "\n".join(lines) + "\n"

io.open("dist/llms_catalog_block.txt", "w", encoding="utf-8").write(block)
print("block chars", len(block))
