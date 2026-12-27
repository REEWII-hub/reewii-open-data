# -*- coding: utf-8 -*-
import json, io, subprocess, re
P=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\title-plan.json"
P2=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\title-plan2.json"
pl=json.load(io.open(P,encoding="utf-8"))+json.load(io.open(P2,encoding="utf-8"))
samp=[pl[0],pl[20],pl[200],pl[-1],pl[300]]
for p in samp:
    url="https://reewii.com/products/%s"%p["handle"]
    r=subprocess.run(["curl.exe","-s","-x","http://127.0.0.1:7890",url],capture_output=True)
    h=r.stdout.decode("utf-8","ignore")
    m=re.search(r"<title>(.*?)</title>",h,re.S)
    print(p["handle"][:44],"|",(m.group(1).strip()[:70] if m else "NO TITLE"),"| expect:",p["new"][-38:])
