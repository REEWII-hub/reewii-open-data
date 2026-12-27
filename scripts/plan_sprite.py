# -*- coding: utf-8 -*-
"""Plan the sprite: pick icon-all branches / icon-review stars that dominate the page,
report exact char savings. Writes dist\\sprite_plan.json (no upload)."""
import io, json, re, urllib.request

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=120))


F = ["snippets/icon-all.liquid", "snippets/icon-review.liquid"]
r = gql("""query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f){nodes{filename
 body{... on OnlineStoreThemeFileBodyText{content}}}}}}""", {"id": THEME, "f": F})
for n in r["data"]["theme"]["files"]["nodes"]:
    fn = n["filename"]
    c = n["body"]["content"]
    io.open(DIST + r"\live_" + fn.replace("/", "__"), "w", encoding="utf-8").write(c)
    print("%-38s %6d chars" % (fn, len(c)))

SIG = {
    "M0.75 1.625L4.5 5.375L8.25 1.625": "chevron",
    "M22 9.99072": "pin",
    "M5.25 3.5H3V5.75": "ruler",
    "M3.59998 10.7999L6.68569": "check",
    "M9.00007 11.1004": "eye",
}

ia = io.open(DIST + r"\live_snippets__icon-all.liquid", encoding="utf-8").read()
parts = re.split(r"(\{%-?\s*when\s+'[^']+'\s*-?%\})", ia)
# parts: [head, marker, body, marker, body, ...]
branches = []
for i in range(1, len(parts), 2):
    name = re.search(r"when\s+'([^']+)'", parts[i]).group(1)
    branches.append((name, parts[i], parts[i + 1]))
print("\nbranches:", len(branches))
hits = []
for name, marker, body in branches:
    for sig, label in SIG.items():
        if sig in body:
            svgs = re.findall(r"<svg.*?</svg>", body, re.S)
            print("  %-24s %-8s svgs=%d chars=%d" % (name, label, len(svgs), len(body)))
            hits.append({"branch": name, "label": label, "chars": len(body),
                         "n_svg": len(svgs), "sig": sig})
            break

# icon-review: how many star svgs per branch
ir = io.open(DIST + r"\live_snippets__icon-review.liquid", encoding="utf-8").read()
STAR = "M93.1162 45.5545"
star_svgs = re.findall(r"<svg[^>]*viewBox=\"0 0 100 100\"[^>]*>\s*<path d=\"M93\.1162.*?</svg>", ir, re.S)
print("\nicon-review star svgs (fill/empty):", len(star_svgs), "| total chars:", sum(len(s) for s in star_svgs))
print("icon-review file chars:", len(ir))

io.open(DIST + r"\sprite_plan.json", "w", encoding="utf-8").write(json.dumps(hits, ensure_ascii=False, indent=1))
print("\nplan ->", DIST + r"\sprite_plan.json")
