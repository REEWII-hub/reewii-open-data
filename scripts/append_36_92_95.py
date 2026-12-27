# -*- coding: utf-8 -*-
"""追加 §36.92–§36.95：答案块 batch 52–55（40 块），覆盖率 491 -> 531。
从 Admin API 实读 productsCount / answer_block / answer_note，词数与依据表由脚本还原。用法: python scripts\append_36_92_95.py [write]"""
import io, json, re, sys, urllib.parse, urllib.request

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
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


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


BATCHES = [
 (52, 491, 501, ["modern-bedroom-furniture", "standard-bed-frames-panel", "clothes-drying-racks",
                 "salt-lamps", "scented-candles-home-fragrance", "umbrellas-shades", "balloons-letter",
                 "quilts-sets", "cooling-racks", "camping-pillows"]),
 (53, 501, 511, ["kids-comforter-sets", "boho-dining-room-furniture", "lamp-shades", "vases",
                 "liquid-motion-lamps", "drying-racks", "wall-decor", "step-lights",
                 "garden-pots-planters", "decorative-lighting-projectors"]),
 (54, 511, 521, ["drawers", "home-improvement", "bathroom-storage", "bath-mats", "boho-floor-lamp",
                 "ornaments-ball", "wind-chimes-and-bells-spinner", "wearable-blankets-kids",
                 "wall-art-decals", "holiday-table-runners-centerpieces"]),
 (55, 521, 531, ["storage-beds", "christmas-village-tabletop", "baking-mats", "artificial-snow",
                 "string-and-led-strip-lights-solar", "specialty-clocks", "pillow-inserts",
                 "game-recreation", "disco-ball-lamps", "figurines-and-statues"]),
]

ALL = [h for _, _, _, hs in BATCHES for h in hs]
info = {}
for i in range(0, len(ALL), 25):
    chunk = ALL[i:i + 25]
    q = ('{ collections(first: 25, query: %s) { nodes { handle productsCount { count } '
         'blk: metafield(namespace: "custom", key: "answer_block") { value } '
         'nt: metafield(namespace: "custom", key: "answer_note") { value } } } }'
         % json.dumps(" OR ".join("handle:%s" % h for h in chunk)))
    for n in gql(q)["collections"]["nodes"]:
        info[n["handle"]] = n
    sys.stdout.flush()

missing = [h for h in ALL if h not in info or not info[h]["blk"]]
print("missing/unwritten:", missing)

TITLES = {
 52: "答案块 batch 52（10 块）：覆盖率 491 → 501 / 1,008（49.7%）",
 53: "答案块 batch 53（10 块）：覆盖率 501 → 511 / 1,008（50.7%）",
 54: "答案块 batch 54（10 块）：覆盖率 511 → 521 / 1,008（51.7%）",
 55: "答案块 batch 55（10 块）：覆盖率 521 → 531 / 1,008（52.7%）",
}
NOTES = {
 52: ["三张表接线：`modern-bedroom-furniture` 用卧室通路（Queen 132×116、步道 36）、`standard-bed-frames-panel` 用床头板 3 in 与 83 in 进深、`clothes-drying-racks` 用洗衣区前 36 in；其余 7 条定性。",
      "`scented-candles-home-fragrance` 页面 1454KB、`salt-lamps` 与 `quilts-sets` 正常，判定同前：集合内商品少。",
      "词数拦截 3 条（38–39 词）补收尾句后过检。"],
 53: ["表接线：`kids-comforter-sets` 用 twin 38×75 / 框 42×78 / 轨 2 in、`boho-dining-room-furniture` 用 72×36 → 144×108 与每座 24 + 44 in 走道；其余 8 条定性（灯具、花瓶、晒衣架、挂饰、台阶灯、花盆、投影灯）。",
      "本批起「一表一侧面」口径延续：mattress-sizes 第 7 次、dining-table-room 第 3 次，均取未用过的侧面（床垫对框、矩形六人位）。"],
 54: ["两张此前未用的表入库：`drawers` 用 dresser-clearance（18–20 in 深、侧 12、走道 30、>40 in 高需侧 24）、`home-improvement` 用 doorway-stair-clearance（32 in 净门 / 36 in 走道 / 58 in 沙发过关、84 in 只勉强）。",
      "`holiday-table-runners-centerpieces` 页面 1456KB（体量小），探针 + note 双命中。",
      "定性 8 条覆盖浴室收纳、浴室垫、波西米亚落地灯、圣诞球、风铃、儿童睡袋、墙贴、桌旗。"],
 55: ["`storage-beds` 用 mattress-sizes 第 8 个侧面（床垫抬高 4–6 in、Queen 60×80、床尾 36 in）；其余 9 条定性。",
      "生产口径提醒：定性块原稿含 `450 F` 被判「定性块带数字」，改写为 `oven heat` 后过检；词数拦截 3 条（37–39 词）。",
      "数字池实质见底：本批只有 1 条能落表，后续以定性块为主，note 一律标 `no dataset row`。"],
}

L = []
for no, before, after, hs in BATCHES:
    L += ["", "## §36.9%d %s" % (no - 50, TITLES[no]), "",
          "10 块全写、`userErrors: []`、线上 5/5 + 5/5 PASS；覆盖率 %d → %d / 1,008（%.1f%%）。"
          % (before, after, after * 100.0 / 1008), "",
          "| handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- |"]
    for h in hs:
        n = info[h]
        val = n["blk"]["value"]
        nt = n["nt"]["value"] if n["nt"] else ""
        m = re.search(r"ReeWii Open Data, ([\w\-.]+\.csv) \((\d+) rows", nt)
        if m:
            tb, pg = "%s (%s)" % (m.group(1), m.group(2)), ""
            mp = re.search(r"table page (\S+);", nt)
            pg = mp.group(1) if mp else "—"
        else:
            tb, pg = "定性（无表）", "—"
        L.append("| %s | %d | %s | %s | %d |" % (h, n["productsCount"]["count"], tb, pg, len(val.split())))
    L += [""] + NOTES[no] + [""]

sec = "\n".join(L)
if "## §36.92" in io.open(LEDGER, encoding="utf-8").read():
    print("§36.92 already present, abort")
    sys.exit(0)
print(sec[:1200])
print("... total", len(sec), "chars")
if MODE == "write":
    with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(sec)
    print("appended")
