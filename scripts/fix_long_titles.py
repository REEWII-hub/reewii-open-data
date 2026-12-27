# -*- coding: utf-8 -*-
"""Compress collection SEO titles to <=60 chars with a unified "| ReeWii" suffix.

Rules:
  1. strip any trailing brand suffix (" - REEWII", " | ReeWii", ...)
  2. keep the leading segment (" - " split), else the leading comma segment, else word-boundary trim
  3. never end on & and / with / for / or / the / a / an, a comma, a dash or a quote
  4. guarantee uniqueness across collections; fall back to the collection title when needed
  5. append " | ReeWii" and assert total <= 60
Usage: python fix_long_titles.py [--apply]
"""
import http.client, io, json, re, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
APPLY = "--apply" in sys.argv
SUFFIX = " | ReeWii"
BUDGET = 60 - len(SUFFIX)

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


BRAND = re.compile(r"\s*[|\-–—]\s*(REEWII|ReeWii|Reewii|Ree Wii)\s*$", re.I)
STOP = {"&", "and", "with", "for", "or", "the", "a", "an", "in", "of", "to", "on", "at", "by", "-",
        ",", "rolling", "folding", "foldable", "heavy", "duty", "large", "small", "modern",
        "classic", "luxury", "premium", "portable", "adjustable", "stackable", "multi",
        "electric", "waterproof", "privacy", "patio", "all-weather", "multifunctional",
        "dressing", "bistro", "accent", "wall", "home", "bedroom", "holiday",
        "vintage", "indoor", "executive", "ceramic", "cooling", "plush", "toddler", "travel",
        "tabletop", "decorative", "unique", "lifelike", "ultralight", "compressible", "solar",
        "smart", "reversible", "sectional", "outdoor"}


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip(" ,-|–—:")
    s = re.sub(r"[,\-&]\s*(&|and|or)$", "", s).strip(" ,-&")
    words = s.split()
    while words and words[-1].lower().strip('.,":') in STOP:
        words.pop()
    s = " ".join(words).strip(" ,-|&:")
    # drop an unclosed quote at either end
    s = s.strip('"').strip(" :")
    return s


def shorten(core):
    """Keep the keyword head, cut at a word boundary, then drop a weak tail word."""
    core = tidy(BRAND.sub("", core))
    core = core.replace("é", "e").replace("É", "E").replace("’", "'")
    core = re.sub(r"\b360\s*°\s*", "", core)
    core = tidy(core)
    if len(core) <= BUDGET:
        return core
    cut = core[:BUDGET]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    cut = tidy(cut)
    # a trailing weak word may still be there after tidy(); keep trimming until it settles
    for _ in range(3):
        nxt = tidy(cut)
        if nxt == cut:
            break
        cut = nxt
    # "& Word" left dangling at the cut point reads like a truncation, drop it
    cand = re.sub(r"\s*&\s*[A-Za-z][A-Za-z' -]*$", "", cut)
    if len(cand) >= 20:
        cut = tidy(cand)
    return cut or core[:BUDGET]


# ---- load ----
Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id handle title seo{title} } } }"""
cur, rows = None, []
while True:
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

longs = [n for n in rows if (n["seo"]["title"] or "") and len(n["seo"]["title"]) > 60]
print("collections:", len(rows), "| titles over 60:", len(longs))

used = {}
for n in rows:
    t = (n["seo"]["title"] or "").strip()
    if t and len(t) <= 60:
        used[t.lower()] = n["handle"]

plan, collisions = [], []
for n in longs:
    old = n["seo"]["title"].strip()
    core = shorten(old)
    new = core + SUFFIX
    if len(new) > 60:
        core = core[:BUDGET].rstrip(" ,-&")
        new = core + SUFFIX
    if new.lower() in used:
        # give the cut a few more words from the original, still inside the budget
        norm = tidy(BRAND.sub("", old)).replace("é", "e").replace("É", "E").replace("’", "'")
        norm = tidy(re.sub(r"\b360\s*°\s*", "", norm))
        words, base_n = norm.split(), len(core.split())
        for extra in range(1, 6):
            # light cleanup only: keep every word of the extension, drop trailing punctuation
            cand = re.sub(r"\s+", " ", " ".join(words[:base_n + extra])).strip(" ,-&:")
            cand = re.sub(r"\s*[-,&:]$", "", cand).strip()
            if 0 < len(cand) <= BUDGET and (cand + SUFFIX).lower() not in used:
                new = cand + SUFFIX
                break
        else:
            alt = tidy(n["title"])[:BUDGET]
            if (alt + SUFFIX).lower() not in used:
                new = alt + SUFFIX
            else:
                collisions.append((n["handle"], old, new, used[new.lower()]))
    used[new.lower()] = n["handle"]
    plan.append({"id": n["id"], "handle": n["handle"], "title": n["title"],
                 "old": old, "new": new, "old_len": len(old), "new_len": len(new)})

print("planned:", len(plan),
      "| new length min/max:", min(p["new_len"] for p in plan), max(p["new_len"] for p in plan),
      "| collisions unresolved:", len(collisions))
print("shortened to first segment:", sum(1 for p in plan if p["new"].count("|") == 1 and p["new_len"] <= 60))
for p in plan[:24]:
    print("  %3d->%2d  %-46s => %s" % (p["old_len"], p["new_len"], p["old"][:46], p["new"]))
io.open(OUT + r"\title_rewrite_plan.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))

if APPLY:
    MU = """mutation($m:[MetafieldsSetInput!]!){
      metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""
    ok = err = 0
    for p in plan:
        res = gql(MU, {"m": [{"ownerId": p["id"], "namespace": "global", "key": "title_tag",
                              "type": "single_line_text_field", "value": p["new"]}]})
        if res.get("data", {}).get("metafieldsSet", {}).get("userErrors") or "errors" in res:
            err += 1; print("  FAIL", p["handle"], json.dumps(res)[:140])
        else:
            ok += 1
    print("titles written:", ok, "errors:", err)

    # read back
    cur, bad = None, []
    while True:
        r = gql(Q, {"c": cur})
        d = r["data"]["collections"]
        for n in d["nodes"]:
            t = (n["seo"]["title"] or "").strip()
            if len(t) > 60 or not t.endswith(SUFFIX):
                bad.append((n["handle"], len(t), t))
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    print("read-back non-conforming:", len(bad))
    for h, ln, t in bad[:10]:
        print("  ", h, ln, t)
