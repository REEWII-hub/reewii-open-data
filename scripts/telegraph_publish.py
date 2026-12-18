# -*- coding: utf-8 -*-
import json, os, re, urllib.parse, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
TOK_FILE = os.path.join(ROOT, ".telegraph_token")


def api(method, params):
    url = f"https://api.telegra.ph/{method}?" + urllib.parse.urlencode(params)
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with op.open(r, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": e.read().decode()[:300]}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


if os.path.exists(TOK_FILE):
    TOKEN = open(TOK_FILE, encoding="utf-8").read().strip()
else:
    res = api("createAccount", {"short_name": "ReeWiiData", "author_name": "ReeWii Open Data"})
    print("createAccount:", json.dumps(res, ensure_ascii=False)[:300])
    if not res.get("ok"):
        raise SystemExit(1)
    TOKEN = res["result"]["access_token"]
    open(TOK_FILE, "w", encoding="utf-8").write(TOKEN)


def a(href, text):
    return {"tag": "a", "attrs": {"href": href}, "children": [text]}


PAGES = [
    {
        "title": "US Furniture Clearance Cheat Sheet: The Numbers Behind a Room That Works",
        "nodes": [
            {"tag": "p", "children": ["Most furniture that 'does not fit' actually fits. The problem is the walking and pulling space around it. Below are the working numbers we keep coming back to."]},
            {"tag": "h3", "children": ["Sofa and coffee table"]},
            {"tag": "ul", "children": [
                {"tag": "li", "children": ["Main walkway behind a sofa: 30 to 36 inches."]},
                {"tag": "li", "children": ["Coffee table to sofa front: 14 to 18 inches for legroom and shins."]},
                {"tag": "li", "children": ["Coffee table to TV stand: 30 inches minimum if people walk between them."]},
            ]},
            {"tag": "h3", "children": ["Dining and kitchen"]},
            {"tag": "ul", "children": [
                {"tag": "li", "children": ["Chair pullout behind a dining chair: 36 inches to stand and push back."]},
                {"tag": "li", "children": ["Kitchen island aisle: 42 inches single cook, 48 inches two cooks."]},
                {"tag": "li", "children": ["Island to wall with appliances open: 48 inches."]},
            ]},
            {"tag": "p", "children": ["Every figure above ships with a source type and a last-verified date in the open tables: ", a("https://reewii.com/pages/open-data", "ReeWii open data"), "."]},
            {"tag": "p", "children": ["The full room-by-room version, 24 tables and 275 rows under CC BY 4.0: ", a("https://reewii.com/pages/open-data", "https://reewii.com/pages/open-data"), "."]},
            {"tag": "p", "children": ["Interactive table browser: ", a("https://reewii-open-data-explorer.netlify.app", "Netlify mirror"), " / ", a("https://reewii-hub.github.io/reewii-open-data/", "GitHub Pages mirror"), "."]},
            {"tag": "p", "children": ["Published by TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong."]},
        ],
    },
    {
        "title": "Mattress Sizes and the Room Each One Actually Needs",
        "nodes": [
            {"tag": "p", "children": ["A king mattress is 76 by 80 inches. The bed is rarely what makes a bedroom feel tight. The space you need to walk, dress and open a closet is."]},
            {"tag": "ul", "children": [
                {"tag": "li", "children": ["Twin 38x75, Twin XL 38x80, Full 54x75, Queen 60x80, King 76x80, California King 72x84."]},
                {"tag": "li", "children": ["Circulation at the foot of the bed: 24 inches minimum, 30 preferred."]},
                {"tag": "li", "children": ["Nightstand gap to bed edge: touching or up to 2 inches."]},
                {"tag": "li", "children": ["Dresser drawer pullout plus standing room: 36 inches."]},
            ]},
            {"tag": "p", "children": ["Rule of thumb: a queen needs a room at least 10 by 10 feet to keep 24-inch walkways on three sides. A king wants 12 by 12."]},
            {"tag": "p", "children": ["Source tables with citations: ", a("https://reewii.com/pages/open-data", "ReeWii open data"), "."]},
            {"tag": "p", "children": ["Mirror with the same 24 tables: ", a("https://reewii-hub.github.io/reewii-open-data/", "GitHub Pages"), " and ", a("https://reewii-open-data-explorer.netlify.app", "Netlify"), "."]},
            {"tag": "p", "children": ["Data is CC BY 4.0. Attribution: ReeWii Open Data, TREELEN INTERNATIONAL LIMITED."]},
        ],
    },
    {
        "title": "Kitchen Island Aisle Widths: What Actually Fits",
        "nodes": [
            {"tag": "p", "children": ["An island is a traffic decision before it is a design decision. Three widths cover almost every US kitchen."]},
            {"tag": "ul", "children": [
                {"tag": "li", "children": ["36 inches: one person passing, no appliance doors open."]},
                {"tag": "li", "children": ["42 inches: one cook working, dishwasher open."]},
                {"tag": "li", "children": ["48 inches: two cooks, oven and dishwasher open at once."]},
            ]},
            {"tag": "p", "children": ["Seating adds depth: a 15-inch overhang gives knee room for a stool; 12 inches is the minimum for a shallow perch."]},
            {"tag": "p", "children": ["Bar stool seat height for a 36-inch counter: 24 to 26 inches. For a 42-inch bar: 28 to 30 inches."]},
            {"tag": "p", "children": ["Every row in our kitchen table carries a source type and verified date: ", a("https://reewii.com/pages/open-data", "ReeWii open data"), "."]},
            {"tag": "p", "children": ["Machine-readable mirrors: ", a("https://reewii-open-data-explorer.netlify.app", "Netlify"), ", ", a("https://reewii-hub.github.io/reewii-open-data/", "GitHub Pages"), ", ", a("https://huggingface.co/spaces/reewii/reewii-open-data-explorer", "Hugging Face"), "."]},
        ],
    },
]

created = []
for p in PAGES:
    res = api("createPage", {
        "access_token": TOKEN,
        "title": p["title"],
        "author_name": "ReeWii Open Data",
        "content": json.dumps(p["nodes"], ensure_ascii=False),
        "return_content": "false",
    })
    if res.get("ok"):
        u = res["result"]["url"]
        created.append(u)
        print("OK", u)
    else:
        print("FAIL", p["title"][:40], res.get("error"))

# check rel attribute of outbound links on the first page
if created:
    r = urllib.request.Request(created[0], headers={"User-Agent": "Mozilla/5.0"})
    html = op.open(r, timeout=60).read().decode("utf-8", "replace")
    links = re.findall(r'<a[^>]*href="https://reewii[^"]*"[^>]*>', html)
    print("---- outbound anchors on page 1 ----")
    for l in links[:8]:
        print(" ", l)
