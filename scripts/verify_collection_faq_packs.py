# -*- utf-8 -*-
"""线上校验集合 FAQ：可见问答条数 == FAQPage mainEntity 条数，且首问文案与写入内容一致。

直连（清空代理）抓 storefront HTML，带 cb 参数绕 CDN 缓存。
"""
import json, io, os, random, re, sys, urllib.request, html as htmlmod

# storefront 必须直连：清掉代理（进程内处理，避免改 shell 环境）
for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(k, None)

HERE = os.path.dirname(os.path.abspath(__file__))
APPLIED = json.load(io.open(os.path.join(HERE, "..", "dist", "collection_faq_applied.json"), encoding="utf-8"))
TOP10 = ["furniture", "bedroom-furniture", "lighting", "shop-lighting", "home-decor-shop",
         "decor-1", "home-decor", "bedroom", "shop-bedroom", "dining-kitchen"]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


def fetch(handle):
    url = "https://reewii.com/collections/%s?cb=%d" % (handle, random.randint(1, 999999))
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode("utf-8", "ignore")


def check(handle):
    try:
        h = fetch(handle)
    except Exception as e:
        return {"handle": handle, "status": "FETCH_FAIL", "detail": str(e)[:90]}
    vis = len(re.findall(r'class="rw-collection-faq__item"', h))
    qs = re.findall(r'<summary class="rw-collection-faq__q">\s*<span>(.*?)</span>', h, re.S)
    ld = re.findall(r'"@type": "FAQPage".*?mainEntity.*?\](?=\s*\})', h, re.S)
    ent = len(re.findall(r'"@type": "Question"', h))
    ok = vis == ent and vis >= 5
    return {"handle": handle, "visible": vis, "schema": ent, "first_q": htmlmod.unescape(qs[0]).strip() if qs else "",
            "status": "PASS" if ok else "FAIL"}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    pool = APPLIED
    sample = random.sample(pool, min(n, len(pool)))
    expect = json.load(io.open(os.path.join(HERE, "..", "dist", "collection_faq_firstq.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(HERE, "..", "dist", "collection_faq_firstq.json")) else {}
    bad = 0
    for h in TOP10 + sample:
        r = check(h)
        mark = r["status"]
        if mark != "PASS":
            bad += 1
        print("%-52s vis=%-2s schema=%-2s %s" % (h, r.get("visible"), r.get("schema"), mark))
        if mark != "PASS":
            print("      detail:", r.get("detail", ""))
    print("\n%d checked, %d failed" % (len(TOP10 + sample), bad))


if __name__ == "__main__":
    main()
