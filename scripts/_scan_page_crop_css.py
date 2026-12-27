# -*- coding: utf-8 -*-
"""在商品页 HTML 里找：所有 section id、描述区的 img、object-fit/aspect-ratio 之类裁切样式。"""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "theme_snapshot", "prod_page.html")
html = io.open(P, encoding="utf-8").read()

print("=== section ids ===")
for m in re.findall(r'id="shopify-section-[^"]+"', html):
    print("  ", m)

print("\n=== object-fit / aspect-ratio / overflow in inline styles ===")
for m in re.finditer(r'(object-fit\s*:\s*[a-z]+|aspect-ratio\s*:\s*[^;"}]+|overflow\s*:\s*hidden)', html):
    s = html[max(0, m.start() - 160):m.end() + 80].replace("\n", " ")
    print("  @%d  ...%s..." % (m.start(), s[-240:]))
