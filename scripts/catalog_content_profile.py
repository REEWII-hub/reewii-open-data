# -*- coding: utf-8 -*-
"""Measure per-product content signals across the whole catalog:
description length (plain text), media count, price, inventory, created date.

Decides the "thin page / prune catalog?" question with data instead of assumption.

  python catalog_content_profile.py
out: dist/catalog-profile.json
"""
import collections, http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "catalog-profile.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "catalog-profile.log")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
C.set_tunnel(HOST, 443)
_b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
      % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=_b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def gql(q, v):
    for attempt in range(4):
        try:
            C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                raise RuntimeError(str(d["errors"])[:200])
            return d
        except Exception as e:
            if attempt == 3:
                raise
            log("retry %d: %s" % (attempt + 1, str(e)[:120]))
            time.sleep(3)


LIST = """query($c:String){
  products(first:100, after:$c){
    pageInfo{ hasNextPage endCursor }
    nodes{
      id handle title status productType createdAt totalInventory
      descriptionHtml
      mediaCount{ count }
      variants(first:1){ nodes{ price sku } }
    }
  }
}"""

TAG = re.compile(r"<[^>]+>")


def plain(h):
    s = TAG.sub(" ", h or "")
    s = re.sub(r"&[a-z]+;", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    rows, cur, page = [], None, 0
    t0 = time.time()
    while True:
        d = gql(LIST, {"c": cur})
        conn = d["data"]["products"]
        for n in conn["nodes"]:
            txt = plain(n["descriptionHtml"])
            v = n["variants"]["nodes"][0] if n["variants"]["nodes"] else {}
            rows.append({
                "id": n["id"].split("/")[-1], "handle": n["handle"], "title": n["title"],
                "status": n["status"], "type": n["productType"], "created": (n["createdAt"] or "")[:10],
                "inv": n["totalInventory"], "price": v.get("price", ""), "sku": v.get("sku", ""),
                "desc_chars": len(txt), "media": n["mediaCount"]["count"],
                "has_html_table": 1 if ("<table" in (n["descriptionHtml"] or "").lower()) else 0,
                "has_ul": 1 if ("<ul" in (n["descriptionHtml"] or "").lower()) else 0,
            })
        page += 1
        if page % 20 == 0:
            log("page %d rows %d %ds" % (page, len(rows), time.time() - t0))
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cur = conn["pageInfo"]["endCursor"]
        time.sleep(0.05)

    log("TOTAL rows %d in %.0fs" % (len(rows), time.time() - t0))
    json.dump(rows, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)

    buckets = collections.Counter()
    for r in rows:
        n = r["desc_chars"]
        if n < 100: buckets["<100"] += 1
        elif n < 300: buckets["100-299"] += 1
        elif n < 600: buckets["300-599"] += 1
        elif n < 1200: buckets["600-1199"] += 1
        elif n < 2500: buckets["1200-2499"] += 1
        else: buckets["2500+"] += 1
    log("desc buckets " + json.dumps(buckets, ensure_ascii=False))
    st = collections.Counter(r["status"] for r in rows)
    log("status " + json.dumps(st, ensure_ascii=False))
    log("median desc_chars %d" % sorted(r["desc_chars"] for r in rows)[len(rows) // 2])
    log("media==0 %d / %d" % (sum(1 for r in rows if r["media"] == 0), len(rows)))
    log("desc>=600 %d (%.1f%%)" % (sum(1 for r in rows if r["desc_chars"] >= 600),
                                   100.0 * sum(1 for r in rows if r["desc_chars"] >= 600) / len(rows)))


if __name__ == "__main__":
    main()
