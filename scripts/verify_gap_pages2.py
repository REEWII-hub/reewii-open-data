# -*- coding: utf-8 -*-
import random, re, urllib.request

def get(url):
    rq = urllib.request.Request(url + ("&" if "?" in url else "?") + "cb=%d" % random.randint(100000, 999999),
                                headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    return urllib.request.urlopen(rq, timeout=60).read().decode("utf-8", "ignore")

for h in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance",
          "furniture-clearance-dimensions", "bedroom-circulation"]:
    html = get("https://reewii.com/pages/" + h)
    d = re.search(r'name="description" content="(.*?)"', html, re.S)
    print("==", h, "len", len(html))
    print("   bad-link leaked:", html.count("/pages/furniture-clearances\""))
    print("   to new pages:", html.count("apartment-furniture-clearance-chart"), html.count("ada-vs-design-guideline-clearance"))
    print("   desc:", (d.group(1)[:160] if d else None))

# 两页里的所有内链是否 200
for h in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance"]:
    html = get("https://reewii.com/pages/" + h)
    links = sorted(set(re.findall(r'href="(/pages/[a-z0-9\-]+)"', html)))
    print("--", h, "internal links:", len(links))
    for l in links:
        try:
            u = "https://reewii.com" + l
            code = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).status
        except Exception as e:
            code = str(e)[:40]
        print("    ", code, l)
