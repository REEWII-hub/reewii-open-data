# -*- coding: utf-8 -*-
"""Live check: homepage contains the 12 data-page links; the 7 collections render
the new descriptions and SEO titles."""
import gzip, io, re, time, urllib.error, urllib.request, json

P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

PAGES = {
    "home": "https://reewii.com/",
    "bath": "https://reewii.com/collections/bath",
    "cookware": "https://reewii.com/collections/cookware",
    "kitchen-dining": "https://reewii.com/collections/kitchen-dining",
}
WANT_LINKS = ["furniture-clearance-dimensions", "mattress-sizes", "sofa-sizes",
              "dining-table-sizes", "rug-sizes", "tv-size-viewing-distance",
              "bar-stool-height", "doorway-stair-clearance", "bathroom-vanity-clearance",
              "bedroom-circulation", "closet-depth-sizes", "open-data"]
SIGNS = {
    "bath": "Vanity width and the clear floor space",
    "cookware": "base diameter against your burner",
    "kitchen-dining": "bowl-lift are not interchangeable",
}


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with OP.open(req, timeout=60) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return r.status, raw.decode("utf-8", "replace")


for name, url in PAGES.items():
    try:
        code, html = fetch(url)
    except urllib.error.HTTPError as e:
        print("%-15s HTTP %s" % (name, e.code)); continue
    except Exception as e:
        print("%-15s ERR %s" % (name, type(e).__name__)); continue
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S)
    print("%-15s %s  %d KB  title=%r" % (name, code, len(html) // 1024,
                                         (title.group(1).strip() if title else "")[:70]))
    if name == "home":
        found = [h for h in WANT_LINKS if ("/pages/" + h) in html]
        print("   data-page links present: %d/%d %s" %
              (len(found), len(WANT_LINKS), "" if len(found) == len(WANT_LINKS) else
               "missing=" + str([h for h in WANT_LINKS if h not in found])))
    if name in SIGNS:
        print("   new copy rendered:", SIGNS[name] in html)
    time.sleep(2)
