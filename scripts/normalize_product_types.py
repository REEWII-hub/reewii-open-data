# -*- coding: utf-8 -*-
"""Normalize Chinese product_type values to plain ASCII English types.

Read-only by default (dry run). Pass --apply to write via productUpdate.
Resumable: keeps dist/type-normalize-done.json with finished product ids.
"""
import io, json, os, ssl, sys, time, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DONE = os.path.join(ROOT, "dist", "type-normalize-done.json")
LOG = os.path.join(ROOT, "dist", "type-normalize.log")

MAP = {
    "衣柜/五斗柜": "Dressers",
    "卧室套装": "Bedroom Furniture Sets",
    "照明灯具": "Lighting Fixtures",
    "毯子及枕头": "Blankets & Pillows",
    "青少年儿童家具": "Kids Furniture",
    "客厅灯具": "Living Room Lighting",
    "厨房岛台及推车": "Kitchen Islands & Carts",
    "卧室收纳": "Bedroom Storage",
    "绞肉机": "Meat Grinders",
    "制冰机": "Ice Makers",
    "硬壳行李箱": "Hardside Luggage",
    "榨汁机": "Juicers",
    "浴室灯具": "Bathroom Lighting",
    "风扇": "Fans",
    "餐厅灯具": "Dining Room Lighting",
    "厨师机": "Stand Mixers",
    "墙面处理与材料": "Wall Treatments & Materials",
    "浴室配件": "Bathroom Accessories",
    "宠物床与家具": "Pet Beds & Furniture",
    "展示架及层架": "Display Shelves & Racks",
    "配件": "Accessories",
    "儿童自行车与骑乘玩具": "Kids Bikes & Ride-Ons",
    "办公桌及工作台": "Desks & Workbenches",
    "文件柜及储物柜": "Filing Cabinets & Lockers",
    "床品套装": "Bedding Sets",
    "床垫": "Mattresses",
    "卧室灯具": "Bedroom Lighting",
    "意式咖啡机": "Espresso Machines",
    "冰淇淋机": "Ice Cream Makers",
    "园艺手推车": "Garden Carts",
    "衣帽架": "Coat Racks",
    "桑拿房": "Saunas",
    "食品消毒机": "Food Sterilizers",
    "搅拌机": "Blenders",
    "电动气动工具": "Power Tools",
    "蹦床": "Trampolines",
    "手推车": "Carts",
    "美容与个护": "Beauty & Personal Care",
    "甲板箱及庭院储物": "Deck Boxes & Patio Storage",
    "懒人沙发": "Bean Bag Chairs",
    "浴室镜": "Bathroom Mirrors",
    "室内壁炉及配件": "Indoor Fireplaces & Accessories",
    "摇椅": "Rocking Chairs",
    "货物载具": "Cargo Carriers",
    "除雪工具": "Snow Removal Tools",
    "宠物笼舍": "Pet Crates & Hutches",
    "踏步机": "Steppers",
    "儿童软体游乐设备": "Kids Soft Play",
    "电动代步车": "Mobility Scooters",
    "双人沙发": "Loveseats",
    "洗碗机": "Dishwashers",
    "隐私屏风": "Privacy Screens",
    "工具推车": "Tool Carts",
    "马桶与坐浴盆": "Toilets & Bidet Seats",
    "高尔夫套装": "Golf Sets",
    "沙发床": "Sleeper Sofas",
    "墙面装饰": "Wall Decor",
    "梯子": "Ladders",
    "游戏桌": "Game Tables",
    "收纳篮、桶和其他容器": "Baskets, Bins & Containers",
    "软壳行李箱": "Softside Luggage",
    "猫爬架": "Cat Trees",
    "零部件": "Parts & Components",
    "浴室洗手盆": "Bathroom Sinks",
    "独立浴缸水龙头": "Freestanding Tub Faucets",
    "庭院家具套装": "Patio Furniture Sets",
    "绞盘": "Winches",
    "燃气取暖器": "Gas Heaters",
    "浴室水槽水龙头": "Bathroom Sink Faucets",
    "全身镜": "Full Length Mirrors",
}

P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(urllib.request.ProxyHandler(P), urllib.request.HTTPSHandler(context=ctx))
e = dict(l.split("=", 1) for l in io.open(ENV, encoding="utf-8-sig").read().splitlines() if "=" in l)
SHOP = e["SHOPIFY_SHOP"].replace(".myshopify.com", ""); VER = e["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": e["SHOPIFY_CLIENT_ID"],
                            "client_secret": e["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(OP.open(urllib.request.Request("https://%s.myshopify.com/admin/oauth/access_token" % SHOP, data=b,
                                               headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]


def gql(q, v):
    body = json.dumps({"query": q, "variables": v}).encode()
    for i in range(5):
        try:
            r = urllib.request.Request("https://%s.myshopify.com/admin/api/%s/graphql.json" % (SHOP, VER), data=body,
                                       headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
            return json.loads(OP.open(r, timeout=90).read().decode())
        except Exception as ex:
            log("  retry %d %s" % (i + 1, type(ex).__name__))
            time.sleep(3 * (i + 1))
    raise SystemExit("network dead")


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


Q_LIST = """query($c:String){ products(first:250, after:$c, sortKey:ID){ pageInfo{hasNextPage endCursor}
 edges{ node{ id handle productType } } } }"""
MUT = """mutation($input: ProductInput!){ productUpdate(input:$input){ product{ id productType }
 userErrors{ field message } } }"""

apply = "--apply" in sys.argv
todo = []
cur, seen = None, 0
while True:
    d = gql(Q_LIST, {"c": cur})
    blk = d["data"]["products"]
    for ed in blk["edges"]:
        n = ed["node"]; seen += 1
        pt = n["productType"] or ""
        if pt in MAP:
            todo.append((n["id"], pt, MAP[pt], n["handle"]))
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cur = blk["pageInfo"]["endCursor"]; time.sleep(0.25)

from collections import Counter
c = Counter(t[1] for t in todo)
log("scanned %d products; to change %d" % (seen, len(todo)))
for k, v in c.most_common():
    log("   %-24s -> %-28s %d" % (k, MAP[k], v))

# 也给 Shopify CSV 导入留一份（Handle + Type 两列，导入只能更新这两列）
import csv
csvp = os.path.join(ROOT, "dist", "type-normalize.csv")
with io.open(csvp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Handle", "Type"])
    for _pid, _old, _new, _handle in todo:
        w.writerow([_handle, _new])
log("csv written: %s (%d rows)" % (csvp, len(todo)))

if not apply:
    log("DRY RUN. re-run with --apply to write.")
    sys.exit(0)

done = set(json.load(io.open(DONE, encoding="utf-8"))) if os.path.exists(DONE) else set()
ok = fail = 0
for pid, old, new in todo:
    if pid in done:
        continue
    d = gql(MUT, {"input": {"id": pid, "productType": new}})
    try:
        errs = d["data"]["productUpdate"]["userErrors"]
    except Exception:
        errs = [{"message": json.dumps(d)[:150]}]
    if errs:
        fail += 1
        log("FAIL %s %s -> %s : %s" % (pid, old, new, errs))
    else:
        ok += 1
        done.add(pid)
        if ok % 50 == 0:
            json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
            log("progress ok=%d fail=%d" % (ok, fail))
    time.sleep(0.35)

json.dump(sorted(done), io.open(DONE, "w", encoding="utf-8"))
log("DONE ok=%d fail=%d total=%d" % (ok, fail, len(todo)))
