# -*- coding: utf-8 -*-
"""
Apply productType normalization to reewii store.

Source of truth: reewii-open-data/dist/type-normalize.csv  (Handle,Type)

Usage:
  python apply_type_normalize.py --scan            # scan catalog, cache targets to dist/type-targets.json
  python apply_type_normalize.py --test            # write exactly 1 product, read back and verify
  python apply_type_normalize.py --apply           # write all cached targets (resumable)
"""
import csv, io, json, os, ssl, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
CSVP = os.path.join(ROOT, "reewii-open-data", "dist", "type-normalize.csv")
TARGETS = os.path.join(ROOT, "reewii-open-data", "dist", "type-targets.json")
DONE = os.path.join(ROOT, "reewii-open-data", "dist", "type-apply-done.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "type-apply.log")

PROXY = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler(PROXY),
                                     urllib.request.HTTPSHandler(context=CTX))

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
VER = env["SHOPIFY_API_VERSION"]
GQL = "https://%s.myshopify.com/admin/api/%s/graphql.json" % (SHOP, VER)


def get_token():
    body = urllib.parse.urlencode({"grant_type": "client_credentials",
                                   "client_id": env["SHOPIFY_CLIENT_ID"],
                                   "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
    req = urllib.request.Request("https://%s.myshopify.com/admin/oauth/access_token" % SHOP,
                                 data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
    d = json.loads(OPENER.open(req, timeout=60).read().decode())
    log("scope: %s" % d.get("scope"))
    return d["access_token"]


TOKEN = None


def gql(q, v=None, tries=4):
    global TOKEN
    if TOKEN is None:
        TOKEN = get_token()
    body = json.dumps({"query": q, "variables": v or {}}).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(GQL, data=body, headers={
                "X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"})
            raw = OPENER.open(req, timeout=90).read().decode()
            d = json.loads(raw)
            if "errors" in d and "data" not in d:
                msg = json.dumps(d)[:300]
                if "THROTTLED" in msg or "429" in msg:
                    time.sleep(2 + i * 2)
                    continue
                raise RuntimeError(msg)
            return d
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < tries - 1:
                time.sleep(2 + i * 2)
                continue
            raise
    raise RuntimeError("gql retries exhausted")


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


Q = """query($c:String){ products(first:100, after:$c, sortKey:ID){ pageInfo{hasNextPage endCursor}
 edges{ node{ id handle productType } } } }"""
MUT = """mutation($input: ProductInput!){ productUpdate(input:$input){ product{ id handle productType }
 userErrors{ field message } } }"""
Q_ONE = """query($id:ID!){ product(id:$id){ id handle productType } }"""


def load_map():
    m = {}
    with io.open(CSVP, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            m[row["Handle"].strip()] = row["Type"].strip()
    return m


def scan():
    m = load_map()
    log("csv map: %d handles" % len(m))
    todo, seen, cur = [], 0, None
    while True:
        d = gql(Q, {"c": cur})
        blk = d["data"]["products"]
        for ed in blk["edges"]:
            n = ed["node"]
            seen += 1
            h = n["handle"]
            if h in m and (n["productType"] or "") != m[h]:
                todo.append({"id": n["id"], "handle": h, "old": n["productType"] or "", "new": m[h]})
        if seen % 2000 < 100:
            log("scanned %d, targets %d" % (seen, len(todo)))
        if not blk["pageInfo"]["hasNextPage"]:
            break
        cur = blk["pageInfo"]["endCursor"]
        time.sleep(0.2)
    json.dump(todo, io.open(TARGETS, "w", encoding="utf-8"))
    log("scan done: %d products, %d targets -> %s" % (seen, len(todo), TARGETS))


def write_one(item):
    d = gql(MUT, {"input": {"id": item["id"], "productType": item["new"]}})
    try:
        errs = d["data"]["productUpdate"]["userErrors"]
    except Exception:
        errs = [{"message": json.dumps(d)[:200]}]
    return errs


def main():
    mode = [a for a in sys.argv[1:] if a.startswith("--")]
    if "--scan" in mode:
        scan()
        return
    todo = json.load(io.open(TARGETS, encoding="utf-8")) if os.path.exists(TARGETS) else []
    if not todo:
        log("no targets cached; run --scan first")
        return
    if "--test" in mode:
        it = todo[0]
        log("TEST write %s (%s -> %s)" % (it["handle"], it["old"], it["new"]))
        errs = write_one(it)
        if errs:
            log("TEST FAIL: %s" % errs)
            return
        time.sleep(1.5)
        d = gql(Q_ONE, {"id": it["id"]})
        got = d["data"]["product"]["productType"]
        log("TEST readback productType=%r expected=%r -> %s" % (got, it["new"], "OK" if got == it["new"] else "MISMATCH"))
        return
    if "--apply" in mode:
        workers = 1
        for a in sys.argv[1:]:
            if a.startswith("--workers="):
                workers = int(a.split("=", 1)[1])
        done = set(json.load(io.open(DONE, encoding="utf-8"))) if os.path.exists(DONE) else set()
        pend = [it for it in todo if it["id"] not in done]
        skip = len(todo) - len(pend)
        log("APPLY start workers=%d skip=%d pending=%d" % (workers, skip, len(pend)))
        import threading
        from concurrent.futures import ThreadPoolExecutor
        lock = threading.Lock()
        stat = {"ok": 0, "fail": 0}
        stop = {"now": False}

        def work(it):
            if stop["now"]:
                return
            errs = write_one(it)
            with lock:
                if errs:
                    stat["fail"] += 1
                    log("FAIL %s %s -> %s : %s" % (it["handle"], it["old"], it["new"], errs))
                    if stat["fail"] >= 20:
                        stop["now"] = True
                else:
                    stat["ok"] += 1
                    done.add(it["id"])
                    if stat["ok"] % 100 == 0:
                        json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
                        log("progress ok=%d fail=%d / %d" % (stat["ok"], stat["fail"], len(pend)))
            time.sleep(0.15)

        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(work, pend))
        json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
        log("APPLY DONE ok=%d fail=%d skip=%d total=%d" % (stat["ok"], stat["fail"], skip, len(todo)))
        return
    log("nothing to do; use --scan / --test / --apply")


if __name__ == "__main__":
    main()
