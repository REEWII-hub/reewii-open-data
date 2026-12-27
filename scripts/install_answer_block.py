# -*- coding: utf-8 -*-
"""Create theme snippet rw-answer-block.liquid and wire it into layout/theme.liquid."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]

def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r

SNIPPET = r"""{%- comment -%}
  ReeWii GEO: 集合页「答案块」
  ------------------------------------------------------------------
  为什么要有它：AI 引擎引用的是自包含、带单位、带口径和更新日期的短句，
  而不是长段落。这个块只在集合有 custom.answer_block 时输出，没有就完全不渲染，
  页面行为与现在一致。

  数据契约：
    collection.metafields.custom.answer_block  -> 40-60 词的定义式答案（纯文本）
    collection.metafields.custom.answer_note   -> 一行口径：单位 / 条目数 / 核对日期
{%- endcomment -%}

{%- assign rw_ab = collection.metafields.custom.answer_block.value -%}
{%- assign rw_an = collection.metafields.custom.answer_note.value -%}

{%- if rw_ab != blank -%}
  <section class="rw-aba" aria-labelledby="rw-aba-h">
    <div class="rw-aba__in">
      <h2 class="rw-aba__h" id="rw-aba-h">Quick answer</h2>
      <p class="rw-aba__a">{{ rw_ab | escape }}</p>
      {%- if rw_an != blank -%}
        <p class="rw-aba__n">{{ rw_an | escape }}</p>
      {%- endif -%}
    </div>
  </section>
  {% style %}
    .rw-aba{padding:6px 0 18px}
    .rw-aba__in{max-width:1900px;margin:0 auto;padding:0 clamp(16px,4vw,88px)}
    .rw-aba__h{margin:0 0 8px;font-size:11px;line-height:1.3;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#8a8a8a}
    .rw-aba__a{margin:0;max-width:78ch;font-size:clamp(14px,1.05vw,16px);line-height:1.65;color:#2b2b2b}
    .rw-aba__n{margin:8px 0 0;max-width:78ch;font-size:11.5px;line-height:1.5;color:#8a8a8a}
  {% endstyle %}
{%- endif -%}
"""

NEW_LINES = ("    {% if template.name == 'collection' %}{% if template.suffix == blank or template.suffix == 'small-collection' %}{% render 'rw-collection-hero' %}{% endif %}{% endif %}\n"
             "    {%- comment -%} RW-GEO-ANSWER-BLOCK — \u96c6\u5408\u9875\u7b54\u6848\u5757\uff1a\u53ea\u8bfb collection.metafields.custom.answer_block\uff0c\u65e0\u6570\u636e\u4e0d\u8f93\u51fa {%- endcomment -%}\n"
             "    {%- if template.name == 'collection' -%}{%- render 'rw-answer-block' -%}{%- endif -%}\n")
OLD_LINE = "    {% if template.name == 'collection' %}{% if template.suffix == blank or template.suffix == 'small-collection' %}{% render 'rw-collection-hero' %}{% endif %}{% endif %}\n"

# 1) read current layout
Q = """query($id:ID!){ theme(id:$id){ id name files(first:5, filenames:["layout/theme.liquid"]){ nodes{ filename size } } } }"""
r = gql(Q, {"id": THEME})["data"]["theme"]
print("theme:", r["name"], r["files"]["nodes"])

FQ = """query($id:ID!){ theme(id:$id){ files(first:2, filenames:["layout/theme.liquid"]){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
f = gql(FQ, {"id": THEME})["data"]["theme"]["files"]["nodes"][0]
layout = f["body"]["content"]
io.open(BASE + r"\dist\theme_layout_before_answer_block.liquid", "w", encoding="utf-8").write(layout)
print("layout chars:", len(layout), "| hero line present:", OLD_LINE in layout)
if OLD_LINE not in layout:
    raise SystemExit("hero line not found verbatim - aborting without writing")

patched = layout.replace(OLD_LINE, NEW_LINES, 1)

# 2) upload snippet + patched layout in one call
UP = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$themeId, files:$files){
    upsertedThemeFiles{ filename }
    userErrors{ field message }
  }
}"""
files = [
    {"filename": "snippets/rw-answer-block.liquid", "body": {"type": "TEXT", "value": SNIPPET}},
    {"filename": "layout/theme.liquid", "body": {"type": "TEXT", "value": patched}},
]
r = gql(UP, {"themeId": THEME, "files": files})
ue = r["data"]["themeFilesUpsert"]["userErrors"]
print("upsert userErrors:", ue if ue else "none")
print("upserted:", [x["filename"] for x in r["data"]["themeFilesUpsert"]["upsertedThemeFiles"]])

# 3) read back
CH = """query($id:ID!){ theme(id:$id){ files(first:3, filenames:["layout/theme.liquid","snippets/rw-answer-block.liquid"]){ nodes{ filename size } } } }"""
print(gql(CH, {"id": THEME})["data"]["theme"]["files"]["nodes"])
