import json
import sys

import requests

S = requests.Session()
S.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
        "Content-Type": "application/json",
    }
)
S.proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}

body = open(sys.argv[1], encoding="utf-8").read()
title = sys.argv[2] if len(sys.argv) > 2 else ""

payload = {"body": body}
if title:
    payload["title"] = title

r = S.post("https://write.as/api/posts", data=json.dumps(payload), timeout=60)
print(r.status_code)
try:
    d = r.json()
    print(json.dumps(d, ensure_ascii=False)[:600])
    if d.get("data", {}).get("slug"):
        print("URL:", "https://write.as/" + d["data"]["slug"])
except Exception:
    print(r.text[:600])
