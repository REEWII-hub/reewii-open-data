# -*- coding: utf-8 -*-
"""Hash every product description (normalized plain text) to find exact duplicate
bodies across the catalog. Decides whether the 43k catalog is duplicate content.

  python desc_dup_hash.py
out: dist/desc-dup.json  (hashes + group sizes + member handles), dist/desc-dup.log
"""
import hashlib, http.client, io, json, os, re, ssl, time, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "desc-dup.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "desc-dup.log")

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
    for a in range(4):
        try:
            C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                raise RuntimeError(str(d["errors"])[:160])
            return d
        except Exception as e:
            if a == 3:
                raise
            time.sleep(3)


Q = """query($c:String){
  products(first:100, after:$c){
    pageInfo{ hasNextPage endCursor }
    nodes{ id handle title descriptionHtml }
  }
}"""
TAG = re.compile(r"<[^>]+>")


def norm(h):
    s = TAG.sub(" ", h or "")
    s = re.sub(r"&[a-z]+;", " ", s)
    return re.sub(r"[^0-9a-zA-Z]+", " ", s).strip().lower()


def main():
    groups = collections.defaultdict(list)
    cur, page, n = None, 0, 0
    t0 = time.time()
    while True:
        d = gql(Q, {"c": cur})
        conn = d["data"]["products"]
        for p in conn["nodes"]:
            t = norm(p["descriptionHtml"])
            h = hashlib.md5(t.encode()).hexdigest()[:12]
            groups[h].append({"id": p["id"].split("/")[-1], "handle": p["handle"],
                              "title": p["title"], "chars": len(t)})
            n += 1
        page += 1
        if page % 40 == 0:
            log("page %d rows %d unique %d %ds" % (page, n, len(groups), time.time() - t0))
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cur = conn["pageInfo"]["endCursor"]
        time.sleep(0.05)

    log("TOTAL rows %d unique_hashes %d in %.0fs" % (n, len(groups), time.time() - t0))
    sizes = collections.Counter(len(v) for v in groups.values())
    dup = sum(len(v) for v in groups.values() if len(v) > 1)
    log("exact-duplicate products: %d (%.1f%%)" % (dup, 100.0 * dup / n))
    log("singleton descriptions: %d" % sum(1 for v in groups.values() if len(v) == 1))
    log("size distribution (group size -> #groups): " + json.dumps(
        dict(sorted(sizes.items())[:12]), ensure_ascii=False))
    empties = sum(1 for v in groups.values() for m in v if m["chars"] < 50)
    log("near-empty descriptions (<50 chars): %d" % empties)
    big = sorted(groups.items(), key=lambda kv: -len(kv[1]))[:10]
    for h, v in big:
        log("  dup x%-4d e.g. %s | %s" % (len(v), v[0]["handle"][:46], v[0]["title"][:60]))
    json.dump({h: v for h, v in groups.items()}, io.open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False)


if __name__ == "__main__":
    main()
