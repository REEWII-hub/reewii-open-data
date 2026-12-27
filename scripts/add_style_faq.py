# -*- coding: utf-8 -*-
"""给内容页（style / look / tour / inspiration）加「可见 FAQ + FAQPage」，数据源统一走
page.metafields.custom.faq_json（与数据页同一契约 [{"q","a"}]）。

本脚本：
  1) 推送 snippets/rw-style-faq.liquid（可见折叠问答 + FAQPage，单源）
  2) 在指定 JSON 模板末尾挂一个 custom-liquid section，内容 `{% render 'rw-style-faq' %}`
  3) 按 data/style_faq.json 写入 custom.faq_json / custom.faq_heading 元字段

用法：
  python scripts/add_style_faq.py --setup                 # 只做 1+2（dry-run 预览）
  python scripts/add_style_faq.py --setup --apply
  python scripts/add_style_faq.py --metafields --handles style-japandi --apply
  python scripts/add_style_faq.py --metafields --all --apply
"""
import argparse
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
SNIPPET = "snippets/rw-style-faq.liquid"
SEC_ID = "rw_style_faq"

TEMPLATES = ["templates/page.style.json", "templates/page.look.json", "templates/page.tour.json",
             "templates/page.inspiration.json", "templates/page.inspiration-living-room.json",
             "templates/page.inspiration-bedroom.json", "templates/page.inspiration-dining-room.json",
             "templates/page.inspiration-outdoor.json", "templates/page.inspiration-home-office.json",
             "templates/page.shop-by-style.json", "templates/page.room-tours.json"]

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
M_UPSERT = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename } userErrors { filename message }
  }
}
"""
M_META = """
mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) { metafields { key } userErrors { field message } }
}
"""
Q_PAGE = """
query($q: String!) { pages(first: 5, query: $q) { nodes { id handle } } }
"""

SNIPPET_BODY = r"""{%- comment -%}
  ReeWii — 内容页（风格 / 场景 / 实景案例 / 灵感聚合）的可见 FAQ + FAQPage。
  数据契约：page.metafields.custom.faq_json = [{"q":"...?","a":"..."}]
            page.metafields.custom.faq_heading = "标题"
  没有 faq_json 的页面不输出任何内容，可安全挂在所有内容页模板上。
{%- endcomment -%}
{%- assign rw_faq = page.metafields.custom.faq_json.value -%}
{%- if rw_faq != blank and rw_faq.size > 0 -%}
<div class="rw-faq page-width" id="faq">
  <h2 class="rw-faq__h">{{ page.metafields.custom.faq_heading.value | default: 'Common questions' }}</h2>
  <div class="rw-faq__list">
    {%- for item in rw_faq -%}
    <details class="rw-faq__item">
      <summary class="rw-faq__q">{{ item.q }}</summary>
      <div class="rw-faq__a">{{ item.a }}</div>
    </details>
    {%- endfor -%}
  </div>
</div>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "@id": "{{ request.origin }}{{ page.url }}#faq",
  "mainEntity": [
    {%- for item in rw_faq -%}
    {
      "@type": "Question",
      "name": {{ item.q | json }},
      "acceptedAnswer": { "@type": "Answer", "text": {{ item.a | strip_html | json }} }
    }{%- unless forloop.last -%},{%- endunless -%}
    {%- endfor -%}
  ]
}
</script>
<style>
  .rw-faq{margin:56px auto 8px;max-width:1100px;padding:0 16px}
  .rw-faq__h{font-size:1.5rem;line-height:1.25;margin:0 0 20px;font-weight:600}
  .rw-faq__item{border-bottom:1px solid rgba(0,0,0,.12);padding:14px 0}
  .rw-faq__q{cursor:pointer;font-weight:600;font-size:1.05rem;list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:flex-start}
  .rw-faq__q::-webkit-details-marker{display:none}
  .rw-faq__q::after{content:"+";font-weight:400;font-size:1.35rem;line-height:1;flex:0 0 auto}
  .rw-faq__item[open] .rw-faq__q::after{content:"\2013"}
  .rw-faq__a{padding-top:10px;line-height:1.6;opacity:.9}
  .rw-faq__a p{margin:0 0 8px}
  @media (max-width:749px){.rw-faq{margin-top:40px}.rw-faq__h{font-size:1.25rem}}
</style>
{%- endif -%}
"""


def setup(apply_):
    # 1) snippet
    inside = gql(Q, {"id": THEME, "names": [SNIPPET]})["theme"]["files"]["nodes"]
    live = ((inside[0].get("body") or {}).get("content") or "") if inside else ""
    print("snippet 现状:", "已存在 %d chars" % len(live) if inside else "不存在，将新建")
    bak = os.path.join(SNAP, "_original__snippets__rw-style-faq.liquid")
    if live and not os.path.exists(bak):
        with io.open(bak, "w", encoding="utf-8", newline="") as f:
            f.write(live)
        print("snippet 原件备份 ->", bak, len(live), "chars")
    print("snippet: live %d -> new %d chars" % (len(live), len(SNIPPET_BODY)))
    with io.open(os.path.join(SNAP, "snippets__rw-style-faq.liquid"), "w", encoding="utf-8", newline="") as f:
        f.write(SNIPPET_BODY)

    # 2) templates
    nodes = gql(Q, {"id": THEME, "names": TEMPLATES})["theme"]["files"]["nodes"]
    files = []
    for n in nodes:
        fn, raw = n["filename"], (n.get("body") or {}).get("content") or ""
        if not raw:
            print("  %-42s 读不到，跳过" % fn)
            continue
        bak = os.path.join(SNAP, "_original__" + fn.replace("/", "__"))
        if not os.path.exists(bak):
            with io.open(bak, "w", encoding="utf-8", newline="") as f:
                f.write(raw)
        if '"%s"' % SEC_ID in raw:
            print("  %-42s 已有 %s，跳过" % (fn, SEC_ID))
            continue
        sec_json = json.dumps({"type": "custom-liquid",
                               "settings": {"custom_liquid": "{% render 'rw-style-faq' %}"}},
                              ensure_ascii=False, separators=(",", ":"))
        m = re.search(r'"sections"\s*:\s*\{', raw)
        if not m:
            print("  %-42s 没有 sections，跳过" % fn)
            continue
        new = raw[:m.end()] + "\n" + json.dumps(SEC_ID) + ":" + sec_json + "," + raw[m.end():]
        m2 = re.search(r'"order"\s*:\s*\[', new)
        if m2:
            tail = new[m2.end():]
            close = tail.rindex("]")
            before = tail[:close].rstrip().rstrip(",")
            new = new[:m2.end()] + before + "," + json.dumps(SEC_ID) + tail[close:]
        else:
            print("  %-42s 没有 order，跳过" % fn)
            continue
        try:
            d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", new, flags=re.S))
            assert SEC_ID in d["sections"]
        except Exception as e:
            print("  %-42s 改完解析失败：%s" % (fn, str(e)[:60]))
            continue
        local = os.path.join(SNAP, fn.replace("/", "__"))
        with io.open(local, "w", encoding="utf-8", newline="") as f:
            f.write(new)
        files.append({"filename": fn, "body": {"type": "TEXT", "value": new}})
        print("  %-42s +%d chars（sections %d）" % (fn, len(new) - len(raw), len(d["sections"])))

    payload = [{"filename": SNIPPET, "body": {"type": "TEXT", "value": SNIPPET_BODY}}] + files
    if not apply_:
        print("\n[dry-run] 将写入 %d 个文件，加 --apply 执行" % len(payload))
        return
    r = gql(M_UPSERT, {"themeId": THEME, "files": payload})
    print(json.dumps(r, ensure_ascii=False)[:400])
    print("userErrors:", r["themeFilesUpsert"]["userErrors"])


def write_metafields(handles, apply_, data_file="style_faq.json"):
    data = json.load(io.open(os.path.join(ROOT, "data", data_file), encoding="utf-8"))
    mfs = []
    for h in handles:
        key = h[len("style-"):] if h.startswith("style-") else h
        if key not in data:
            print("  %-42s %s 里没有，跳过" % (h, data_file))
            continue
        pid = gql(Q_PAGE, {"q": "handle:" + h})["pages"]["nodes"]
        if not pid:
            print("  %-42s Admin 里找不到该页面，跳过" % h)
            continue
        page_id = pid[0]["id"]
        item = data[key]
        mfs.append({"ownerId": page_id, "namespace": "custom", "key": "faq_json",
                    "type": "json", "value": json.dumps(item["faq"], ensure_ascii=False)})
        if item.get("heading"):
            mfs.append({"ownerId": page_id, "namespace": "custom", "key": "faq_heading",
                        "type": "single_line_text_field", "value": item["heading"]})
        print("  %-42s %d 问" % (h, len(item["faq"])))
    if not apply_:
        print("\n[dry-run] 将写 %d 条元字段" % len(mfs))
        return
    for i in range(0, len(mfs), 20):
        r = gql(M_META, {"metafields": mfs[i:i + 20]})
        print("  batch %d: %s" % (i // 20 + 1, r["metafieldsSet"]["userErrors"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--metafields", action="store_true")
    ap.add_argument("--handles", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--data", default="style_faq.json", help="data/ 下的 FAQ 数据文件名")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if a.setup:
        setup(a.apply)
    if a.metafields:
        if a.all:
            data = json.load(io.open(os.path.join(ROOT, "data", a.data), encoding="utf-8"))
            handles = list(data) if a.data != "style_faq.json" else ["style-" + k for k in data]
        else:
            handles = a.handles
        write_metafields(handles, a.apply, a.data)


if __name__ == "__main__":
    main()
