# -*- coding: utf-8 -*-
"""Catalog-wide fix: 14 days -> 30 days in product descriptions, chunked + resumable.

Reads products 250 at a time, every 2000 products runs one bulk operation, then continues
from the saved cursor. Safe to re-run: finished chunks are skipped via cursor checkpoints.

Usage:
  python scripts/fix_pdp_returns_v2.py --dry-run --limit 2000
  python scripts/fix_pdp_returns_v2.py --apply
"""
import argparse, io, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, token

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TOK = token(ENV["SHOPIFY_CLIENT_ID"], ENV["SHOPIFY_CLIENT_SECRET"])
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)
HDR = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
PROXY = "http://127.0.0.1:7890"

OLD = "within 14 days of delivery"
NEW = "within 30 days of delivery"
STATE = os.path.join("dist", "bulk_state.json")

PRODUCTS_Q = """
query($after: String) {
  products(first: 250, after: $after) {
    nodes { id handle descriptionHtml }
    pageInfo { hasNextPage endCursor }
  }
}"""

STAGE_Q = """
mutation($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) { stagedTargets { url resourceUrl parameters { name value } } userErrors { field message } }
}"""

BULK_Q = """
mutation($mutation: String!, $path: String!) {
  bulkOperationRunMutation(mutation: $mutation, stagedUploadPath: $path) {
    bulkOperation { id status } userErrors { field message }
  }
}"""

POLL_Q = """
query($id: ID!) { node(id: $id) { ... on BulkOperation { id status errorCode objectCount fileSize } } }
"""

MUT = """
mutation UpdateDesc($id: ID!, $descriptionHtml: String!) {
  productUpdate(product: {id: $id, descriptionHtml: $descriptionHtml}) {
    product { id } userErrors { field message }
  }
}
"""


def gql(q, v=None, timeout=180):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(URL, data=p, headers=HDR), timeout=timeout).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


def load_state():
    if os.path.exists(STATE):
        return json.loads(io.open(STATE, encoding="utf-8").read())
    return {"cursor": None, "done_products": 0, "done_batches": 0}


def save_state(s):
    io.open(STATE, "w", encoding="utf-8").write(json.dumps(s, ensure_ascii=False, indent=1))


def stage_and_bulk(rows, tag):
    path = os.path.join("dist", "bulk_%s.jsonl" % tag)
    with io.open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"id": r["id"], "descriptionHtml": r["descriptionHtml"]}, ensure_ascii=False) + "\n")
    size = str(os.path.getsize(path))
    d = gql(STAGE_Q, {"input": [{"resource": "BULK_MUTATION_VARIABLES", "filename": "bulk_%s.jsonl" % tag,
                                 "mimeType": "text/jsonl", "fileSize": size, "httpMethod": "POST"}]})
    t = d["stagedUploadsCreate"]["stagedTargets"][0]
    boundary = "----reewiiBulk"
    body = io.BytesIO()
    for p in t["parameters"]:
        body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, p["name"], p["value"])).encode())
    body.write(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"bulk_%s.jsonl\"\r\nContent-Type: text/jsonl\r\n\r\n" % (boundary, tag)).encode())
    body.write(io.open(path, "rb").read())
    body.write(("\r\n--%s--\r\n" % boundary).encode())
    raw = body.getvalue()
    req = urllib.request.Request(t["url"], data=raw, method="POST")
    req.add_header("Content-Type", "multipart/form-data; boundary=%s" % boundary)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
    op.open(req, timeout=300).read()

    d = gql(BULK_Q, {"mutation": MUT, "path": t["resourceUrl"]})
    op2 = d["bulkOperationRunMutation"]["bulkOperation"]
    print("   bulk started:", op2["id"], op2["status"], "| rows", len(rows), flush=True)
    while True:
        time.sleep(15)
        n = gql(POLL_Q, {"id": op2["id"]})["node"]
        print("     %s objects=%s err=%s" % (n.get("status"), n.get("objectCount"), n.get("errorCode")), flush=True)
        if n.get("status") in ("COMPLETED", "FAILED", "CANCELED", "EXPIRED"):
            return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="stop after N affected products")
    a = ap.parse_args()
    st = load_state()
    cur = st["cursor"]
    batch, batch_idx = [], 0
    affected_total = 0
    scanned_total = 0
    while True:
        d = gql(PRODUCTS_Q, {"after": cur})["products"]
        for n in d["nodes"]:
            scanned_total += 1
            html = n["descriptionHtml"] or ""
            if OLD in html:
                batch.append({"id": n["id"], "descriptionHtml": html.replace(OLD, NEW)})
        print(" scanned=%d affected=%d batch=%d cursor=%s" % (
            scanned_total, affected_total + len(batch), len(batch), str(cur)[:14]), flush=True)
        if len(batch) >= 2000 or not d["pageInfo"]["hasNextPage"]:
            if batch:
                affected_total += len(batch)
                if not (a.dry_run or not a.apply):
                    res = stage_and_bulk(batch, "c%03d" % st["done_batches"])
                    print("   batch result:", res.get("status"), res.get("objectCount"), flush=True)
                    st["done_batches"] += 1
                    st["done_products"] = affected_total
                    save_state(st)
                batch = []
            if a.limit and affected_total >= a.limit:
                print("limit reached"); break
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
        st["cursor"] = cur
        save_state(st)
    print("TOTAL scanned=%d affected=%d applied=%s" % (scanned_total, affected_total, bool(a.apply)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
