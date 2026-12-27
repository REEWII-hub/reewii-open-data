# -*- coding: utf-8 -*-
import gzip, io, re, urllib.request, os

OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
r = OP.open(urllib.request.Request("https://reewii.com/", headers={"User-Agent": UA}), timeout=60)
raw = r.read()
if r.headers.get("Content-Encoding") == "gzip":
    raw = gzip.decompress(raw)
h = raw.decode("utf-8", "replace")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "home-live.html")
io.open(out, "w", encoding="utf-8").write(h)
print("bytes", len(h))
i = h.find("rw-data-pages")
print("anchor at", i)
seg = h[max(0, i - 200): i + 8000]
print("pages links in segment:", sorted(set(re.findall(r'/pages/([a-z0-9\-]+)', seg))))
print("---- segment head ----")
print(seg[:1500])
