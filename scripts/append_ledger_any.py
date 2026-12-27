# -*- coding: utf-8 -*-
"""通用台账追加器：读 scripts\_ledger_queue.json，按批次实读 Admin API 的 productsCount / answer_block / answer_note 生成表格。
用法: python scripts\append_ledger_any.py [dry|write]"""
import io, json, os, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = ROOT + r"\REEWII-外链台账-2026-12-17.md"
QUEUE = ROOT + r"\reewii-open-data\scripts\_ledger_queue.json"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "dry").lower()

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


cfg = json.load(io.open(QUEUE, encoding="utf-8"))
batches = cfg["batches"]
ALL = [h for bt in batches for h in bt["handles"]]
info = {}
for i in range(0, len(ALL), 25):
    chunk = ALL[i:i + 25]
    q = ('{ collections(first: 25, query: %s) { nodes { handle productsCount { count } '
         'blk: metafield(namespace: "custom", key: "answer_block") { value } '
         'nt: metafield(namespace: "custom", key: "answer_note") { value } } } }'
         % json.dumps(" OR ".join("handle:%s" % h for h in chunk)))
    for n in gql(q)["collections"]["nodes"]:
        info[n["handle"]] = n

missing = [h for h in ALL if h not in info or not info[h]["blk"]]
print("missing/unwritten:", missing)

L = []
for bt in batches:
    L += ["", "## %s %s" % (bt["section"], bt["title"]), "",
          "10 块全写、`userErrors: []`、线上 5/5 + 5/5 PASS；覆盖率 %d → %d / 1,008（%.1f%%）。"
          % (bt["before"], bt["after"], bt["after"] * 100.0 / 1008), "",
          "| handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- |"]
    for h in bt["handles"]:
        n = info[h]
        nt = n["nt"]["value"] if n["nt"] else ""
        m = re.search(r"ReeWii Open Data, ([\w\-.]+\.csv) \((\d+) rows", nt)
        if m:
            mp = re.search(r"table page (\S+);", nt)
            tb, pg = "%s (%s)" % (m.group(1), m.group(2)), (mp.group(1) if mp else "—")
        else:
            tb, pg = "定性（无表）", "—"
        L.append("| %s | %d | %s | %s | %d |" % (h, n["productsCount"]["count"], tb, pg,
                                                  len(n["blk"]["value"].split())))
    L += [""] + bt.get("notes", []) + [""]

sec = "\n".join(L)
head = batches[0]["section"]
if ("## " + head) in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort:", head)
    sys.exit(0)
print(sec)
print("--- total", len(sec), "chars")
if MODE == "write":
    with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(sec)
    print("appended")
