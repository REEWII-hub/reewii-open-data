# -*- utf-8 -*-
import io
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
s = io.open(p, encoding='utf-8').read()
print(s[-1600:])
