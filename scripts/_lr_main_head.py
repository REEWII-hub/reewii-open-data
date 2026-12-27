# -*- utf-8 -*-
"""Print the live HTML right after <main id="MainContent"> to see what layout emitted."""
import io, re

t = io.open("dist/lr2.html", encoding="utf-8").read()
i = t.find('id="MainContent"')
print("index", i)
snippet = re.sub(r"\s+", " ", t[i:i + 1500])
print(snippet)
