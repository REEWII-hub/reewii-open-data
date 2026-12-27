# -*- coding: utf-8 -*-
"""把 differentiate_mirrors.py 的版本口径改成真值，并重建全部镜像目录。"""
import io
import re

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts\differentiate_mirrors.py"
t = io.open(P, encoding="utf-8", newline="").read()
o = t

PAIRS = [
    ('TODAY = "2026-12-18"', 'TODAY = "2026-12-25"'),
    ("Release 2.2.0, 275 rows, CC BY 4.0.", "Release 2.4.0, 287 rows, CC BY 4.0."),
    ("Data version 2.2.0, 422 columns, CC BY 4.0.", "Data version 2.4.0, 438 columns, CC BY 4.0."),
    ("just the directory, the 24 tables ", "just the directory, the 25 tables "),
    ("Snapshot taken at release 2.2.0, CC BY 4.0.", "Snapshot taken at release 2.4.0, CC BY 4.0."),
    ("275 rows, 422 columns, CC BY 4.0.", "287 rows, 438 columns, CC BY 4.0."),
    ("2.2.0", "2.4.0"),
    ("275 rows", "287 rows"),
    ("24 tables", "25 tables"),
    ("422 columns", "438 columns"),
    ("25290889", "25448057"),
]
n = 0
for a, b in PAIRS:
    c = t.count(a)
    if c and a != b:
        t = t.replace(a, b)
        n += c
if t != o:
    io.open(P, "w", encoding="utf-8", newline="").write(t)
print("differentiate_mirrors.py replacements:", n)
left = re.findall(r"2\.2\.0|275 rows|24 tables|422 columns|25290889", t)
print("residual:", left)
