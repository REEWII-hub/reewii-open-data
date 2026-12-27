# -*- coding: utf-8 -*-
"""看 7890 代理的出口 IP / 地区，并探 Clash 控制口"""
import json, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
for u in ["https://ipinfo.io/json", "http://ip-api.com/json/?fields=query,country,city,isp"]:
    try:
        r = op.open(urllib.request.Request(u, headers={"User-Agent": "curl/8"}), timeout=25)
        print(u, "->", r.read().decode()[:220])
    except Exception as e:
        print(u, "ERR", e)

for port in [9090, 9097]:
    try:
        r = urllib.request.urlopen("http://127.0.0.1:%d/version" % port, timeout=4)
        print("clash api", port, r.read().decode()[:120])
    except Exception as e:
        print("clash api", port, "ERR", type(e).__name__)
