# -*- utf-8 -*-
import json, re, io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme_all\templates__page.json"
raw = io.open(P, encoding="utf-8").read()
print("bytes", len(raw))
print("head", raw[:200].replace("\n", " "))
tpl = json.loads(raw)
print("top keys", list(tpl.keys()))
print("order", tpl.get("order"))
secs = tpl.get("sections", {})
for k, v in secs.items():
    t = v.get("type")
    s = v.get("settings", {})
    txt = json.dumps(s, ensure_ascii=False)
    flag = ""
    for pat in ["Living Room Ideas", "How to Furnish", "living room", "bed frame", "sofa"]:
        if pat.lower() in txt.lower():
            flag += f" <{pat}>"
    print(f"{k:>24} | type={t} | settings_len={len(txt)} | blocks={len(v.get('block_order') or v.get('blocks') or [])}{flag}")
