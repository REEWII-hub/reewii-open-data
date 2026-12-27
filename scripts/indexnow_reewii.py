# -*- utf-8 -*-
"""Submit reewii.com URLs to IndexNow (Bing / Yandex share the protocol)."""
import json, urllib.error, urllib.request

KEY = "9db017f09bcfe651a76a9bac6c4d47a4"
HOST = "reewii.com"
URLS = [
    "https://reewii.com/pages/sofa-size-calculator",
    "https://reewii.com/pages/doorway-fit-calculator",
    "https://reewii.com/pages/rug-size-calculator",
    "https://reewii.com/blogs/all-about-home-decoration/will-it-fit-doorway-stair-elevator-checklist",
    "https://reewii.com/collections/living-room",
    "https://reewii.com/pages/sofa-sizes",
    "https://reewii.com/pages/rug-sizes",
    "https://reewii.com/pages/mattress-sizes",
    "https://reewii.com/pages/dining-table-sizes",
    "https://reewii.com/pages/closet-aisle",
]
payload = {"host": HOST, "key": KEY, "keyLocation": "https://%s/%s.txt" % (HOST, KEY), "urlList": URLS}
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

for endpoint in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
    req = urllib.request.Request(endpoint, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with op.open(req, timeout=60) as resp:
            print(endpoint, "->", resp.status, resp.read().decode()[:150])
    except urllib.error.HTTPError as e:
        print(endpoint, "-> HTTP", e.code, e.read().decode()[:150])
    except Exception as e:
        print(endpoint, "-> ERR", type(e).__name__, e)
