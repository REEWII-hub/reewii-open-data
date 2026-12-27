# -*- coding: utf-8 -*-
"""Retry the live collection pages with backoff; confirm the new copy, the internal
links, and that the stray "Bedroom Furniture" heading is gone."""
import gzip, re, time, urllib.error, urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

CHECKS = {
    "bath": ("Vanity width and the clear floor space", "bathroom-vanity-clearance"),
    "cookware": ("base diameter against your burner", "kitchen-island-aisle-width"),
    "kitchen-dining": ("bowl-lift are not interchangeable", "open-data"),
    "automotive-lighting": ("10 to 110 V", "open-data"),
}


def fetch(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept-Language": "en-US,en;q=0.9"})
            with OP.open(req, timeout=60) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return r.status, raw.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                time.sleep(8 * (i + 1)); continue
            return e.code, ""
        except Exception as e:
            if i < tries - 1:
                time.sleep(5); continue
            return type(e).__name__, ""
    return "retry-exhausted", ""


for h, (sign, link) in CHECKS.items():
    code, html = fetch("https://reewii.com/collections/" + h)
    if not html:
        print("%-22s %s" % (h, code)); time.sleep(3); continue
    t = re.search(r"<title[^>]*>(.*?)</title>", html, re.S)
    print("%-22s %s  %dKB  title=%r" % (h, code, len(html) // 1024,
                                        (t.group(1).strip() if t else "")[:64]))
    print("   copy rendered: %s | internal link present: %s | stray heading: %s" %
          (sign in html, ("/pages/" + link) in html, "Bedroom Furniture" in html))
    time.sleep(4)
