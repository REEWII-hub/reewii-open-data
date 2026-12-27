# -*- utf-8 -*-
"""给缺少 WebPage 节点的 page 模板补一个 custom-liquid section（rw-page-webpage-schema）。"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")

TARGETS = [
    "templates/page.buying-guide.json",
    "templates/page.furniture-data.json",
    "templates/page.help.json",
    "templates/page.inspiration.json",
    "templates/page.inspiration-bedroom.json",
    "templates/page.inspiration-dining-room.json",
    "templates/page.inspiration-home-office.json",
    "templates/page.inspiration-living-room.json",
    "templates/page.inspiration-outdoor.json",
    "templates/page.look.json",
    "templates/page.open-data.json",
    "templates/page.reviews.json",
    "templates/page.room-tours.json",
    "templates/page.shop-by-need.json",
    "templates/page.shop-by-style.json",
    "templates/page.small-spaces.json",
    "templates/page.style.json",
    "templates/page.tour.json",
]

SECTION = {"type": "custom-liquid",
           "settings": {"custom_liquid": "{% render 'rw-page-webpage-schema' %}"}}

Q = '{ theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 40, filenames: %s) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }'


def split_prefix(text):
    i = text.find("{")
    return text[:i], text[i:]


def main():
    q = Q % json.dumps(TARGETS)
    nodes = {n["filename"]: n["body"]["content"] for n in gql(q)["theme"]["files"]["nodes"]}
    for fn in TARGETS:
        if fn not in nodes:
            print("MISS", fn)
            continue
        raw = nodes[fn]
        prefix, body = split_prefix(raw)
        obj = json.loads(body)
        secs = obj.setdefault("sections", {})
        order = obj.setdefault("order", list(secs.keys()))
        if "rw_webpage_schema" in secs:
            print("SKIP already", fn)
            continue
        secs["rw_webpage_schema"] = SECTION
        if "rw_webpage_schema" not in order:
            order.append("rw_webpage_schema")
        obj["order"] = order
        out = prefix + json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
        local = os.path.join(SNAP, fn.replace("/", "__"))
        io.open(local, "w", encoding="utf-8", newline="\n").write(out)
        print("OK  %-45s %6d -> %6d  sections=%d" % (fn, len(raw), len(out), len(secs)))


if __name__ == "__main__":
    main()
