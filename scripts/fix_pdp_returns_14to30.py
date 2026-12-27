# -*- coding: utf-8 -*-
"""Catalog-wide fix: product descriptions say "within 14 days of delivery" while the store policy is 30 days.

Strategy: page through products, build JSONL of {id, descriptionHtml} for affected items,
then run Shopify bulk operations (bulkOperationRunMutation) in chunks.

Usage:
  python scripts/fix_pdp_returns_14to30.py --dry-run --limit 200
  python scripts/fix_pdp_returns_14to30.py --apply --chunk 2000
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

PRODUCTS_Q = """
query($after: String) {
  products(first: 250, after: $after) {
    nodes { id handle descriptionHtml }
    pageInfo { hasNextPage endCursor }
  }
}"""


def gql(q, v=None, timeout=120):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request(URL, data=p, headers=HDR)
    op = urllib.request.urlopen
    r = json.loads(op(req, timeout=timeout).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:600])
    return r["data"]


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
query($id: ID!) { node(id: $id) { ... on BulkOperation { id status errorCode createdAt completedAt objectCount fileSize url } } }
"""

MUT = """
mutation UpdateDesc($id: ID!, $descriptionHtml: String!) {
  productUpdate(product: {id: $id, descriptionHtml: $descriptionHtml}) {
    product { id } userErrors { field message }
  }
}
"""


def stage_file(local_path, filename):
    size = str(os.path.getsize(local_path))
    d = gql(STAGE_Q, {"input": [{
        "resource": "BULK_MUTATION_VARIABLES",
        "filename": filename,
        "mimeType": "text/jsonl",
        "fileSize": size,
        "httpMethod": "POST",
    }]})
    t = d["stagedUploadsCreate"]["stagedTargets"][0]
    params = [(p["name"], p["value"]) for p in t["parameters"]]
    # multipart/form-data upload
    boundary = "----reewiiBoundary"
    body = io.BytesIO()
    for k, v in params:
        body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, k, v)).encode())
    body.write(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\nContent-Type: text/jsonl\r\n\r\n" % (boundary, filename)).encode())
    body.write(io.open(local_path, "rb").read())
    body.write(("\r\n--%s--\r\n" % boundary).encode())
    body.seek(0)
    req = urllib.request.Request(t["url"], data=body.read(), method="POST")
    req.add_header("Content-Type", "multipart/form-data; boundary=%s" % boundary)
    req.add_header("Content-Length", str(len(body.getvalue())))
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
    op.open(req, timeout=300).read()
    return t["resourceUrl"]


def collect(limit=None):
    rows, cur, seen = [], None, set()
    while True:
        d = gql(PRODUCTS_Q, {"after": cur})["products"]
        new_ids = 0
        for n in d["nodes"]:
            pid = n["id"]
            if pid in seen:
                continue
            seen.add(pid)
            new_ids += 1
            html = n["descriptionHtml"] or ""
            if OLD in html:
                rows.append({"id": pid, "handle": n["handle"],
                             "descriptionHtml": html.replace(OLD, NEW)})
                if limit and len(rows) >= limit:
                    return rows
        if not d["pageInfo"]["hasNextPage"] or new_ids == 0:
            break
        cur = d["pageInfo"]["endCursor"]
        print("  scanned...", len(seen), "hits", len(rows), flush=True)
    return rows


def run_bulk(rows, tag):
    path = os.path.join("dist", "bulk_desc_%s.jsonl" % tag)
    os.makedirs("dist", exist_ok=True)
    with io.open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"id": r["id"], "descriptionHtml": r["descriptionHtml"]}, ensure_ascii=False) + "\n")
    resource_url = stage_file(path, "desc_%s.jsonl" % tag)
    d = gql(BULK_Q, {"mutation": MUT, "path": resource_url})
    op = d["bulkOperationRunMutation"]["bulkOperation"]
    print("  bulk op:", op["id"], op["status"], "rows", len(rows))
    while True:
        time.sleep(20)
        d = gql(POLL_Q, {"id": op["id"]})
        n = d["node"]
        print("   status=%s objectCount=%s error=%s" % (n.get("status"), n.get("objectCount"), n.get("errorCode")), flush=True)
        if n.get("status") in ("COMPLETED", "FAILED", "CANCELED", "EXPIRED"):
            return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=2000)
    a = ap.parse_args()

    print("collecting affected products (first full scan)...", flush=True)
    rows = collect(a.limit or None)
    print("affected:", len(rows))
    if a.dry_run or not a.apply:
        for r in rows[:5]:
            print("  ", r["handle"])
        print("dry run only")
        return 0

    total_done = 0
    for i in range(0, len(rows), a.chunk):
        batch = rows[i:i + a.chunk]
        print("chunk %d-%d" % (i, i + len(batch)), flush=True)
        res = run_bulk(batch, "b%03d" % (i // a.chunk))
        total_done += len(batch)
        print("done so far:", total_done, "final:", res.get("status"))
    print("ALL DONE", total_done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
