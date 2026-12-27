# -*- utf-8 -*-
"""核 pypi / render 两个副本的版本口径落点。"""
import json, re, urllib.request
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890",
                                                             "https": "http://127.0.0.1:7890"}))
d = json.loads(OP.open("https://pypi.org/pypi/reewii-open-data/json", timeout=60).read().decode())
info = d["info"]
print("pypi latest:", info.get("version"), "| releases:", sorted(d["releases"].keys()))
desc = info.get("description") or ""
print("desc chars:", len(desc))
for s in ["16 tables", "24 tables", "25 tables", "275 rows", "287 rows", "v2.2.0", "2.4.0", "25290889", "25448057"]:
    if s.lower() in desc.lower():
        print("  desc contains:", s)
m = re.findall(r"[^.\n]{0,90}(?:24 tables|275 rows|v2\.2\.0)[^.\n]{0,90}", desc)
for line in m[:6]:
    print("  >", line.strip()[:150])

OP2 = urllib.request.build_opener(urllib.request.ProxyHandler({}))
html = OP2.open("https://reewii-open-data.onrender.com/?cb=s1", timeout=90).read().decode("utf-8", "ignore")
print("\nrender bytes:", len(html))
for s in ["25 tables", "287 rows", "2.4.0", "24 tables", "275 rows", "v2.2.0"]:
    print("  render contains %-10s %s" % (s, s in html))
