# -*- coding: utf-8 -*-
"""把 PDP 场景卡片改成可点（a 链接到对应场景集合）+ 桌面撑满 + 手机横滑。

做法：现读线上 sections/pdp-scenarios.liquid，按精确片段替换生成新版，备份原件后 upsert，再回读比对。
用法：python scripts/fix_pdp_scenarios_clickable.py [--apply]
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILE = "sections/pdp-scenarios.liquid"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
APPLY = "--apply" in sys.argv

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
M = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename } userErrors { filename message }
  }
}
"""

cur = gql(Q, {"id": THEME, "names": [FILE]})["theme"]["files"]["nodes"][0]
c = (cur.get("body") or {}).get("content") or ""
print("live len:", len(c))
with io.open(os.path.join(SNAP, "sections__pdp-scenarios.liquid"), "w", encoding="utf-8", newline="") as f:
    f.write(c)

bak = os.path.join(SNAP, "_original__sections__pdp-scenarios.liquid")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(c)
    print("backup ->", bak)

new = c

# ---------- 1) CSS：桌面撑满、手机横滑、卡片可点视觉 ----------
OLD_CSS = u'    .pdp-scn__grid { display: grid; gap: 20px; grid-template-columns: repeat(auto-fit, minmax(230px, 262px)); }\n'
NEW_CSS = (
    u'    /* 卡片撑满一行（原来 max 262px 会留一大块空白），手机端改为横滑条 */\n'
    u'    .pdp-scn__grid { display: grid; gap: 20px; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); }\n'
)
assert OLD_CSS in new, "grid css not found"
new = new.replace(OLD_CSS, NEW_CSS, 1)

OLD_CARD = u'    .pdp-scn__card { background: #fff; border: 1px solid #ece5dd; border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; }\n'
NEW_CARD = (
    u'    .pdp-scn__card { background: #fff; border: 1px solid #ece5dd; border-radius: 14px; overflow: hidden; '
    u'display: flex; flex-direction: column; color: inherit; text-decoration: none; cursor: pointer; '
    u'transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }\n'
    u'    .pdp-scn__card:hover, .pdp-scn__card:focus-visible { transform: translateY(-2px); border-color: #d8c9b6; '
    u'box-shadow: 0 10px 26px rgba(74, 55, 38, .12); outline: none; }\n'
    u'    .pdp-scn__card:focus-visible { box-shadow: 0 0 0 3px rgba(164, 136, 111, .35); }\n'
    u'    .pdp-scn__cta { margin: 10px 0 0; font-size: 13px; font-weight: 600; color: #8a6a4b; display: inline-flex; '
    u'align-items: center; gap: 6px; }\n'
    u'    .pdp-scn__card:hover .pdp-scn__cta { color: #5f4229; }\n'
)
assert OLD_CARD in new, "card css not found"
new = new.replace(OLD_CARD, NEW_CARD, 1)

OLD_MQ = u"""    @media (max-width: 767px) {
      .pdp-scn__title { font-size: 22px; }
    }
"""
NEW_MQ = u"""    @media (max-width: 767px) {
      .pdp-scn__title { font-size: 22px; }
      /* 手机：一条可滑动的卡片带，右侧露半个卡片提示还能滑 */
      .pdp-scn__grid {
        display: flex; flex-wrap: nowrap; gap: 14px;
        overflow-x: auto; overflow-y: hidden;
        scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch;
        scrollbar-width: none; padding-bottom: 4px;
      }
      .pdp-scn__grid::-webkit-scrollbar { display: none; }
      .pdp-scn__card { flex: 0 0 78%; scroll-snap-align: start; }
    }
"""
assert OLD_MQ in new, "mobile media query not found"
new = new.replace(OLD_MQ, NEW_MQ, 1)

# ---------- 2) 场景 key -> 集合 handle（在 when/else 行后插入 assign） ----------
KEYMAP = [
    ("living-room", "living-room"),
    ("bedroom", "bedroom"),
    ("dining-kitchen", "dining-and-kitchen"),
    ("home-office", "home-office"),
    ("outdoor", "outdoor"),
    ("small-spaces", "small-spaces"),
    ("storage", "storage"),
    ("entryway", "entryway"),
]

# case 前面先声明默认值，避免未定义
OLD_CASE = u"            case k\n"
NEW_CASE = u"            assign scn_handle = ''\n            case k\n"
assert OLD_CASE in new, "case anchor not found"
new = new.replace(OLD_CASE, NEW_CASE, 1)

for key, handle in KEYMAP:
    old = u"              when '%s'\n" % key
    assert old in new, "when anchor not found: %s" % key
    new = new.replace(old, old + u"                assign scn_handle = '%s'\n" % handle, 1)

assert u"              else\n" in new
new = new.replace(u"              else\n", u"              else\n                assign scn_handle = ''\n", 1)

# ---------- 3) 解析链接 + 卡片改成 a ----------
OLD_ASSIGN = u"""            assign idx = pid_seed | plus: forloop.index0 | modulo: 6 | plus: 1
            assign img_name = folder | append: '-0' | append: idx | append: '.jpg'
          -%}"""
NEW_ASSIGN = u"""            assign idx = pid_seed | plus: forloop.index0 | modulo: 6 | plus: 1
            assign img_name = folder | append: '-0' | append: idx | append: '.jpg'

            # 卡片要能点：先按场景找对应集合；集合为空或没有商品时退回商品自己的第一个集合；
            # 再没有就退回全站商品列表，保证链接永远可用。
            assign scn_coll = collections[scn_handle]
            if scn_coll != blank and scn_coll.products_count > 0
              assign scn_url = scn_coll.url
              assign scn_cta_label = scn_coll.title
            elsif product.collections.size > 0
              assign scn_url = product.collections.first.url
              assign scn_cta_label = product.collections.first.title
            else
              assign scn_url = routes.all_products_collection_url
              assign scn_cta_label = 'All products'
            endif
          -%}"""
assert OLD_ASSIGN in new, "assign anchor not found"
new = new.replace(OLD_ASSIGN, NEW_ASSIGN, 1)

OLD_HTML = u"""            <article class="pdp-scn__card">
              <div class="pdp-scn__media">"""
NEW_HTML = u"""            <a class="pdp-scn__card" href="{{ scn_url }}" aria-label="Shop {{ label | escape }} picks: {{ scn_cta_label | escape }}">
              <div class="pdp-scn__media">"""
assert OLD_HTML in new, "card html open not found"
new = new.replace(OLD_HTML, NEW_HTML, 1)

OLD_BODY = u"""                <p class="pdp-scn__text">{{ text }}</p>
              </div>
            </article>"""
NEW_BODY = u"""                <p class="pdp-scn__text">{{ text }}</p>
                <p class="pdp-scn__cta">Shop {{ scn_cta_label }} <span aria-hidden="true">&rarr;</span></p>
              </div>
            </a>"""
assert OLD_BODY in new, "card html close not found"
new = new.replace(OLD_BODY, NEW_BODY, 1)

print("new len:", len(new), "delta", len(new) - len(c))
print("sanity: scn_handle count", new.count("assign scn_handle"))
print("sanity: <a class=", new.count('class="pdp-scn__card"'), "article left", new.count("<article"))

if not APPLY:
    out = os.path.join(SNAP, "sections__pdp-scenarios.new.liquid")
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("[dry-run] 新文件预览 ->", out)
    sys.exit(0)

r = gql(M, {"themeId": THEME, "files": [{"filename": FILE, "body": {"type": "TEXT", "value": new}}]})
print(r)
errs = r["themeFilesUpsert"]["userErrors"]
print("userErrors:", errs)
if not errs:
    with io.open(os.path.join(SNAP, "sections__pdp-scenarios.liquid"), "w", encoding="utf-8", newline="") as f:
        f.write(new)
    back = gql(Q, {"id": THEME, "names": [FILE]})["theme"]["files"]["nodes"][0]
    bc = (back.get("body") or {}).get("content") or ""
    print("readback ok:", bc == new, "| has anchor:", '<a class="pdp-scn__card"' in bc,
          "| has cta:", "pdp-scn__cta" in bc, "| 262 cap gone:", "262px" not in bc)
