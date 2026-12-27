# -*- coding: utf-8 -*-
import io, re, hashlib, collections
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\coll_live.html",
            encoding="utf-8").read()
svgs = re.findall(r"<svg.*?</svg>", h, re.S)
sig = collections.Counter()
for s in svgs:
    key = hashlib.md5(re.sub(r"\s+", " ", re.sub(r'class="[^"]*"', "", s)).strip().encode()).hexdigest()
    sig[key] += 1
shown = set()
for s in svgs:
    key = hashlib.md5(re.sub(r"\s+", " ", re.sub(r'class="[^"]*"', "", s)).strip().encode()).hexdigest()
    n = sig[key]
    if n >= 55 and key not in shown:
        shown.add(key)
        print("=" * 70)
        print("x%d, %d chars" % (n, len(s)))
        print(re.sub(r"\s+", " ", s)[:900])
