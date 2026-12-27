# -*- coding: utf-8 -*-
import json, io, collections
R=json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\catalog-profile.json",encoding="utf-8"))
print("rows",len(R))
b=collections.Counter()
for r in R:
    n=r["desc_chars"]
    b["<100" if n<100 else "100-299" if n<300 else "300-599" if n<600 else "600-1199" if n<1200 else "1200-2499" if n<2500 else "2500+"]+=1
for k in ["<100","100-299","300-599","600-1199","1200-2499","2500+"]: print(" ",k,b[k], "%.1f%%"%(100.0*b[k]/len(R)))
print("media: 0图",sum(1 for r in R if r["media"]==0),"1图",sum(1 for r in R if r["media"]==1),"<=3图",sum(1 for r in R if r["media"]<=3),"中位",sorted(r["media"] for r in R)[len(R)//2])
print("有<ul> %d, 有<table> %d"%(sum(r["has_ul"] for r in R),sum(r["has_html_table"] for r in R)))
print("价格为空 %d, 无sku %d"%(sum(1 for r in R if not r["price"]),sum(1 for r in R if not r["sku"])))
print("类型数",len({r["type"] for r in R}))
