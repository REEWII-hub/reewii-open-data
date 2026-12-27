# -*- coding: utf-8 -*-
"""Which inline SVGs dominate the collection page, and how much would dedup save?"""
import io, re, hashlib, collections

h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\coll_live.html",
            encoding="utf-8").read()
svgs = re.findall(r"<svg.*?</svg>", h, re.S)
print("svgs:", len(svgs), "total chars", sum(len(s) for s in svgs))
sig = collections.Counter()
size = {}
for s in svgs:
    key = hashlib.md5(re.sub(r"\s+", " ", re.sub(r'class="[^"]*"', "", s)).strip().encode()).hexdigest()
    sig[key] += 1
    size[key] = len(s)
print("\ntop repeated shapes:")
for k, n in sig.most_common(8):
    print("  x%-4d %6d chars each, wasted %7d  :: %s" % (
        n, size[k], size[k] * (n - 1), re.sub(r"\s+", " ", svgs[0][:0]) or ""))
# show a sample of the most repeated
top = sig.most_common(1)[0][0]
for s in svgs:
    key = hashlib.md5(re.sub(r"\s+", " ", re.sub(r'class="[^"]*"', "", s)).strip().encode()).hexdigest()
    if key == top:
        print("\nsample of most repeated:\n", re.sub(r"\s+", " ", s)[:600])
        break
print("\ntotal possible saving if each unique shape rendered once:",
      sum(size[k] * (n - 1) for k, n in sig.items()))
print("unique shapes:", len(sig))
