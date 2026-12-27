# -*- utf-8 -*-
"""法律/服务/工具类页面补 FAQ：挂 FAQ section 到 8 个模板 + 写 page.custom.faq_json。

复用 add_style_faq.py 的 setup / write_metafields（同一个 snippet、同一套数据契约）。
用法：
  python scripts/add_pages_faq.py --setup            # dry-run 预览模板改动
  python scripts/add_pages_faq.py --setup --apply
  python scripts/add_pages_faq.py --metafields --all --apply
  python scripts/add_pages_faq.py --verify           # 线上复核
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
import add_style_faq as A  # noqa

TEMPLATES = ["templates/page.legal.json", "templates/page.contact.json", "templates/page.about-us.json",
             "templates/page.content.json", "templates/page.bulk-order.json", "templates/page.b2b-registration.json",
             "templates/page.interior-design-service.json", "templates/page.seasonal.json"]
DATA = "pages_faq.json"

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}


def verify():
    d = json.load(io.open(os.path.join(ROOT, "data", DATA), encoding="utf-8"))["pages"]
    ok, bad = 0, []
    for h, v in d.items():
        try:
            html = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=fq1" % h, headers=UA),
                           timeout=100).read().decode("utf-8", "ignore")
        except Exception as e:
            bad.append((h, "ERR " + str(e)[:40]))
            print("%-34s FAIL" % h)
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
        want = [x["q"] for x in v["faq"]]
        good = len(vis) == len(want) and names == vis
        ok += 1 if good else 0
        print("%-34s %s  vis=%d schema=%d want=%d" % (h, "PASS" if good else "FAIL", len(vis), len(names), len(want)))
        if not good:
            bad.append((h, "vis %d / schema %d / want %d" % (len(vis), len(names), len(want))))
    print("\n%d/%d PASS" % (ok, len(d)))
    for b in bad:
        print("  FAIL", b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--metafields", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    A.TEMPLATES = TEMPLATES
    if a.setup:
        A.setup(a.apply)
    if a.metafields and a.all:
        A.write_metafields(list(json.load(io.open(os.path.join(ROOT, "data", DATA), encoding="utf-8"))["pages"]),
                           a.apply, DATA)
    if a.verify:
        verify()


if __name__ == "__main__":
    main()
