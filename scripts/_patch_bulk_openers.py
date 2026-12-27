# -*- coding: utf-8 -*-
"""把批量引擎的开头句式改成主谓中性（兼容单复数），并刷新通用类判据。"""
import io, re

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts\bulk_answer_blocks.py"
t = io.open(p, encoding="utf-8").read()

start = t.index("OPEN = [")
end = t.index("]", start) + 1
t = t[:start] + '''OPEN = [
    "The test for {t} is the space it has to fit: {c}.",
    "With {t}, start from the room rather than the photo: {c}.",
    "Buying {t} comes down to three checks: {c}.",
    "For {t}, three things have to line up: {c}.",
    "Judge {t} on what happens after the first week: {c}.",
    "Three things decide {t}: {c}.",
    "Choose {t} on the parts you will touch daily: {c}.",
    "What makes {t} worth it: {c}.",
]''' + t[end:]

gs = t.index("GENERIC = (False, [")
ge = t.index("])", gs) + 2
t = t[:gs] + '''GENERIC = (False, [
  "a size that fits the space it is meant for", "material that survives the way it gets used",
  "a finish that still looks right after a season", "a weight you can move without help",
  "feet or fixings that suit the floor you have", "a shape that stores away when it is not in use",
  "parts you can still buy in a year", "a colour that works with the rest of the room",
  "assembly you can do alone, without a second pair of hands",
  "a price that matches how often it gets used"])''' + t[ge:]

# 开头句式里 {T} 已不再使用，保留 format 兼容
io.open(p, "w", encoding="utf-8").write(t)
print("patched openers + generic clauses")
