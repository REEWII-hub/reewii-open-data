# -*- coding: utf-8 -*-
import json, os, re, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}

def get(u):
    return op.open(urllib.request.Request(u, headers=H), timeout=90).read().decode("utf-8", "replace")

page = get("https://www.kaggle.com/datasets/reewiishop/reewii-open-data")
print("has title:", "ReeWii Open Data" in page)
print("has 'sign in':", "Sign in" in page or "Sign In" in page or "Login" in page)
print("script tags:", page.count("<script"))
print("head snippet:", page[:300].replace("\n", " "))

for rid in ("25243604", "25290889", "25243603"):
    try:
        rec = json.loads(get("https://zenodo.org/api/records/" + rid))
        md = rec.get("metadata", {})
        desc = re.sub(r"<[^>]+>", " ", md.get("description", ""))
        print("\n--", rid, "|", md.get("title")[:70])
        print("   version:", md.get("version"), "| desc chars:", len(desc))
        for k in ("supersed", "deprecat", "do not cite", "25290889", "25243603", "figshare", "v2.2.0"):
            if k.lower() in desc.lower():
                print("   contains:", k)
    except Exception as e:
        print(rid, "ERR", e)

print("\n-- token files --")
for root in (r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat",):
    for dp, dn, fn in os.walk(root):
        if ".git" in dp:
            continue
        for f in fn:
            low = f.lower()
            if "zenodo" in low or "figshare" in low:
                print(os.path.join(dp, f))
