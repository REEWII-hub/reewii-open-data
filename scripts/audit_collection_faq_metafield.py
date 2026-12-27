# -*- coding: utf-8 -*-
"""How many collections actually carry custom.faq_json, and what type is it?"""
import http.client, io, json, os, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90); C.set_tunnel(HOST, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
PATH = "/admin/api/%s/graphql.json" % API


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


d = gql("""{ metafieldDefinitions(first:50, ownerType:COLLECTION){
  nodes{ name namespace key type{ name } } } }""", {})
for n in d["data"]["metafieldDefinitions"]["nodes"]:
    print("def:", n["namespace"], n["key"], n["type"]["name"], "|", n["name"])

Q = """query($c:String){
  collections(first:100, after:$c, sortKey:ID){
    pageInfo{hasNextPage endCursor}
    nodes{ handle metafield(namespace:"custom", key:"faq_json"){ value type } }
  }
}"""
filled, total, cur = [], 0, None
while True:
    d = gql(Q, {"c": cur})
    conn = d["data"]["collections"]
    for n in conn["nodes"]:
        total += 1
        if n["metafield"]:
            filled.append((n["handle"], len(n["metafield"]["value"] or "")))
    if not conn["pageInfo"]["hasNextPage"]:
        break
    cur = conn["pageInfo"]["endCursor"]
    time.sleep(0.05)
print("\ncollections:", total, "with faq_json:", len(filled))
for h, ln in filled[:25]:
    print("  %-40s %d bytes" % (h, ln))
