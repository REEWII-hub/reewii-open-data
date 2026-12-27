# -*- coding: utf-8 -*-
"""按 GA4 AI 落地页权重给集合打分：某个集合的分数 = 落在该集合内商品页上的 AI 会话数之和。
用于答案块第六批选点（不再按库存排，按真实 AI 流量排）。"""
import csv, io, json, re, sys, urllib.parse, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
# 1) GA4 落地页 → 商品 handle 及会话数
sess = {}
for r in csv.DictReader(io.open(BASE + r"\reewii-ga4-ai-landing-pages-2026-12-20.csv", encoding="utf-8-sig")):
    if r["type"] not in ("product", "pdp_in_collection"):
        continue
    m = re.search(r"/products/([^/?#]+)", r["landing_page"])
    if m:
        sess[m.group(1)] = sess.get(m.group(1), 0) + int(r["sessions"])
top = sorted(sess.items(), key=lambda x: -x[1])[:400]
print("商品落地页 %d 个，取前 %d 个，会话合计 %d" % (len(sess), len(top), sum(v for _, v in top)))

# 2) 已有答案块的集合（排除）
have = set()
for r in csv.DictReader(io.open(BASE + r"\reewii-collection-answerblock-inventory.csv", encoding="utf-8-sig")):
    if r["has_answer_block"].strip().lower() in ("yes", "true", "1"):
        have.add(r["handle"])
print("已有答案块集合:", len(have))

# 3) 逐个查商品所属集合
score, cnt = {}, {}
handles = [h for h, _ in top]
Q = """query($q: String!) { products(first: 20, query: $q) { nodes { handle
      collections(first: 15) { nodes { handle title } } } } }"""
for i in range(0, len(handles), 20):
    chunk = handles[i:i + 20]
    q = " OR ".join("handle:%s" % h for h in chunk)
    nodes = gql(Q, {"q": q})["products"]["nodes"]
    for n in nodes:
        s = sess.get(n["handle"], 0)
        for c in n["collections"]["nodes"]:
            score[c["handle"]] = score.get(c["handle"], 0) + s
            cnt.setdefault(c["handle"], set()).add(n["handle"])
    print("  batch %d/%d -> 商品命中 %d" % (i // 20 + 1, (len(handles) + 19) // 20, len(nodes)))

# 4) 排序输出（只列还没有答案块的）
rows = sorted(((h, s, len(cnt[h])) for h, s in score.items() if h not in have), key=lambda x: -x[1])[:30]
titles = {}
qa = " OR ".join("handle:%s" % h for h, _, _ in rows)
for n in gql('{ collections(first: 30, query: %s) { nodes { handle title productsCount { count } } } }' % json.dumps(qa))["collections"]["nodes"]:
    titles[n["handle"]] = (n["title"], n["productsCount"]["count"])
print("\n%-4s %-42s %-8s %-7s %-6s %s" % ("#", "handle", "AI会话", "命中商品", "库存", "title"))
for i, (h, s, c) in enumerate(rows, 1):
    t, pc = titles.get(h, ("?", "?"))
    print("%-4d %-42s %-8d %-7d %-6s %s" % (i, h[:42], s, c, pc, t[:40]))
json.dump({"score": score, "hits": {h: len(v) for h, v in cnt.items()}, "have": sorted(have)},
          io.open(BASE + r"\dist\collection_ai_score.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 5) 还挂着「未被引用数据表」的主题：dresser / crib / laundry / doorway-stair / 凳子 / 椅 / 帘 / 毯 / 挂画 / 电视
KEY = ("stool", "chair", "curtain", "rug", "wall-art", "wall-decor", "tv", "crib", "nursery", "dresser",
       "laundry", "shoe", "bench", "vanity", "sideboard", "buffet", "console", "sofa-table", "entryway")
print("\n== 主题相关（≥2 会话，只看没有答案块的）==")
allrows = sorted(((h, s, len(cnt.get(h, set()))) for h, s in score.items() if h not in have), key=lambda x: -x[1])
hits = [(h, s, c) for h, s, c in allrows if any(k in h for k in KEY) and s >= 2][:50]
qh = " OR ".join("handle:%s" % h for h, _, _ in hits)
t2 = {}
for n in gql('{ collections(first: 50, query: %s) { nodes { handle title productsCount { count } } } }' % json.dumps(qh))["collections"]["nodes"]:
    t2[n["handle"]] = (n["title"], n["productsCount"]["count"])
for h, s, c in hits:
    t, pc = t2.get(h, ("?", "?"))
    print("%-40s AI=%-5d 命中=%-3d 库存=%-6s %s" % (h[:40], s, c, pc, t[:32]))


