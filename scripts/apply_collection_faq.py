# -*- utf-8 -*-
"""把集合页的通用问答池换成按类目定制的问答（写 collection.custom.faq_json）。

每页 6 问 = 1 条以集合标题锚定的「下单前核对」问题 + 5 条类目问答；
风格类集合（glam- / japandi- 等）额外用对应风格的首问替换类目首问的可选方式。
数字口径来自 /pages/<dataset> 已发布的 25 张表（25 tables / 287 rows / v2.4.0）。
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _shop_api import gql  # noqa

M = """mutation($metafields:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$metafields){ metafields{ key } userErrors{ field message } } }"""

BUCKETS = json.load(io.open(os.path.join(HERE, "..", "dist", "collections_buckets.json"), encoding="utf-8"))
PACKS = json.load(io.open(os.path.join(HERE, "..", "data", "collection_faq_packs.json"), encoding="utf-8"))
STYLE_Q = PACKS["style_questions"]
PACK = PACKS["packs"]

ALREADY = {"furniture", "bedroom-furniture", "lighting", "shop-lighting", "home-decor-shop",
           "decor-1", "home-decor", "bedroom", "shop-bedroom", "dining-kitchen"}

STYLE_PREFIXES = [("mid-century-modern", "mid-century-modern"), ("shabby-chic", "shabby-chic"),
                  ("french-country", "french-country"), ("scandinavian", "scandinavian"),
                  ("traditional", "traditional"), ("industrial", "industrial"),
                  ("minimalist", "minimalist"), ("farmhouse", "farmhouse"),
                  ("contemporary", "contemporary"), ("japandi", "japandi"),
                  ("rustic", "rustic"), ("glam", "glam"), ("boho", "boho"),
                  ("coastal", "coastal"), ("country", "country"), ("modern", "modern")]

# 风格集合里从 handle 判断房间/品类，用来挑第 2 问起的类目问答
ROOM_PACK = [
 (r"living-room|sofa|couch|tv|television", "seating"),
 (r"dining|bar|counter", "dining"),
 (r"bedroom|bed-|nightstand|dresser|vanity", "bedroom-furn"),
 (r"bathroom|bath", "bath"),
 (r"home-office|office|desk", "office"),
 (r"outdoor|patio", "outdoor"),
 (r"entryway|entry", "storage"),
 (r"small-space", "general"),
 (r"kids|baby|nursery", "kids"),
 (r"light", "lighting"),
 (r"decor|wall", "decor"),
]

ANCHOR = {
 "furn": ("Measure the space and the delivery path first: the doorway the piece has to pass, the walkway it will sit "
          "beside, and the assembled width, depth and height on the product page. Every US order ships free with no "
          "minimum from El Monte, California, 1&ndash;3 days handling plus 3&ndash;7 days in transit, and unused items "
          "can go back within 30 days."),
 "quantity": ("Compare the quantity on the listing with what the event actually needs &mdash; guests, tree height or "
              "door width &mdash; and check the pack size rather than the photo. Every US order ships free with no "
              "minimum, 1&ndash;3 days handling plus 3&ndash;7 days in transit, so order at least two weeks ahead of the date."),
 "textile": ("Check the size chart against your bed, table or window before ordering, and confirm the pocket depth or "
             "drop on the listing. Every US order ships free with no minimum, 1&ndash;3 days handling plus 3&ndash;7 days "
             "in transit, and unused items in original packaging can go back within 30 days."),
 "kitchen": ("Check the internal dimensions against what has to fit inside &mdash; a pan, a plate stack or an appliance "
             "&mdash; and the counter or aisle clearance around it. Every US order ships free with no minimum, 1&ndash;3 "
             "days handling plus 3&ndash;7 days in transit, and unused items can go back within 30 days."),
}
ANCHOR_BY_PACK = {"lighting": "furn", "decor": "furn", "seating": "furn", "bedroom-furn": "furn", "storage": "furn",
                  "tables": "furn", "outdoor": "furn", "office": "furn", "kids": "furn", "dining": "furn",
                  "bedding": "textile", "rug-textile": "textile", "bath": "textile",
                  "kitchen": "kitchen",
                  "party": "quantity", "holiday": "quantity", "christmas": "quantity", "fall": "quantity"}


def style_pack(handle):
    for pre, key in STYLE_PREFIXES:
        if handle == pre or handle.startswith(pre + "-") or ("-" + pre + "-") in ("-" + handle + "-"):
            if pre in handle:
                return key
    return None


def pick_pack(bucket, handle):
    if bucket == "bath" and re.search(r"mat|rug|towel|curtain|shower", handle):
        return "rug-textile", None
    if bucket == "style":
        st = style_pack(handle)
        for rx, p in ROOM_PACK:
            if re.search(rx, handle):
                return p, st
        return "general", st
    if bucket in ("halloween",):
        return "fall", None
    if bucket in ("pet", "other"):
        return "general", None
    return (bucket if bucket in PACK else "general"), None


def rotate(pk, handle, items):
    """按 handle 关键词把最贴合的那一问提到最前，避免「TV 柜被问几个人吃饭」。"""
    def front(idx):
        return [items[idx]] + items[:idx] + items[idx + 1:]
    if pk == "outdoor" and re.search(r"torch|tiki", handle):
        return front(5) if len(items) > 5 else items
    if pk == "storage" and re.search(r"coat|clothes|\brack|hook|basket|\bbin\b|etagere|cabinet|hutch|shed|garage|chest|organi", handle):
        return front(3)
    if pk == "tables" and re.search(r"tv-stand|media|entertainment|tv-", handle):
        return front(4)
    if pk == "tables" and re.search(r"desk|study|writing", handle):
        return front(2)
    if pk == "decor" and re.search(r"diffuser|fragrance|oil|candle|jar-", handle):
        return front(5) if len(items) > 5 else front(0)
    return items


def build(title, bucket, handle):
    pk, st = pick_pack(bucket, handle)
    # 客厅茶几 / 边几 / 电视柜归到 seating（那里有沙发+茶几的空间问答，比餐桌问答贴切）
    if pk == "tables" and re.search(r"coffee|console|accent-table|end-table|side-table|sofa|tv-stand|media|entertainment|tv-", handle):
        pk = "seating"
    # 节日下的织物类（抱枕套、throws、桌旗）用织物问答，避免被问花环尺寸
    if pk in ("fall", "christmas", "holiday") and re.search(r"throw|pillow|quilt|blanket|textile|runner|dish-cloth|table-linen", handle):
        pk = "bedding" if re.search(r"throw|pillow|quilt|blanket", handle) else "rug-textile"
    faq = []
    akey = ANCHOR_BY_PACK.get(pk)
    if akey or st:
        faq.append({"q": "What should I check before ordering from %s?" % title.strip(),
                    "a": ANCHOR[akey or "furn"]})
    items = rotate(pk, handle, list(PACK[pk]))
    if st:
        faq.append(dict(STYLE_Q[st]))
        items = items[:3]
    for it in items:
        faq.append({"q": it["q"], "a": it["a"]})
    return faq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    todo = [r for r in BUCKETS if r["handle"] not in ALREADY]
    todo.sort(key=lambda r: -r["products"])
    if a.limit:
        todo = todo[:a.limit]

    mfs, plan = [], []
    for r in todo:
        faq = build(r["title"], r["bucket"], r["handle"])
        plan.append({"handle": r["handle"], "bucket": r["bucket"], "pack": pick_pack(r["bucket"], r["handle"])[0],
                     "n": len(faq)})
        mfs.append((r["handle"], faq))

    from collections import Counter
    print("待处理集合:", len(mfs))
    for k, v in Counter(p["pack"] for p in plan).most_common():
        print("   %-14s %4d" % (k, v))
    print("示例:", plan[0])

    if not a.apply:
        print("[dry-run] 加 --apply 真写")
        print(json.dumps(build(todo[0]["title"], todo[0]["bucket"], todo[0]["handle"]), ensure_ascii=False)[:600])
        return

    # 需要 ownerId：按 handle 批量取集合 id（collections 支持 query:"handle:x" 单条，故改为全量翻页一次）
    ids = {}
    q = """query($cursor:String){ collections(first:250, after:$cursor){ pageInfo{hasNextPage endCursor}
             nodes{ id handle } } }"""
    cur = None
    while True:
        r = gql(q, {"cursor": cur})["collections"]
        for n in r["nodes"]:
            ids[n["handle"]] = n["id"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    print("拿到集合 id:", len(ids))

    done, errs = [], 0
    for i in range(0, len(mfs), 15):
        chunk = mfs[i:i + 15]
        payload = []
        for h, faq in chunk:
            if h not in ids:
                continue
            payload.append({"ownerId": ids[h], "namespace": "custom", "key": "faq_json",
                            "type": "json", "value": json.dumps(faq, ensure_ascii=False)})
        if not payload:
            continue
        r = gql(M, {"metafields": payload})["metafieldsSet"]
        if r["userErrors"]:
            errs += 1
            print("  batch %d errors: %s" % (i // 15 + 1, r["userErrors"]))
        done.extend(h for h, _ in chunk if h in ids)
        print("  batch %3d ok  (累计 %d)" % (i // 15 + 1, len(done)))

    json.dump(done, io.open(os.path.join(HERE, "..", "dist", "collection_faq_applied.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print("写入完成:", len(done), "个集合，出错批次:", errs)


if __name__ == "__main__":
    main()
