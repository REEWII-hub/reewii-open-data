# -*- coding: utf-8 -*-
import json, io, re, collections
cl=json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dup-clusters.json",encoding="utf-8"))
COLORS=set("""black white gray grey beige brown walnut oak natural navy blue green red pink purple yellow orange gold silver chrome brass bronze copper clear ivory cream taupe teal turquoise coral burgundy wine espresso charcoal lightgray darkgray multicolor transparent""".split())
cnt=collections.Counter(); hits=[]
for c in cl:
    for m in c["members"]:
        tail=m["handle"].split("-")[-1]
        cnt[tail]+=1
print("样本 handle 末段 top40:", cnt.most_common(40))
# 价格差异 vs 同价
pdiff=sum(1 for c in cl if len({m["price"] for m in c["members"]})>1)
print("价格不同簇:",pdiff,"/",len(cl))
# 描述完全相同（同款不同色常见）
samedesc=sum(1 for c in cl if len({m["desc_chars"] for m in c["members"]})==1)
print("描述长度全同簇:",samedesc)
