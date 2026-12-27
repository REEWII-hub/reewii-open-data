# -*- coding: utf-8 -*-
"""给首页（templates/index.json）加一块品牌级 FAQ：可见问答 + FAQPage 结构化数据。

做法：使用主题自带的 faq section（`enable_microdata_schema: true` 时自出 FAQPage），
把新 section 追加到 sections 与 order 末尾。文本级插入，尽量不动原文件其余字节。
用法：python scripts/add_home_faq.py [--apply]
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
LOCAL = os.path.join(SNAP, "templates__index.json")
APPLY = "--apply" in sys.argv
SEC_ID = "rw_home_faq"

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

QA = [
    ("Where does ReeWii ship from, and how long does delivery take?",
     "<p>Orders ship from our warehouse in El Monte, California, and we deliver across the United States. "
     "Most orders are processed in 1&ndash;3 business days and then travel 3&ndash;7 business days with the courier. "
     "Large furniture is handed to a local delivery partner, who calls you to book a delivery window once your order reaches their facility.</p>"),
    ("Does ReeWii offer free shipping?",
     "<p>Yes. Shipping is free on every US order, with no minimum spend. Delivery options and any optional "
     "upgrades, such as room-of-choice or white glove service, are shown at checkout.</p>"),
    ("What is ReeWii's return policy?",
     "<p>You have 30 days from delivery to return most items in as-new condition and the original packaging. "
     "Returns are sent back by mail, and your first exchange ships free. The full terms are in our "
     "<a href=\"/pages/refund-policy\">returns and refunds policy</a>.</p>"),
    ("What does ReeWii sell?",
     "<p>ReeWii is a US-based online furniture and home decor retailer. We carry living room, bedroom, dining "
     "and kitchen, home office and outdoor furniture, plus lighting, storage and decor &mdash; sized for US homes "
     "and apartments.</p>"),
    ("Can I check exact dimensions before I buy?",
     "<p>Yes. Every product page lists the assembled dimensions, and our open data library publishes 25 furniture "
     "dimension tables &mdash; clearance, walkway, mattress, sofa, rug and lighting measurements &mdash; as free "
     "CC BY 4.0 datasets you can read on the page or download as CSV and JSON from "
     "<a href=\"/pages/open-data\">ReeWii Open Data</a>.</p>"),
    ("Can I order in bulk or for a business?",
     "<p>Yes. We take bulk and trade orders for offices, rentals and staging projects. Send the items and "
     "quantities through our <a href=\"/pages/bulk-order\">bulk order page</a> and our team replies with pricing "
     "and lead times.</p>"),
]

section = {
    "type": "faq",
    "settings": {
        "heading": "Common Questions About Shopping at ReeWii",
        "heading_size": "medium",
        "heading_tag": "h2",
        "heading_alignment": "left",
        "highlight_effect": "underline",
        "text_transform": "none",
        "collapsible": True,
        "show_view_all_button": "",
        "view_all_position": "top",
        "view_all_button_style": "direction_link",
        "button_link": "",
        "open_new_window": False,
        "show_additional_content": "none",
        "additional_information": "",
        "additional_content_alignment": "left",
        "enable_microdata_schema": True,
        "desktop_layout": "2",
        "image_alignment": "right",
        "desktop_height": "400px",
        "image_alignment_mobile": "left",
        "mobile_height": "250px",
        "section_width": "page-width",
        "padding_top": 0,
        "padding_bottom": 40,
        "show_section_divider": False,
        "color_scheme_light": "",
        "color_scheme_dark": "",
    },
    "blocks": {},
}
for i, (q, a) in enumerate(QA, 1):
    section["blocks"]["faq_q%02d" % i] = {
        "type": "frequently_asked_question",
        "settings": {
            "icon": "none",
            "another_icon": "",
            "heading": q,
            "row_content": a,
            "highlight_effect": "underline",
            "text_transform": "none",
        },
    }
# 这些模板是带 block_order 的老式 JSON section，缺 block_order 时 blocks 不渲染（schema 会是空 mainEntity）
section["block_order"] = list(section["blocks"].keys())

live = gql(Q, {"id": THEME, "names": ["templates/index.json"]})["theme"]["files"]["nodes"][0]["body"]["content"]
bak = os.path.join(SNAP, "_original__templates__index.json")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(live)
    print("backup ->", bak, len(live), "chars")

# 幂等：从原件重建（原件是首次改动前抓的干净版本）
live = io.open(bak, encoding="utf-8", newline="").read()
print("以原件为基（%d chars），线上现有 %d chars" % (len(live), len(
    gql(Q, {"id": THEME, "names": ["templates/index.json"]})["theme"]["files"]["nodes"][0]["body"]["content"])))

sec_json = json.dumps(section, ensure_ascii=False, separators=(",", ":"))
# 在 "sections": { 之后插入
m = re.search(r'"sections"\s*:\s*\{', live)
assert m, "找不到 sections"
new = live[:m.end()] + "\n" + json.dumps(SEC_ID) + ":" + sec_json + "," + live[m.end():]
# 在 order 数组末尾追加
m2 = re.search(r'"order"\s*:\s*\[', new)
assert m2, "找不到 order"
tail = new[m2.end():]
mm = re.match(r'\s*\]', tail)
if mm:
    new = new[:m2.end()] + json.dumps(SEC_ID) + tail
else:
    close = tail.rindex("]")
    before = tail[:close].rstrip()
    new = new[:m2.end()] + before + "," + json.dumps(SEC_ID) + tail[close:]

# 校验：剥掉开头注释后能解析，且 section 数 +1
body = re.sub(r"^\s*/\*.*?\*/", "", new, flags=re.S)
d = json.loads(body)
print("section 数:", len(d["sections"]), "| order 末位:", d["order"][-1],
      "| FAQ 块数:", len(d["sections"][SEC_ID]["blocks"]))
assert d["order"][-1] == SEC_ID and SEC_ID in d["sections"]

with io.open(LOCAL, "w", encoding="utf-8", newline="") as f:
    f.write(new)
print("本地写入:", LOCAL, len(new), "chars (原", len(live), ")")

if not APPLY:
    print("[dry-run] 加 --apply 才推送")
    sys.exit(0)

r = gql(M, {"themeId": THEME, "files": [{"filename": "templates/index.json",
                                        "body": {"type": "TEXT", "value": new}}]})
print(json.dumps(r, ensure_ascii=False)[:400])
errs = r["themeFilesUpsert"]["userErrors"]
print("userErrors:", errs)
if not errs:
    back = gql(Q, {"id": THEME, "names": ["templates/index.json"]})["theme"]["files"]["nodes"][0]["body"]["content"]
    print("回读一致:", back == new, "| 长度", len(back))
