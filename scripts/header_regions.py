# -*- coding: utf-8 -*-
"""Is the mega menu rendered twice (desktop + mobile drawer)? Measure each region."""
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=6", headers=UA), timeout=120).read().decode("utf-8", "replace")
i0, i1 = h.find("</head>") + 7, h.find("</header") + 9
hd = h[i0:i1]

# candidate drawer markers
for marker in ("drawer-menu", "mobile-mega", "tabbed-mega-menu-list", "product-menu-list",
               "mega-menu-list", "menu-drawer", "x-header-menu", "header-menu"):
    print("%-24s %3d occurrences" % (marker, hd.count(marker)))

# split header by known drawer wrapper
idx = [m.start() for m in re.finditer(r'class="[^"]*(?:drawer|mobile)[^"]*menu[^"]*"', hd)]
print("\ndrawer-ish class starts:", idx[:6])

# anchors per top-level container: use '<nav' boundaries
navs = [m.start() for m in re.finditer(r"<nav\b", hd)] + [len(hd)]
for a, b in zip(navs, navs[1:]):
    seg = hd[a:b]
    print("  nav block %7d chars, %4d anchors, %s" % (len(seg), len(re.findall(r"<a\b", seg)),
          (re.search(r'class="([^"]{0,60})"', seg) or [None, "-"])[1]))
