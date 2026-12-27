# -*- coding: utf-8 -*-
"""收尾 3 个长文/图表页的 FAQ 覆盖：
- lighting-placement：可见 FAQ（rw_style_faq）+ FAQPage
- apartment-furniture-clearance-chart / ada-vs-design-guideline-clearance：
  页面正文已有「Questions people ask」可见问答，只补 FAQPage（schema-only，问答文本与可见段落逐字一致，避免重复展示）

用法：
  python scripts/add_tail_faq.py --setup            # dry-run 预览
  python scripts/add_tail_faq.py --setup --apply
  python scripts/add_tail_faq.py --metafields --apply
  python scripts/add_tail_faq.py --verify
"""
import argparse
import io
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa
import add_style_faq as A  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
DATA = "pages_faq_tail.json"
SNIPPET_ONLY = "snippets/rw-faq-schema-only.liquid"
SEC_VIS = "rw_style_faq"
SEC_ONLY = "rw_faq_schema_only"
TEMPLATES = ["templates/page.json"]

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}

SNIPPET_ONLY_BODY = r"""{%- comment -%}
  ReeWii — 仅输出 FAQPage 结构化数据，不重复渲染可见问答。
  用于正文已有「Questions people ask」段落的页面：元字段 custom.faq_json 存同一批问答，
  custom.faq_schema_only = true 时才输出，保证 schema 文本与页面可见文本逐字一致。
{%- endcomment -%}
{%- assign rw_faq = page.metafields.custom.faq_json.value -%}
{%- assign rw_only = page.metafields.custom.faq_schema_only.value -%}
{%- if rw_faq != blank and rw_faq.size > 0 and rw_only == true -%}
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
{%- endif -%}
"""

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


def add_section(raw, sec_id, liquid):
    """把 custom-liquid section 追加进 JSON 模板的 sections 与 order。"""
    if '"%s"' % sec_id in raw:
        return raw, False
    sec_json = json.dumps({"type": "custom-liquid",
                           "settings": {"custom_liquid": liquid}},
                          ensure_ascii=False, separators=(",", ":"))
    m = re.search(r'"sections"\s*:\s*\{', raw)
    if not m:
        raise SystemExit("没有 sections")
    new = raw[:m.end()] + "\n" + json.dumps(sec_id) + ":" + sec_json + "," + raw[m.end():]
    m2 = re.search(r'"order"\s*:\s*\[', new)
    if m2:
        tail = new[m2.end():]
        close = tail.rindex("]")
        before = tail[:close].rstrip().rstrip(",")
        new = new[:m2.end()] + before + "," + json.dumps(sec_id) + tail[close:]
    else:
        raise SystemExit("没有 order")
    json.loads(re.sub(r"^\s*/\*.*?\*/", "", new, flags=re.S))
    return new, True


def setup(apply_):
    inside = gql(Q, {"id": THEME, "names": [SNIPPET_ONLY]})["theme"]["files"]["nodes"]
    live = ((inside[0].get("body") or {}).get("content") or "") if inside else ""
    print("snippet %s : %s" % (SNIPPET_ONLY, "exists %d chars" % len(live) if live else "new"))
    with io.open(os.path.join(SNAP, "snippets__rw-faq-schema-only.liquid"), "w",
                 encoding="utf-8", newline="") as f:
        f.write(SNIPPET_ONLY_BODY)

    nodes = gql(Q, {"id": THEME, "names": TEMPLATES})["theme"]["files"]["nodes"]
    files = [{"filename": SNIPPET_ONLY, "body": {"type": "TEXT", "value": SNIPPET_ONLY_BODY}}]
    for n in nodes:
        fn, raw = n["filename"], (n.get("body") or {}).get("content") or ""
        if not raw:
            print("  %-32s 读不到，跳过" % fn)
            continue
        bak = os.path.join(SNAP, "_original__" + fn.replace("/", "__"))
        if not os.path.exists(bak):
            with io.open(bak, "w", encoding="utf-8", newline="") as f:
                f.write(raw)
        new = raw
        for sec, liq in ((SEC_VIS, "{% render 'rw-style-faq' %}"),
                         (SEC_ONLY, "{% render 'rw-faq-schema-only' %}")):
            new, changed = add_section(new, sec, liq)
            print("  %-32s %s %s" % (fn, sec, "挂上" if changed else "已存在"))
        if new == raw:
            print("  %-32s 无改动" % fn)
            continue
        with io.open(os.path.join(SNAP, fn.replace("/", "__")), "w",
                     encoding="utf-8", newline="") as f:
            f.write(new)
        files.append({"filename": fn, "body": {"type": "TEXT", "value": new}})
        print("  %-32s +%d chars" % (fn, len(new) - len(raw)))

    if not apply_:
        print("\n[dry-run] 将写入 %d 个文件，加 --apply 执行" % len(files))
        return
    r = gql(M_UPSERT, {"themeId": THEME, "files": files})
    print("upsert:", [f["filename"] for f in r["themeFilesUpsert"]["upsertedThemeFiles"]])
    print("userErrors:", r["themeFilesUpsert"]["userErrors"])


def metafields(apply_):
    data = json.load(io.open(os.path.join(ROOT, "data", DATA), encoding="utf-8"))
    mfs = []
    for h, item in data.items():
        pid = gql(Q_PAGE, {"q": "handle:" + h})["pages"]["nodes"]
        if not pid:
            print("  %-42s Admin 里找不到页面，跳过" % h)
            continue
        page_id = pid[0]["id"]
        mfs.append({"ownerId": page_id, "namespace": "custom", "key": "faq_json",
                    "type": "json", "value": json.dumps(item["faq"], ensure_ascii=False)})
        if item.get("heading"):
            mfs.append({"ownerId": page_id, "namespace": "custom", "key": "faq_heading",
                        "type": "single_line_text_field", "value": item["heading"]})
        if item.get("schema_only"):
            mfs.append({"ownerId": page_id, "namespace": "custom", "key": "faq_schema_only",
                        "type": "boolean", "value": "true"})
        print("  %-42s %d 问%s" % (h, len(item["faq"]), " (schema-only)" if item.get("schema_only") else ""))
    if not apply_:
        print("\n[dry-run] 将写 %d 条元字段" % len(mfs))
        return
    for i in range(0, len(mfs), 20):
        r = gql(M_META, {"metafields": mfs[i:i + 20]})
        print("  batch %d: %s" % (i // 20 + 1, r["metafieldsSet"]["userErrors"]))


def verify():
    data = json.load(io.open(os.path.join(ROOT, "data", DATA), encoding="utf-8"))
    ok, bad = 0, []
    for h, item in data.items():
        url = "https://reewii.com/pages/%s?cb=t1" % h
        try:
            html = OP.open(urllib.request.Request(url, headers=UA), timeout=120).read().decode("utf-8", "ignore")
        except Exception as e:
            bad.append((h, "ERR " + str(e)[:40]))
            print("%-42s FAIL ERR" % h)
            continue
        vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
        sch = None
        for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
            if '"FAQPage"' in m.group(1):
                try:
                    sch = json.loads(m.group(1).strip())
                except Exception:
                    sch = None
        names = [q["name"] for q in (sch or {}).get("mainEntity", [])]
        want = [x["q"] for x in item["faq"]]
        if item.get("schema_only"):
            good = names == want and len(vis) == 0 and html.count('"FAQPage"') == 1
        else:
            good = names == want and vis == want
        ok += 1 if good else 0
        print("%-42s %s  vis=%d schema=%d want=%d" % (h, "PASS" if good else "FAIL", len(vis), len(names), len(want)))
        if not good:
            bad.append((h, "vis %d / schema %d / want %d" % (len(vis), len(names), len(want))))
    print("\n%d/%d PASS" % (ok, len(data)))
    for b in bad:
        print("  FAIL", b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--metafields", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if a.setup:
        setup(a.apply)
    if a.metafields:
        metafields(a.apply)
    if a.verify:
        verify()


if __name__ == "__main__":
    main()
