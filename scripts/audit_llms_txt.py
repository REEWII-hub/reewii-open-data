# -*- coding: utf-8 -*-
"""看 llms.txt 结构与托管方式，以及 robots 里的 IndexNow 线索。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0"}


def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90)
    return r, r.read().decode("utf-8", "ignore")


r, txt = get("https://reewii.com/llms.txt")
print("llms.txt status:", r.status, "| type:", r.headers.get("content-type"), "| server:", r.headers.get("server"))
print("bytes:", len(txt), "| lines:", txt.count("\n"))
print("has collections index:", "/collections/" in txt, "| collection links:", txt.count("/collections/"))
print("has data tables list:", txt.count("table"), "| zenodo:", txt.count("10.5281"))
print("--- headings ---")
for line in txt.splitlines():
    if line.startswith("#"):
        print(line[:100])
rr, rob = get("https://reewii.com/robots.txt")
print("--- robots indexnow/key hints ---")
for line in rob.splitlines():
    if re.search(r"(indexnow|key|sitemap|agent)", line, re.I):
        print(line[:120])
