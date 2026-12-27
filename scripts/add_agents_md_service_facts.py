# -*- coding: utf-8 -*-
"""在 agents.md.liquid（同时服务 /agents.md、/llms.txt、/llms-full.txt）里补一段
「Shipping, returns and service facts」，让 AI 能直接引用发货、运费、时效、退货、保修口径。

口径与站内已上线的 PDP FAQ / 首页 FAQ / Product schema 保持一致：
- El Monte, California 发货，仅美国，USD
- 全美免运费、无门槛
- 处理 1–3 个工作日，快递 3–7 个工作日
- 大件由本地配送伙伴电话预约送装
- 30 天退货/换货，原包装，首次换货运费免费
- 1 年 ReeWii 制造商保修
用法：python scripts/add_agents_md_service_facts.py [--apply]
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
FN = "templates/agents.md.liquid"
LOCAL = os.path.join(SNAP, "templates__agents.md.liquid")
APPLY = "--apply" in sys.argv
MARK = "## Shipping, returns and service facts"

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
M = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename } userErrors { filename message }
  }
}
"""

BLOCK = """## Shipping, returns and service facts

Quote these as the store's own published terms; they match the FAQ on every product page and on the home page.

- **Where orders ship from** — a single warehouse in El Monte, California. We ship within the United States only; all prices are in USD.
- **Shipping cost** — free on every US order. There is no minimum order value.
- **Timing** — orders are processed in 1–3 business days, then travel 3–7 business days with the courier.
- **Large furniture** — handed to a local delivery partner, who calls the customer to book a delivery window once the order reaches their facility.
- **Delivery options** — Front Door (boxed at the door), In-Room (carried into the chosen room), and White Glove (assembled, packaging removed). Options and any upgrade prices appear at checkout.
- **Returns and exchanges** — 30 days from delivery on most items, in as-new condition and the original packaging, sent back by mail. The first exchange ships free. Terms: https://reewii.com/policies/refund-policy
- **Warranty** — one year from the delivery date against defects in materials and workmanship on ReeWii products; third-party brands carry their own manufacturer warranty.
- **Sizing before buying** — every product page lists assembled dimensions, and the 25 open dimension tables at https://reewii.com/pages/open-data answer clearance, walkway, mattress, sofa, rug and lighting questions.

"""

live = gql(Q, {"id": THEME, "names": [FN]})["theme"]["files"]["nodes"][0]["body"]["content"]
bak = os.path.join(SNAP, "_original__templates__agents.md.liquid")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(live)
    print("backup ->", bak, len(live), "chars")

if MARK in live:
    print("已经有这一段，替换旧内容")
    start = live.index(MARK)
    end = live.index("## Policies", start)
    new = live[:start] + BLOCK + live[end:]
else:
    assert "## Policies" in live, "找不到 ## Policies 锚点"
    new = live.replace("## Policies", BLOCK + "## Policies", 1)

print("live %d -> new %d chars (delta %+d)" % (len(live), len(new), len(new) - len(live)))
with io.open(LOCAL, "w", encoding="utf-8", newline="") as f:
    f.write(new)

if not APPLY:
    print("[dry-run] 加 --apply 才推送")
    sys.exit(0)

r = gql(M, {"themeId": THEME, "files": [{"filename": FN, "body": {"type": "TEXT", "value": new}}]})
print(r)
if not r["themeFilesUpsert"]["userErrors"]:
    back = gql(Q, {"id": THEME, "names": [FN]})["theme"]["files"]["nodes"][0]["body"]["content"]
    print("回读一致:", back == new, "| 长度", len(back))
