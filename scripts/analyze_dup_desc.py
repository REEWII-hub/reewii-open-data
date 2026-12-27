# -*- coding: utf-8 -*-
import json, io, collections
R=json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\catalog-profile.json",encoding="utf-8"))
c=collections.Counter(r["desc_chars"] for r in R)
print("distinct desc_chars:", len(c), "of", len(R))
print("top repeated lengths:", c.most_common(8))
big=[k for k,v in c.items() if v>=5]
print("长度出现>=5次的商品占比: %.1f%%" % (100.0*sum(c[k] for k in big)/len(R)))
# 描述长度与图片、表格的关系
import statistics
z=[r for r in R if r["desc_chars"]<600]
print("短描述(<600)商品数", len(z), "其中有<table>", sum(r["has_html_table"] for r in z))
