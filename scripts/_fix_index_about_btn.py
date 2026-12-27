# -*- utf-8 -*-
"""把首页模板里指向 about-us 的按钮改成 about（去掉一次 301）。"""
import io

P = "theme_snapshot/pdp/templates__index.json"
s = io.open(P, encoding="utf-8", newline="").read()
old = "shopify://pages/about-us"
new = "shopify://pages/about"
n = s.count(old)
print("命中", n)
if n:
    s = s.replace(old, new)
    io.open(P, "w", encoding="utf-8", newline="").write(s)
    print("已改，剩余 about-us 命中:", io.open(P, encoding="utf-8", newline="").read().count(old))
