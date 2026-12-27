# -*- coding: utf-8 -*-
import io, re
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_live.html",
            encoding="utf-8").read()
head = re.search(r"<header.*?</header>", h, re.S).group(0)
i = head.find("mega-menu__item flex w-full h-full gap-2.5 flex-col")
seg = head[i:i + 4000]
seg = re.sub(r'srcset="[^"]*"', 'srcset="…"', seg)
seg = re.sub(r"\s+", " ", seg)
print(seg[:4000])
