# -*- coding: utf-8 -*-
"""Audit the auto-written collection meta descriptions for mangled product names."""
import http.client, io, json, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ id handle title seo{title description} } } }"""
cur, rows = None, []
while True:
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

BAD_TAIL = {"for", "with", "and", "in", "of", "to", "the", "a", "an", "set", "pcs", "inch", "in",
            "great", "or", "on", "at", "x"}
sus = []
for n in rows:
    desc = n["seo"]["description"] or ""
    if "including" not in desc:
        continue
    frag = desc.split("including", 1)[1].split(".", 1)[0].strip().rstrip(",")
    words = frag.split()
    flags = []
    if not words:
        flags.append("empty")
    else:
        last = words[-1].lower().strip('"')
        if last in BAD_TAIL:
            flags.append("tail:" + last)
        if re.search(r"\d$", frag):
            flags.append("ends-digit")
        if re.search(r"\d\s*(in|inch|\"|''|ft|oz|qt|w|l|h|d)$", frag, re.I):
            flags.append("ends-unit")
        if frag.endswith("-") or frag.endswith(","):
            flags.append("punct")
        if len(frag) < 12:
            flags.append("short")
    if flags:
        sus.append((n["handle"], n["title"], desc, frag, flags))

print("descriptions containing 'including':",
      sum(1 for n in rows if "including" in (n["seo"]["description"] or "")))
print("suspicious:", len(sus))
for h, t, desc, frag, fl in sus:
    print("  %-34s %-28s | %-50s | %s" % (h, t[:28], frag[:50], ",".join(fl)))
io.open(OUT + r"\seo_desc_suspect.json", "w", encoding="utf-8").write(
    json.dumps([{"handle": h, "title": t, "desc": desc, "frag": f} for h, t, d2, f, fl in sus],
               ensure_ascii=False, indent=1))
