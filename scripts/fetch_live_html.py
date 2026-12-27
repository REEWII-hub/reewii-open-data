# -*- coding: utf-8 -*-
"""Try to grab the live collection HTML from alternate hosts to inspect raw markup."""
import io, json, ssl, http.client
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
HH = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
      "Accept-Language": "en-US,en;q=0.9", "Connection": "close"}
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

targets = [
    ("twjuaz-n1.myshopify.com", "/collections/boho-bedroom-furniture"),
    ("www.reewii.com", "/collections/boho-bedroom-furniture?x=9"),
    ("reewii.com", "/collections/boho-bedroom-furniture.json"),
]
for host, path in targets:
    try:
        C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120); C.set_tunnel(host, 443)
        C.request("GET", path, headers=HH)
        r = C.getresponse(); body = r.read().decode("utf-8", "replace")
        print(host + path, "->", r.status, "len", len(body))
        if r.status == 200 and len(body) > 5000:
            name = host.split(".")[0].replace("-", "_")
            io.open(ROOT + r"\reewii-open-data\dist\live-%s.html" % name, "w", encoding="utf-8").write(body)
            for tag in ["PROBE_TAIL_OK", "rw-tail-probe", "Related collections", "rw-related-next", "rw-rel__"]:
                print("   ", tag, tag in body)
        C.close()
    except Exception as e:
        print(host, "ERR", e)
