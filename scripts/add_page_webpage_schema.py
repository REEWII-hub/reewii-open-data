# -*- coding: utf-8 -*-
"""给 20 个缺 WebPage 族 schema 的 /pages/* 补一个类型正确的节点，并给 3 个页面补面包屑。

- 新建 snippets/rw-page-webpage-schema.liquid：按 handle 白名单输出 WebPage / AboutPage /
  ContactPage / TechArticle，白名单外的页面不输出任何内容（可安全挂到通用模板上）。
- 复用主题已有的 rw-breadcrumbs section，补到 contact / seasonal / b2b-registration 三个模板。
- 所有改动 dry-run 预览，--apply 才写。备份落 theme_snapshot/pdp/_original__*。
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
SNIP = "snippets/rw-page-webpage-schema.liquid"
SEC_ID = "rw_webpage_schema"
BC_SEC = "rw_breadcrumbs"

# handle -> schema.org 类型
HANDLES = {
    "contact": "ContactPage",
    "about": "AboutPage",
    "about-us": "AboutPage",
    "data-sharing-opt-out": "WebPage",
    "bulk-order": "WebPage",
    "log-in-to-view-price": "WebPage",
    "free-interior-design-service": "WebPage",
    "llms-txt": "WebPage",
    "refund-policy": "WebPage",
    "shipping-policy": "WebPage",
    "terms-of-service": "WebPage",
    "legal-notice": "WebPage",
    "seasonal": "WebPage",
    "winter": "WebPage",
    "spring": "WebPage",
    "summer": "WebPage",
    "fall": "WebPage",
    "open-data-changelog": "TechArticle",
    "apartment-furniture-clearance-chart": "TechArticle",
    "ada-vs-design-guideline-clearance": "TechArticle",
}

TEMPLATES = ["templates/page.json", "templates/page.content.json", "templates/page.about-us.json",
             "templates/page.bulk-order.json", "templates/page.interior-design-service.json",
             "templates/page.legal.json", "templates/page.winter.json", "templates/page.spring.json",
             "templates/page.summer.json", "templates/page.fall.json", "templates/page.seasonal.json",
             "templates/page.contact.json", "templates/page.b2b-registration.json"]
BC_TEMPLATES = ["templates/page.contact.json", "templates/page.seasonal.json",
                "templates/page.b2b-registration.json"]

SNIP_BODY = r"""{%- comment -%}
  ReeWii — 给缺少 WebPage 族结构化数据的 /pages/* 补节点（2026-12-26）。
  白名单外不输出，可安全挂在通用模板上。类型按页面性质区分：
  ContactPage / AboutPage / TechArticle（长文参考页）/ WebPage（其余）。
{%- endcomment -%}
{%- assign h = page.handle -%}
{%- assign tt = '' -%}
{%- if h == 'contact' -%}{%- assign tt = 'ContactPage' -%}
{%- elsif h == 'about' or h == 'about-us' -%}{%- assign tt = 'AboutPage' -%}
{%- elsif h == 'open-data-changelog' or h == 'apartment-furniture-clearance-chart' or h == 'ada-vs-design-guideline-clearance' -%}{%- assign tt = 'TechArticle' -%}
{%- elsif h == 'data-sharing-opt-out' or h == 'bulk-order' or h == 'log-in-to-view-price' or h == 'free-interior-design-service' or h == 'llms-txt' or h == 'refund-policy' or h == 'shipping-policy' or h == 'terms-of-service' or h == 'legal-notice' or h == 'seasonal' or h == 'winter' or h == 'spring' or h == 'summer' or h == 'fall' -%}{%- assign tt = 'WebPage' -%}{%- endif -%}
{%- if tt != '' -%}
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "{{ tt }}",
  "@id": {{ request.origin | append: page.url | append: '#webpage' | json }},
  "url": {{ request.origin | append: page.url | json }},
  "name": {{ page.title | json }},
  "description": {{ page.metafields.custom.meta_description.value | default: page.title | strip_html | truncate: 160 | json }},
  "inLanguage": "en-US",
  "dateModified": {{ page.updated_at | date: '%Y-%m-%dT%H:%M:%S%:z' | json }},
  "isPartOf": { "@type": "WebSite", "name": {{ shop.name | json }}, "url": {{ request.origin | json }} }
}
</script>
{%- endif -%}
"""


def snap_bak(fn, raw):
    bak = os.path.join(SNAP, "_original__" + fn.replace("/", "__"))
    if not os.path.exists(bak):
        with io.open(bak, "w", encoding="utf-8", newline="") as f:
            f.write(raw)


def insert_section(raw, sec_id, sec_json):
    m = re.search(r'"sections"\s*:\s*\{', raw)
    if not m:
        return None
    new = raw[:m.end()] + "\n" + json.dumps(sec_id) + ":" + sec_json + "," + raw[m.end():]
    m2 = re.search(r'"order"\s*:\s*\[', new)
    if not m2:
        return None
    tail = new[m2.end():]
    close = tail.rindex("]")
    before = tail[:close].rstrip().rstrip(",")
    new = new[:m2.end()] + before + "," + json.dumps(sec_id) + tail[close:]
    try:
        json.loads(re.sub(r"^\s*/\*.*?\*/", "", new, flags=re.S))
    except Exception:
        return None
    return new


def run(apply_):
    q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    names = [SNIP] + TEMPLATES
    nodes = gql(q, {"id": THEME, "f": names})["theme"]["files"]["nodes"]
    have = {n["filename"]: (n["body"] or {}).get("content") or "" for n in nodes}
    missing = [t for t in TEMPLATES if t not in have]
    if missing:
        print("模板不存在，跳过:", missing)

    files = [{"filename": SNIP, "body": {"type": "TEXT", "value": SNIP_BODY}}]
    with io.open(os.path.join(SNAP, "snippets__rw-page-webpage-schema.liquid"), "w",
                 encoding="utf-8", newline="") as f:
        f.write(SNIP_BODY)
    print("%-44s 新建/覆盖 %d chars" % (SNIP, len(SNIP_BODY)))

    for t in sorted(set(TEMPLATES + BC_TEMPLATES)):
        raw = have.get(t)
        if not raw:
            continue
        snap_bak(t, raw)
        new = raw
        notes = []
        if t in TEMPLATES and ('"%s"' % SEC_ID) not in new:
            sec_json = json.dumps({"type": "custom-liquid",
                                   "settings": {"custom_liquid": "{% render 'rw-page-webpage-schema' %}"}},
                                  ensure_ascii=False, separators=(",", ":"))
            got = insert_section(new, SEC_ID, sec_json)
            if got:
                new = got
                notes.append("webpage +%d" % (len(new) - len(raw)))
        if t in BC_TEMPLATES and ('"%s"' % BC_SEC) not in new:
            got = insert_section(new, BC_SEC, json.dumps({"type": "rw-breadcrumbs", "settings": {}}))
            if got:
                new = got
                notes.append("breadcrumb")
        if new == raw:
            print("%-44s 无需改动/跳过" % t)
            continue
        with io.open(os.path.join(SNAP, t.replace("/", "__")), "w", encoding="utf-8", newline="") as f:
            f.write(new)
        files.append({"filename": t, "body": {"type": "TEXT", "value": new}})
        print("%-44s %s（%d chars）" % (t, ", ".join(notes), len(new)))

    print("\n待写文件:", len(files))
    if not apply_:
        print("[dry-run] 加 --apply 执行")
        return
    M = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId:$themeId, files:$files){
        upsertedThemeFiles{ filename } userErrors{ filename message }
      }
    }"""
    r = gql(M, {"themeId": THEME, "files": files})["themeFilesUpsert"]
    print("userErrors:", r["userErrors"])
    print("upserted:", [x["filename"] for x in r["upsertedThemeFiles"]])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    run(a.apply)
