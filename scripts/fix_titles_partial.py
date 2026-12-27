# -*- coding: utf-8 -*-
"""Second pass: duplicate title groups where only SOME variants carry a real Color
(the rest are "Default" / blank). Append the real color to the clean ones only,
leave the Default product's title untouched.

  python fix_titles_partial.py --plan
  python fix_titles_partial.py --apply
"""
import http.client, io, json, os, re, ssl, sys, time, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
PROD = os.path.join(ROOT, "reewii-open-data", "dist", "products-titles.json")
PLAN = os.path.join(ROOT, "reewii-open-data", "dist", "title-plan2.json")
DONE = os.path.join(ROOT, "reewii-open-data", "dist", "title-done2.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "title-fix2.log")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=60)
C.set_tunnel(HOST, 443)
_b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
      % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=_b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


MUT = """mutation($input: ProductInput!){ productUpdate(input:$input){ product{ id title }
 userErrors{ field message } } }"""

BAD_COLOR = {"default", "default title", "", "no color"}
norm = lambda s: re.sub(r"\s+", " ", s.strip().lower())


def build_plan(rows):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[norm(r["title"])].append(r)

    def color_of(r):
        for nm, vs in r["opts"]:
            if nm == "Color" and len(vs) == 1:
                return vs[0].strip()
        return None

    plan, skipped = [], collections.Counter()
    for k, members in groups.items():
        if len(members) < 2:
            continue
        pairs = [(m, color_of(m)) for m in members]
        clean = [(m, c) for m, c in pairs if c and c.lower() not in BAD_COLOR]
        dirty = [m for m, c in pairs if not c or c.lower() in BAD_COLOR]
        if not clean or not dirty:
            continue                      # fully clean handled by pass 1; fully dirty = unfixable
        if len({c.lower() for _, c in clean}) != len(clean):
            skipped["color_not_unique"] += 1
            continue
        base = members[0]["title"].strip()
        for m, col in clean:
            if col.lower() in base.lower():
                skipped["color_already_in_title"] += 1
                continue
            new = "%s - %s" % (base, col)
            if len(new) > 110:
                skipped["too_long"] += 1
                continue
            plan.append({"id": m["id"], "handle": m["handle"], "kind": "color_partial",
                         "old": base, "new": new, "color": col})
    log("plan2: %d items; skipped %s" % (len(plan), dict(skipped)))
    return plan


def main():
    rows = json.load(io.open(PROD, encoding="utf-8"))
    if "--plan" in sys.argv:
        plan = build_plan(rows)
        json.dump(plan, io.open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for p in plan:
            log("  %s -> %s" % (p["old"][:50], p["new"][-40:]))
        log("plan2 written: %s" % PLAN)
        return
    if "--apply" in sys.argv:
        plan = json.load(io.open(PLAN, encoding="utf-8"))
        done = set(json.load(io.open(DONE, encoding="utf-8"))) if os.path.exists(DONE) else set()
        ok = fail = 0
        for p in [x for x in plan if x["id"] not in done]:
            try:
                d = gql(MUT, {"input": {"id": p["id"], "title": p["new"]}})
                errs = d["data"]["productUpdate"]["userErrors"]
            except Exception as e:
                errs = [{"message": str(e)[:120]}]
            if errs:
                fail += 1
                log("FAIL %s : %s" % (p["handle"][:40], errs))
            else:
                ok += 1
                done.add(p["id"])
                log("OK %s -> %s" % (p["handle"][:44], p["new"][-34:]))
            time.sleep(0.1)
        json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
        log("RUN2 END ok=%d fail=%d" % (ok, fail))
        return
    log("use --plan or --apply")


if __name__ == "__main__":
    main()
