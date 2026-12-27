# -*- coding: utf-8 -*-
"""Repair control characters that leaked into the doc from non-raw escape sequences."""
import io, re

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
s = io.open(p, encoding="utf-8").read()
before = len(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", s))
s2 = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "\\\\", s)
io.open(p, "w", encoding="utf-8").write(s2)
print("control chars fixed:", before)
print(s2[-800:])
