# -*- coding: utf-8 -*-
"""核验集合页答案块是否真的渲染到前台 HTML（不是只躺在 metafield 里）。

抽 12 个流量/语义各异的集合，取 metafield `custom.answer_block` 的首 6 个词，
去 storefront HTML 里找；找不到就是「后台有、前台无」，等于白写。
"""
import json
import re
import sys
import urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

HANDLES = ["dining-chairs", "rugs", "living-room-sofas", "bed-frames", "sofas",
           "sectionals", "kitchen-islands", "bar-stools", "tv-stands",
           "bathroom-vanities", "bookcases", "wardrobes"]

Q = '''query($q:String!){ collections(first:5, query:$q){ nodes { handle title
  metafield(namespace:"custom", key:"answer_block"){ value } } } }'''

ok = bad = miss = 0
rows = []
for h in HANDLES:
    try:
        nodes = gql(Q, {"q": "handle:%s" % h})["collections"]["nodes"]
    except Exception as e:
        print("%-22s GQL ERR %s" % (h, str(e)[:70]))
        continue
    if not nodes:
        print("%-22s 集合不存在" % h)
        continue
    n = nodes[0]
    blk = (n["metafield"] or {}).get("value") if n["metafield"] else None
    if not blk:
        print("%-22s 无答案块" % h)
        miss += 1
        continue
    probe = " ".join(blk.split()[:6])
    url = "https://reewii.com/collections/" + n["handle"]
    try:
        html = CLEAN.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-22s FETCH ERR %s" % (h, str(e)[:60]))
        continue
    plain = re.sub(r"<[^>]+>", " ", html)
    plain = re.sub(r"\s+", " ", plain)
    hit = probe.lower() in plain.lower()
    # 去掉首词再探一次，避免标点/实体转义导致假阴性
    probe2 = " ".join(blk.split()[:4])
    hit2 = probe2.lower() in plain.lower()
    status = "RENDER OK" if (hit or hit2) else "NOT RENDERED"
    print("%-22s %-12s words=%d  probe=\"%s\"" % (h, status, len(blk.split()), probe2[:52]))
    rows.append({"handle": h, "rendered": bool(hit or hit2), "words": len(blk.split()),
                 "block": blk})
    ok += 1 if (hit or hit2) else 0
    bad += 0 if (hit or hit2) else 1

print("\nrendered=%d  not_rendered=%d  no_block=%d" % (ok, bad, miss))
with open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\answer_block_render_check.json",
          "w", encoding="utf-8") as fh:
    json.dump(rows, fh, ensure_ascii=False, indent=2)
print("-> dist/answer_block_render_check.json")
