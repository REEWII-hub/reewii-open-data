# -*- utf-8 -*-
import io, re
x = io.open(r"dist\scd.html", encoding="utf-8", errors="ignore").read()
i = x.find('"@type": "FAQPage", "mainEntity": [{"@type": "Question"')
print("idx", i)
print(x[i - 800:i + 900])
