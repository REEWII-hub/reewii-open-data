# -*- coding: utf-8 -*-
"""Where do the 659 collection links live: level-2 items or level-3 lists?"""
import io, re
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_live.html",
            encoding="utf-8").read()
head = re.search(r"<header.*?</header>", h, re.S).group(0)
print("header anchors:", len(re.findall(r"<a\s", head)))
print("last-level-menu <ul>:", head.count("last-level-menu"))
ll = re.findall(r'<ul[^>]*class="[^"]*last-level-menu[^"]*"[^>]*>(.*?)</ul>', head, re.S)
print("parsed last-level lists:", len(ll))
print("anchors inside them:", sum(len(re.findall(r"<a\s", x)) for x in ll))
print("max anchors in one list:", max((len(re.findall(r"<a\s", x)) for x in ll), default=0))
sizes = sorted((len(re.findall(r"<a\s", x)) for x in ll), reverse=True)[:10]
print("top list sizes:", sizes)
print("menu-item-image renders:", head.count("menu-item-image"))
print("collection images (img tags) in header:", len(re.findall(r"<img", head)))
# level-2 item count
print("level-2 li guesses:", head.count('class="mega-menu__item relative h-full w-full"'),
      head.count('mega-menu__item flex w-full h-full gap-2.5 flex-col'))
# how many panels (top-level menus)
print("panels (mega-menu__panel / drawer sub-panel):", head.count("mega-menu__panel"), head.count("drawer-menu__sub-panel"))
