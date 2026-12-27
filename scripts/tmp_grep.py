# -*- coding: utf-8 -*-
import io
P=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
s=io.open(P,encoding="utf-8").read()
for kw in [u"剩余 696 组不是标题问题", u"696 组 / 1,383 条属性无差异"]:
    i=s.find(kw)
    print(i, repr(s[max(0,i-90):i+180]) if i>0 else "NOT FOUND")
