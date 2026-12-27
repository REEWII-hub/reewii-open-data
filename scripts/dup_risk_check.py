# -*- coding: utf-8 -*-
import json, io, collections
P=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dup-clusters.json"
cl=json.load(io.open(P,encoding="utf-8"))
drop=keep_risk=price_diff=desc_diff=0
risky=[]
pd_=[]
for c in cl:
    k=c["members"][0]; ds=c["members"][1:]
    drop+=len(ds)
    kinv=sum(1 for x in [k] if (x["inv"] or 0)>0)
    dinv=sum(1 for x in ds if (x["inv"] or 0)>0)
    if dinv and not kinv:
        keep_risk+=1; risky.append((c["cluster"],k["handle"],k["inv"],[(d["handle"],d["inv"]) for d in ds]))
    if len({x["price"] for x in c["members"]})>1: price_diff+=1
    if len({x["desc_chars"] for x in c["members"]})>1: desc_diff+=1
print("clusters",len(cl),"drop_total",drop)
print("KEEP无库存但DROP有库存的簇:",keep_risk)
print("簇内价格不一致:",price_diff)
print("簇内描述长度不一致:",desc_diff)
for r in risky[:12]: print("  ",r)
inv_pos=sum(1 for c in cl for m in c["members"] if (m["inv"] or 0)>0)
print("全簇成员中有正库存的商品数:",inv_pos,"/",sum(c["n"] for c in cl))
