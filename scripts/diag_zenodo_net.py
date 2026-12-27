# -*- coding: utf-8 -*-
"""诊断 zenodo 连通性：直连 / 代理，api 与 www"""
import urllib.request, socket

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Accept": "application/json"}

for host in ["zenodo.org", "api.zenodo.org", "www.zenodo.org"]:
    try:
        print(host, "->", socket.gethostbyname(host))
    except Exception as e:
        print(host, "DNS ERR", e)

urls = ["https://zenodo.org/api/records/25290889", "https://www.zenodo.org/api/records/25290889"]
for u in urls:
    for use_proxy in (False, True):
        try:
            req = urllib.request.Request(u, headers=UA)
            if use_proxy:
                op = urllib.request.build_opener(urllib.request.ProxyHandler(
                    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
                r = op.open(req, timeout=30)
            else:
                r = urllib.request.urlopen(req, timeout=30)
            print(u, "proxy=", use_proxy, "->", r.status, len(r.read()))
            break
        except Exception as e:
            print(u, "proxy=", use_proxy, "ERR", type(e).__name__, str(e)[:80])
