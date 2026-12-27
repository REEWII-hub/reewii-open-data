# -*- coding: utf-8 -*-
"""
全量统计商品目录的文本信号（只读，不写任何商品）：
 - 标题开头带引号 / 方括号残留的条数
 - 标题重复（同名组）与组内条数
 - productType 为空 / 含中文 / 中英混杂 占比
 - 标题长度分布、是否含中文
输出：dist/catalog-signals.json
用法：python catalog_signal_stats.py [--limit-pages N]
"""
import json, os, re, ssl, sys, time, urllib.parse, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist", "catalog-signals.json")
PROXY = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}


def load_env(p):
    d = {}
    for line in open(p, encoding="utf-8-sig"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


e = load_env(ENV)
SHOP = e["SHOPIFY_SHOP"].replace(".myshopify.com", "")
VER = e["SHOPIFY_API_VERSION"]
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(
    urllib.request.ProxyHandler(PROXY), urllib.request.HTTPSHandler(context=ctx)
)

b = urllib.parse.urlencode(
    {
        "grant_type": "client_credentials",
        "client_id": e["SHOPIFY_CLIENT_ID"],
        "client_secret": e["SHOPIFY_CLIENT_SECRET"],
    }
).encode()
TOK = json.loads(
    OP.open(
        urllib.request.Request(
            "https://%s.myshopify.com/admin/oauth/access_token" % SHOP,
            data=b,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        ),
        timeout=60,
    ).read()
)["access_token"]

CJK = re.compile(r"[\u4e00-\u9fff]")
LEAD = ('"', "'", "\u201c", "\u201d", "\u300c", "\u300e", "[", "\uff02")


Q = """
query($cursor: String) {
  products(first: 250, after: $cursor, sortKey: ID) {
    pageInfo { hasNextPage endCursor }
    edges { node { id title productType status } }
  }
}
"""

limit_pages = 1000
if "--limit-pages" in sys.argv:
    limit_pages = int(sys.argv[sys.argv.index("--limit-pages") + 1])

rows = []
cursor = None
page = 0
t0 = time.time()
while page < limit_pages:
    payload = {"query": Q, "variables": {"cursor": cursor}}
    p = json.dumps(payload).encode()
    r = urllib.request.Request(
        "https://%s.myshopify.com/admin/api/%s/graphql.json" % (SHOP, VER),
        data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"},
    )
    resp = None
    for attempt in range(4):
        try:
            resp = json.loads(OP.open(r, timeout=120).read().decode())
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    if "errors" in resp:
        raise SystemExit("GraphQL error: %s" % json.dumps(resp["errors"])[:400])
    blk = resp["data"]["products"]
    for ed in blk["edges"]:
        n = ed["node"]
        rows.append((n["title"] or "", n["productType"] or "", n["status"] or "", n["id"]))
    page += 1
    if page % 20 == 0:
        print("  pages=%d rows=%d %.0fs" % (page, len(rows), time.time() - t0), flush=True)
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cursor = blk["pageInfo"]["endCursor"]
    time.sleep(0.25)

print("total rows:", len(rows), "pages:", page, "%.0fs" % (time.time() - t0))

lead_quote = [r for r in rows if r[0][:1] in LEAD]
lead_bracket = [r for r in rows if r[0].startswith("[")]
title_cn = [r for r in rows if CJK.search(r[0])]
type_empty = [r for r in rows if not r[1].strip()]
type_cn = [r for r in rows if CJK.search(r[1])]
type_mixed = [r for r in rows if CJK.search(r[1]) and re.search(r"[A-Za-z]", r[1])]

from collections import Counter

tc = Counter(r[0] for r in rows)
dup_groups = {k: v for k, v in tc.items() if v > 1}
dup_rows = sum(dup_groups.values())

types = Counter(r[1] for r in rows)
status = Counter(r[2] for r in rows)

lens = [len(r[0]) for r in rows]
lens.sort()


def pct(n):
    return round(100.0 * n / max(1, len(rows)), 2)


res = {
    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    "total": len(rows),
    "status": dict(status),
    "title": {
        "lead_quote": len(lead_quote),
        "lead_quote_pct": pct(len(lead_quote)),
        "lead_bracket": len(lead_bracket),
        "contains_cjk": len(title_cn),
        "len_min": lens[0] if lens else 0,
        "len_median": lens[len(lens) // 2] if lens else 0,
        "len_max": lens[-1] if lens else 0,
        "dup_groups": len(dup_groups),
        "dup_rows": dup_rows,
        "dup_rows_pct": pct(dup_rows),
        "top_dups": sorted(dup_groups.items(), key=lambda x: -x[1])[:20],
    },
    "product_type": {
        "distinct": len(types),
        "empty": len(type_empty),
        "empty_pct": pct(len(type_empty)),
        "cjk": len(type_cn),
        "cjk_pct": pct(len(type_cn)),
        "mixed_cjk_ascii": len(type_mixed),
        "top": types.most_common(30),
    },
    "samples": {
        "lead_quote": [r[0] for r in lead_quote[:10]],
        "title_cn": [r[0] for r in title_cn[:10]],
        "type_cn": [r[1] for r in type_cn[:10]],
    },
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2)[:4000])
print("saved ->", OUT)
