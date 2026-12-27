# -*- coding: utf-8 -*-
"""把 llms.txt 品类索引里的 Liquid 计数换成静态数字（该模板不渲染 collections 对象）。"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, THEME = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], "192958988582"
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_THEME_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_THEME_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
BASE = "https://%s/admin/api/%s/themes/%s/assets" % (SHOP, VER, THEME)
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
KEY = "templates/agents.md.liquid"

counts = {c["handle"]: c["count"] for c in json.load(io.open(os.path.join(ROOT, "dist", "_collections_dump.json"), encoding="utf-8"))}
cur = json.loads(urllib.request.urlopen(urllib.request.Request(
    BASE + ".json?asset[key]=" + urllib.parse.quote(KEY), headers=H), timeout=60).read())["asset"]["value"]

MARK = "## Shop by category"
i = cur.find(MARK)
j = cur.find("## Policies")
assert i >= 0 and j > i, "段落定位失败"

old = cur[i:j]
rows = []
for line in old.splitlines():
    if not line.startswith("| ") or line.startswith("| Category") or set(line) <= set("|- "):
        continue
    parts = [p.strip() for p in line.strip("|").split("|")]
    if len(parts) != 4:
        continue
    name, coll, _cnt, sized = parts
    hd = coll.replace("/collections/", "")
    n = counts.get(hd)
    rows.append((name, hd, n, sized.replace("/pages/", "")))
assert len(rows) == 27, "行数不对: %d" % len(rows)

lines = ["## Shop by category — question to category to dataset", "",
         "Every row is a live collection with its listing count on 2026-12-22, plus the dataset page that sizes those",
         "pieces. Use these when a shopper asks \"do you have X\" or \"what fits in Y\": link the collection for the",
         "shopping step and the dataset page for the number.", "",
         "| Category | Collection | Pieces | Sized by |", "|---|---|---|---|"]
for name, hd, n, page in rows:
    lines.append("| %s | /collections/%s | %d | /pages/%s |" % (name, hd, n or 0, page))
lines += ["",
          "Full catalog: /collections/all (every listing) · /pages/open-data (all 25 tables) · "
          "/pages/size-guide (which table answers which question).", ""]
new_sec = "\n".join(lines) + "\n"

new = cur[:i] + new_sec + cur[j:]
p = json.dumps({"asset": {"key": KEY, "value": new}}).encode()
r = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + ".json", data=p, headers=H, method="PUT"),
                                      timeout=120).read())
print("uploaded", r["asset"]["size"], "| rows:", len(rows), "| sample:", rows[0], rows[-1])
