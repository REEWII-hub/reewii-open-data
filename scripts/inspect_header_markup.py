# -*- coding: utf-8 -*-
"""Inspect the header menu markup: depth, duplication, per-panel link counts."""
import io, re
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_live.html",
            encoding="utf-8").read()
head = re.search(r"<header.*?</header>", h, re.S).group(0)
print("header chars", len(head))
print("nav tags:", head.count("<nav"), "| <ul:", head.count("<ul"), "| <li:", head.count("<li"))
print("'mega-menu' occurrences:", head.count("mega-menu"))
print("'drawer' occurrences:", head.count("drawer"))
print("template x-if:", head.count("x-if"))
# anchors and their href samples
hrefs = re.findall(r'<a[^>]+href="([^"]+)"', head)
print("anchors:", len(hrefs), "| unique:", len(set(hrefs)))
from collections import Counter
print("top href patterns:", Counter([h.split("/")[1] if h.startswith("/") else h[:24] for h in hrefs]).most_common(8))
# find one panel and print first 1500 chars
i = head.find("drawer-menu__sub-panel")
print("\n--- panel sample ---")
print(head[i - 400:i + 2200])
