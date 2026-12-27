# -*- coding: utf-8 -*-
"""Fix leading quote residue + differentiate duplicate titles by real Color option.

  python fix_titles.py --plan     # build plan -> dist/title-plan.json (no writes)
  python fix_titles.py --apply    # apply plan, resumable via dist/title-done.json
"""
import http.client, io, json, os, re, ssl, sys, time, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
PROD = os.path.join(ROOT, "reewii-open-data", "dist", "products-titles.json")
PLAN = os.path.join(ROOT, "reewii-open-data", "dist", "title-plan.json")
DONE = os.path.join(ROOT, "reewii-open-data", "dist", "title-done.json")
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "title-fix.log")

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

LEADQ = re.compile(u'^[\\s"\'\\u201c\\u201d\\u2018\\u2019\\u300c\\u300d]+')
BAD_COLOR = {"default", "default title", "", "no color"}

# 两条需要人工判定，不能只做"去掉开头引号"（去完仍是残句/引号不配平）
OVERRIDE_OLD = {
    u"'s Kitchen Bamboo Food Steamer with Lid - 100% Natural Bamboo - Basket, Dim Sum":
        u"Bamboo Food Steamer with Lid - 100% Natural Bamboo - Basket, Dim Sum",
    u'"B" Flat Beater 30 Quart for Commercial Stand Mixers':
        u"B Flat Beater 30 Quart for Commercial Stand Mixers",
}


def build_plan(rows):
    plan = []
    # 1) leading quote residue (status ACTIVE only)
    for r in rows:
        t = r["title"]
        if LEADQ.search(t):
            new = OVERRIDE_OLD.get(t) or LEADQ.sub("", t).strip()
            if new and new != t:
                plan.append({"id": r["id"], "handle": r["handle"], "kind": "quote",
                             "old": t, "new": new})
    quoted_ids = {p["id"] for p in plan}

    # 2) duplicate title groups differentiated by a single-valued Color option
    norm = lambda s: re.sub(r"\\s+", " ", s.strip().lower())
    groups = collections.defaultdict(list)
    for r in rows:
        groups[norm(r["title"])].append(r)

    def color_of(r):
        for nm, vs in r["opts"]:
            if nm == "Color" and len(vs) == 1:
                return vs[0].strip()
        return None

    skipped = collections.Counter()
    for k, members in groups.items():
        if len(members) < 2:
            continue
        cols = [color_of(m) for m in members]
        if any(c is None or c.lower() in BAD_COLOR for c in cols):
            skipped["no_clean_color"] += 1
            continue
        if len({c.lower() for c in cols}) != len(members):
            skipped["color_not_unique"] += 1
            continue
        seen_title = set()
        for m, col in zip(members, cols):
            base = m["title"].strip()
            if col.lower() in base.lower():
                skipped["color_already_in_title"] += 1
                continue
            new = "%s - %s" % (base, col)
            if len(new) > 110:
                skipped["too_long"] += 1
                continue
            key = norm(new)
            if key in seen_title:
                skipped["collision_new"] += 1
                continue
            seen_title.add(key)
            if m["id"] in quoted_ids:
                skipped["has_quote_fix"] += 1
                continue
            plan.append({"id": m["id"], "handle": m["handle"], "kind": "color",
                         "old": base, "new": new, "color": col})
    log("plan: %d items (%d quote, %d color); skipped %s"
        % (len(plan), sum(1 for p in plan if p["kind"] == "quote"),
           sum(1 for p in plan if p["kind"] == "color"), dict(skipped)))
    return plan


def main():
    rows = json.load(io.open(PROD, encoding="utf-8"))
    log("loaded %d products" % len(rows))
    if "--plan" in sys.argv:
        plan = build_plan(rows)
        json.dump(plan, io.open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for p in plan[:8]:
            log("  [%s] %s -> %s" % (p["kind"], p["old"][:52], p["new"][-46:]))
        log("plan written: %s" % PLAN)
        return
    if "--apply" in sys.argv:
        plan = json.load(io.open(PLAN, encoding="utf-8"))
        done = set(json.load(io.open(DONE, encoding="utf-8"))) if os.path.exists(DONE) else set()
        pend = [p for p in plan if p["id"] not in done]
        log("APPLY start pending=%d skip=%d" % (len(pend), len(plan) - len(pend)))
        ok = fail = 0
        t0 = time.time()
        for p in pend:
            try:
                d = gql(MUT, {"input": {"id": p["id"], "title": p["new"]}})
                errs = d["data"]["productUpdate"]["userErrors"]
            except Exception as e:
                errs = [{"message": str(e)[:120]}]
            if errs:
                fail += 1
                log("FAIL %s %s : %s" % (p["handle"][:40], p["kind"], errs))
                if fail >= 15:
                    log("too many failures, stop")
                    break
            else:
                ok += 1
                done.add(p["id"])
                if ok % 50 == 0:
                    json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
                    log("progress ok=%d fail=%d / %d" % (ok, fail, len(pend)))
            time.sleep(0.1)
        json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
        log("RUN END ok=%d fail=%d time=%.0fs total_done=%d" % (ok, fail, time.time() - t0, len(done)))
        return
    log("use --plan or --apply")


if __name__ == "__main__":
    main()
