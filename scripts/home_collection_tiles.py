# -*- coding: utf-8 -*-
"""Do homepage main-content (non-header) collection tiles exist? Print them."""
import io, re, urllib.request, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
req = urllib.request.Request("https://reewii.com/?cb=%d" % time.time(), headers={"User-Agent": UA})
h = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_20261220.html",
        "w", encoding="utf-8").write(h)
main = h.split("<main", 1)[1].split("</main>", 1)[0]
links = re.findall(r'<a[^>]+href="(/collections/[^"#?]+)"[^>]*>(.*?)</a>', main, re.S)
print("main-content collection anchors:", len(links))
seen = []
for u, t in links:
    txt = re.sub(r"<[^>]+>", " ", t)
    txt = re.sub(r"\s+", " ", txt).strip()
    if (u, txt) not in seen:
        seen.append((u, txt))
for u, t in seen[:40]:
    print("  %-45s | %s" % (u, t[:60]))
print("unique:", len(seen))
