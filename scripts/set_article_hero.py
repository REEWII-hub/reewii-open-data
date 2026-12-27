# -*- utf-8 -*-
"""Upload a local JPG to Shopify Files and set it as the article image."""
import io, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PROXY = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
ART = sys.argv[1] if len(sys.argv) > 1 else "gid://shopify/Article/616380104998"
IMG = sys.argv[2] if len(sys.argv) > 2 else "dist/fit_article_hero.jpg"
ALT = "Two movers tilting a three-seat sofa so a corner leads through a narrow doorway"

STAGE = """
mutation($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) { stagedTargets { url resourceUrl parameters { name value } } userErrors { field message } }
}"""
CREATE = """
mutation($files: [FileCreateInput!]!) {
  fileCreate(files: $files) { files { id ... on MediaImage { fileStatus image { url } } } userErrors { field message } }
}"""
UPART = """
mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id image { url altText } } userErrors { field message } }
}"""

size = str(os.path.getsize(IMG))
d = gql(STAGE, {"input": [{"resource": "IMAGE", "filename": "reewii-fit-check-hero.jpg",
                           "mimeType": "image/jpeg", "fileSize": size, "httpMethod": "POST"}]})
t = d["stagedUploadsCreate"]["stagedTargets"][0]
print("staged:", t["resourceUrl"])

b = "----reewiiHero"
buf = io.BytesIO()
for p in t["parameters"]:
    buf.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, p["name"], p["value"])).encode())
buf.write(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"reewii-fit-check-hero.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n" % b).encode())
buf.write(io.open(IMG, "rb").read())
buf.write(("\r\n--%s--\r\n" % b).encode())
req = urllib.request.Request(t["url"], data=buf.getvalue(), method="POST")
req.add_header("Content-Type", "multipart/form-data; boundary=%s" % b)
print("upload status:", op.open(req, timeout=300).status)

r = gql(CREATE, {"files": [{"originalSource": t["resourceUrl"], "contentType": "IMAGE"}]})["fileCreate"]
print("fileCreate userErrors:", r["userErrors"])
fid = r["files"][0]["id"] if r["files"] else None
print("file:", fid)

url = None
for _ in range(6):
    import time
    time.sleep(5)
    q = """query($id: ID!) { node(id: $id) { ... on MediaImage { fileStatus image { url } } } }"""
    n = gql(q, {"id": fid})["node"]
    print("  status:", n.get("fileStatus"), (n.get("image") or {}).get("url"))
    if n.get("image"):
        url = n["image"]["url"]; break
if not url:
    raise SystemExit("no image url yet")
u = gql(UPART, {"id": ART, "article": {"image": {"url": url, "altText": ALT}}})["articleUpdate"]
print("articleUpdate userErrors:", u["userErrors"], "| image:", u["article"].get("image"))
