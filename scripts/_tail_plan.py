# -*- utf-8 -*-
import io
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-7天执行计划.md"
s = io.open(p, encoding="utf-8").read()
print("chars", len(s))
print(s[-2200:])
