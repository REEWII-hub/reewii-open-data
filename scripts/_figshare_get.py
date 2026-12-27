# -*- utf-8 -*-
import json, requests
P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
r = requests.get("https://api.figshare.com/v2/articles/35336998", proxies=P, timeout=40)
print("status", r.status_code, "ctype", r.headers.get("content-type"))
if r.status_code == 200:
    d = r.json()
    out = {k: d.get(k) for k in ["title", "description", "doi", "version", "published_date", "url_public_html"]}
    open("dist/figshare_35336998_before.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1)[:2000])
else:
    print(r.text[:500])
