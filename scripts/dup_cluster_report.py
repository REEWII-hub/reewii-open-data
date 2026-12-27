# -*- coding: utf-8 -*-
"""Collect full record for every product that shares a duplicate title,
so the cluster can be judged (keep vs drop) without touching the store.

  python dup_cluster_report.py
out: dist/dup-clusters.json, dist/dup-clusters.csv, dist/dup-cluster-summary.md
"""
import collections, csv, http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
PROD = os.path.join(DIST, "products-titles.json")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
C.set_tunnel(HOST, 443)
_b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
      % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=_b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


Q = """query($ids:[ID!]!){
  nodes(ids:$ids){
    ... on Product{
      id handle title status createdAt totalInventory
      descriptionHtml
      featuredImage{ url }
      mediaCount{ count }
      variants(first:1){ nodes{ price } }
      productType
      onlineStorePreviewUrl
    }
  }
}"""


def main():
    rows = json.load(io.open(PROD, encoding="utf-8"))
    norm = lambda s: re.sub(r"\s+", " ", s.strip().lower())
    groups = collections.defaultdict(list)
    for r in rows:
        groups[norm(r["title"])].append(r)
    dups = {k: v for k, v in groups.items() if len(v) > 1}
    ids = [r["id"] for v in dups.values() for r in v]
    print("dup groups", len(dups), "products", len(ids), flush=True)

    rec = {}
    t0 = time.time()
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        d = gql(Q, {"ids": chunk})
        for n in d["data"]["nodes"]:
            if not n:
                continue
            rec[n["id"]] = {
                "id": n["id"].split("/")[-1], "gid": n["id"], "handle": n["handle"],
                "title": n["title"], "status": n["status"], "type": n["productType"],
                "created": (n["createdAt"] or "")[:10],
                "inv": n["totalInventory"],
                "price": (n["variants"]["nodes"][0]["price"] if n["variants"]["nodes"] else ""),
                "media": n["mediaCount"]["count"],
                "desc_chars": len(re.sub(r"<[^>]+>", " ", n["descriptionHtml"] or "").strip()),
                "preview": n["onlineStorePreviewUrl"],
            }
        print("  fetched", len(rec), "/", len(ids), "%ds" % (time.time() - t0), flush=True)
        time.sleep(0.15)

    clusters = []
    for k, members in sorted(dups.items(), key=lambda kv: kv[1][0]["title"]):
        ms = [rec[m["id"]] for m in members if m["id"] in rec]
        if len(ms) < 2:
            continue
        ms.sort(key=lambda r: (0 if r["status"] == "ACTIVE" else 1, -r["desc_chars"], -r["media"], r["created"]))
        clusters.append({
            "cluster": len(clusters) + 1,
            "title": ms[0]["title"],
            "n": len(ms),
            "n_active": sum(1 for r in ms if r["status"] == "ACTIVE"),
            "n_draft": sum(1 for r in ms if r["status"] == "DRAFT"),
            "members": ms,
            "keep": ms[0]["handle"],
        })

    json.dump(clusters, io.open(os.path.join(DIST, "dup-clusters.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    with io.open(os.path.join(DIST, "dup-clusters.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cluster", "rank", "handle", "title", "status", "type", "created", "price",
                    "media", "desc_chars", "inventory", "keep_flag", "preview_url"])
        for c in clusters:
            for i, m in enumerate(c["members"], 1):
                w.writerow([c["cluster"], i, m["handle"], m["title"], m["status"], m["type"],
                            m["created"], m["price"], m["media"], m["desc_chars"], m["inv"],
                            "KEEP" if m["handle"] == c["keep"] else "DROP", m["preview"]])

    # summary
    tot = sum(c["n"] for c in clusters)
    all_active = sum(1 for c in clusters if c["n_draft"] == 0)
    zero_desc = sum(1 for c in clusters for m in c["members"] if m["desc_chars"] < 200)
    same_day = sum(1 for c in clusters if len({m["created"] for m in c["members"]}) == 1)
    lines = [
        u"# 重复标题簇：可决策清单（只读，未改动线上）", u"",
        u"- 重复簇 **%d** 个，涉及商品 **%d** 条（净重复 %d 条）" % (len(clusters), tot, tot - len(clusters)),
        u"- 整簇全为 ACTIVE（无草稿兜底）：**%d** 簇" % all_active,
        u"- 同一天创建（疑似批量铺货重复上架）：**%d** 簇" % same_day,
        u"- 描述 <200 字符的成员：**%d** 条" % zero_desc,
        u"",
        u"## 排序逻辑", u"",
        u"每个簇内按「ACTIVE 优先 → 描述更长 → 图片更多 → 创建更早」排序，第 1 名标 `KEEP`，其余标 `DROP`。",
        u"这只是建议，不是执行动作。", u"",
        u"## 前 20 簇", u"",
        u"| 簇 | 标题 | 条数 | ACTIVE | 保留 handle | 其余描述字符 |",
        u"|---|---|---|---|---|---|",
    ]
    for c in clusters[:20]:
        rest = "/".join("%d" % m["desc_chars"] for m in c["members"][1:])
        lines.append(u"| %d | %s | %d | %d | %s | %s |" % (
            c["cluster"], c["title"][:58].replace("|", "/"), c["n"], c["n_active"], c["keep"][:40], rest))
    io.open(os.path.join(DIST, "dup-cluster-summary.md"), "w", encoding="utf-8").write(u"\n".join(lines))
    print("clusters", len(clusters), "products", tot, "all_active", all_active,
          "same_day", same_day, "short_desc", zero_desc)


if __name__ == "__main__":
    main()
