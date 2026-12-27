# -*- coding: utf-8 -*-
"""给 /pages/open-data 的 mirrors 区块追加 Read the Docs 与 GitBook 两条真实链接"""
import json, os, urllib.request, urllib.parse

ENV = {}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
PAGE_ID = 173418971430
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with opener.open(r, timeout=60) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages/{PAGE_ID}.json", headers=H)
html = json.loads(body)["page"]["body_html"]

bak = os.path.join(ROOT, "dist", "shopify-backup", "page-open-data.html.bak")
os.makedirs(os.path.dirname(bak), exist_ok=True)
open(bak, "w", encoding="utf-8", newline="").write(html)
print("backup:", bak, os.path.getsize(bak))

NEW_ITEMS = """    <li>
<a href="https://reewii-data-reference.readthedocs.io/en/latest/" target="_blank" rel="noopener">Read the Docs - browsable documentation</a> - one page per table with the field dictionary inline, so a single table can be linked from a ticket or a spec without pulling the whole archive.</li>
    <li>
<a href="https://reewii.gitbook.io/reewii-docs" target="_blank" rel="noopener">GitBook - browsable documentation</a> - a second documentation copy of the same 24 tables, useful when you want the schema and the numbers on one screen.</li>
"""

if "readthedocs" in html or "gitbook.io" in html:
    print("already present, nothing to do")
else:
    old_p = "Same files, same row ids, four places."
    new_p = "Same files, same row ids, wherever you open them."
    changed = False
    if old_p in html:
        html = html.replace(old_p, new_p, 1)
        changed = True
        print("paragraph updated")
    i = html.index('id="mirrors"')
    j = html.index("</ul>", i)
    html = html[:j] + NEW_ITEMS + html[j:]
    print("items inserted at", j)
    st, r = req("PUT", f"https://{SHOP}/admin/api/{VER}/pages/{PAGE_ID}.json",
                {"page": {"id": PAGE_ID, "body_html": html}}, headers=H)
    print("put:", st)
    if st != 200:
        print(r[:400])
    else:
        saved = json.loads(r)["page"]["body_html"]
        print("saved bytes:", len(saved.encode("utf-8")),
              "| rtd:", saved.count("readthedocs"), "| gitbook:", saved.count("gitbook.io"))
