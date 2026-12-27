# -*- coding: utf-8 -*-
"""14 days -> 30 days across all product descriptions.

Phase 1 (--scan): page through products, dump targets to dist/pdp_14to30_targets.jsonl
Phase 2 (--apply): threaded productUpdate mutations, append successes to dist/pdp_14to30_done.txt
                    (re-running skips ids already in the done file, retries the rest)

  python scripts\fix_pdp_v3.py --scan
  python scripts\fix_pdp_v3.py --apply --workers 6
"""
import argparse, io, json, os, sys, threading, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, token

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TOKS = [token(ENV["SHOPIFY_CLIENT_ID"], ENV["SHOPIFY_CLIENT_SECRET"])]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)
PROXY = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))

OLD = "within 14 days of delivery"
NEW = "within 30 days of delivery"
TARGETS = os.path.join("dist", "pdp_14to30_targets.jsonl")
DONE = os.path.join("dist", "pdp_14to30_done.txt")

PRODUCTS_Q = """
query($after: String) {
  products(first: 250, after: $after) {
    nodes { id descriptionHtml }
    pageInfo { hasNextPage endCursor }
  }
}"""

MUT = """
mutation($id: ID!, $d: String!) {
  productUpdate(product: {id: $id, descriptionHtml: $d}) {
    product { id } userErrors { field message }
  }
}"""


def gql(q, v, tok, timeout=120):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request(URL, data=p, headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    for attempt in range(6):
        try:
            r = json.loads(OP.open(req, timeout=timeout).read())
        except Exception as e:
            time.sleep(4 * (attempt + 1)); continue
        errs = r.get("errors")
        if errs:
            code = errs[0].get("extensions", {}).get("code")
            if code == "THROTTLED":
                time.sleep(8); continue
            raise RuntimeError(json.dumps(errs)[:300])
        return r["data"]
    raise RuntimeError("retries exhausted")


def scan():
    cur, n, out = None, 0, io.open(TARGETS, "w", encoding="utf-8")
    while True:
        d = gql(PRODUCTS_Q, {"after": cur}, TOKS[0])["products"]
        for p in d["nodes"]:
            h = p["descriptionHtml"] or ""
            n += 1
            if OLD in h:
                out.write(json.dumps({"id": p["id"], "d": h.replace(OLD, NEW)}, ensure_ascii=False) + "\n")
        print("scanned", n, flush=True)
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    out.close()
    print("targets:", sum(1 for _ in io.open(TARGETS, encoding="utf-8")))


def apply(workers):
    done = set()
    if os.path.exists(DONE):
        done = set(l.strip() for l in io.open(DONE, encoding="utf-8") if l.strip())
    rows = [json.loads(l) for l in io.open(TARGETS, encoding="utf-8")]
    todo = [r for r in rows if r["id"] not in done]
    print("total %d done %d todo %d" % (len(rows), len(done), len(todo)), flush=True)
    lock = threading.Lock()
    fout = io.open(DONE, "a", encoding="utf-8")
    ok = [0]; bad = []

    def work(row):
        try:
            d = gql(MUT, {"id": row["id"], "d": row["d"]}, TOKS[0])
            ue = d["productUpdate"]["userErrors"]
            if ue:
                with lock: bad.append((row["id"], ue))
                return
            with lock:
                fout.write(row["id"] + "\n"); fout.flush()
                ok[0] += 1
                if ok[0] % 200 == 0:
                    print("updated", ok[0], "/", len(todo), flush=True)
        except Exception as e:
            with lock: bad.append((row["id"], str(e)[:120]))

    idx = [0]
    def runner():
        while True:
            with lock:
                if idx[0] >= len(todo): return
                row = todo[idx[0]]; idx[0] += 1
            work(row)

    ths = [threading.Thread(target=runner) for _ in range(workers)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    fout.close()
    print("APPLIED", ok[0], "FAILED", len(bad), flush=True)
    for b in bad[:15]:
        print(" fail:", b)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.scan: scan()
    if a.apply: apply(a.workers)
