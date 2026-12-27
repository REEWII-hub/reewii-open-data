# -*- coding: utf-8 -*-
"""
Fast resumable productType writer using a persistent keep-alive connection
through the local HTTP proxy (CONNECT tunnel).

  python fast_apply_types.py [--tests 20] [--limit N]

Reads targets from dist/type-targets.json, done-set from dist/type-apply-done.json.
"""
import http.client, io, json, os, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
TARGETS = os.path.join(ROOT, "reewii-open-data", "dist", "type-targets.json")
DONE = os.path.join(ROOT, "reewii-open-data", "dist", "type-apply-done.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "type-apply.log")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
PROXY = ("127.0.0.1", 7890)
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def new_conn():
    c = http.client.HTTPSConnection(PROXY[0], PROXY[1], context=CTX, timeout=60)
    c.set_tunnel(HOST, 443)
    return c


CONN = None
TOKEN = None


def post(body, headers):
    global CONN
    for attempt in range(3):
        try:
            if CONN is None:
                CONN = new_conn()
            CONN.request("POST", PATH, body=body, headers=headers)
            resp = CONN.getresponse()
            raw = resp.read()
            if resp.status in (429, 503):
                raise RuntimeError("HTTP %d" % resp.status)
            return raw
        except Exception:
            try:
                CONN.close()
            except Exception:
                pass
            CONN = None
            time.sleep(1 + attempt * 2)
    raise RuntimeError("post failed")


def token():
    global TOKEN
    if TOKEN:
        return TOKEN
    body = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
            % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    c = new_conn()
    c.request("POST", "/admin/oauth/access_token", body=body,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    d = json.loads(c.getresponse().read().decode())
    c.close()
    TOKEN = d["access_token"]
    log("scope: %s" % d.get("scope"))
    return TOKEN


def gql(q, v):
    body = json.dumps({"query": q, "variables": v}).encode()
    raw = post(body, {"X-Shopify-Access-Token": token(), "Content-Type": "application/json"})
    return json.loads(raw.decode())


MUT = """mutation($input: ProductInput!){ productUpdate(input:$input){ product{ id productType }
 userErrors{ field message } } }"""


def main():
    ntest = 0
    limit = 0
    for a in sys.argv[1:]:
        if a.startswith("--tests="):
            ntest = int(a.split("=")[1])
        if a.startswith("--limit="):
            limit = int(a.split("=")[1])
    todo = json.load(io.open(TARGETS, encoding="utf-8"))
    done = set(json.load(io.open(DONE, encoding="utf-8"))) if os.path.exists(DONE) else set()
    pend = [it for it in todo if it["id"] not in done]
    if limit:
        pend = pend[:limit]
    log("START pending=%d (done %d / targets %d)" % (len(pend), len(done), len(todo)))
    ok = fail = 0
    t0 = time.time()
    for it in pend:
        errs = None
        try:
            d = gql(MUT, {"input": {"id": it["id"], "productType": it["new"]}})
            errs = d["data"]["productUpdate"]["userErrors"]
        except Exception as e:
            errs = [{"message": str(e)[:120]}]
        if errs:
            fail += 1
            log("FAIL %s %s -> %s : %s" % (it["handle"][:40], it["old"][:12], it["new"][:28], errs))
            if fail >= 20:
                log("too many failures, stop")
                break
        else:
            ok += 1
            done.add(it["id"])
            if ok % 100 == 0:
                json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
                rate = ok / max(1e-6, time.time() - t0)
                log("progress ok=%d fail=%d / %d  (%.1f/s, eta %.0f min)"
                    % (ok, fail, len(pend), rate, (len(pend) - ok) / max(rate, 1e-6) / 60))
        if ntest and ok + fail >= ntest:
            break
    json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
    dt = time.time() - t0
    log("RUN END ok=%d fail=%d time=%.0fs rate=%.2f/s done_total=%d" % (ok, fail, dt, (ok + fail) / max(dt, 1e-6), len(done)))


if __name__ == "__main__":
    main()
