# -*- coding: utf-8 -*-
"""Measure the header after the menu cap."""
import io, re, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


def get(u):
    req = urllib.request.Request(u + "?cachebust=" + str(__import__("time").time()),
                                headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")


for url, tag in [("https://reewii.com/", "home2"), ("https://reewii.com/collections/dressers", "coll2")]:
    try:
        h = get(url)
    except Exception as e:
        print(url, "ERR", str(e)[:120])
        continue
    io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\%s_live.html" % tag,
            "w", encoding="utf-8").write(h)
    head = re.search(r"<header.*?</header>", h, re.S)
    seg = head.group(0) if head else ""
    print("=" * 55, tag)
    print("  page chars      %8d  (was %d)" % (len(h), 2462304 if tag == "home2" else 3148233))
    print("  header chars    %8d  (was 876027)" % len(seg))
    print("  header anchors  %8d  (was 747)" % len(re.findall(r"<a\s", seg)))
    print("  collection links%8d  (was 657)" % len(re.findall(r'href="/collections/', seg)))
    print("  img tags        %8d  (was 158)" % len(re.findall(r"<img", seg)))
    print("  liquid errors   %8d" % len(re.findall(r"Liquid error|Liquid syntax error", h)))
    print("  panels/titles:", len(re.findall(r'<p class="h5">', seg)),
          [t for t in re.findall(r'<p class="h5">([^<]{1,30})</p>', seg)][:12])
    print("  'All ... →' links:", len(re.findall(r"All [^<]{1,40} &rarr;|All [^<]{1,40} →", seg)))
