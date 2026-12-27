# -*- coding: utf-8 -*-
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
t = io.open(LEDGER, encoding="utf-8").read()

reps = []

reps.append((
"""解法：Site structure → 选中 `Imported content` 节点 → 右侧面板改 Title 为 `Open Data`、Slug 改为 `open-data` → 点 **Undraft**（确认弹窗点 Confirm，提示「This section will be visible on your published site right away」）→ Save（提示 "Section updated"）。""",
"""解法：Site structure → 选中 `Imported content` 节点 → 右侧面板改 Title 为 `Open Data`、Slug 改为 `open-data` → 点 **Undraft**（确认弹窗点 Confirm，提示「This section will be visible on your published site right away」）→ Save（提示 "Section updated"）。

接着再点该 section 的 **Set as home**（确认弹窗原文：Visitors will view this section when they navigate to your site from a search engine or when they type the root URL），把数据镜像设为站点首页，替掉原来那个空的默认 Page。副作用很重要：设 home 之后**页面 URL 从 `/reewii-docs/open-data/<slug>` 变成根路径 `/reewii-docs/<slug>`**，旧 `/open-data` 前缀 307 跳到站根。"""))

reps.append((
"""- 首页 `https://reewii.gitbook.io/reewii-docs/open-data` → 200
- 24 个数据页（根即 bookshelf-depth-sizes，另有 bar-stool-height、bathroom-vanity-clearance、bedroom-circulation、closet-aisle、closet-depth-sizes、coffee-table-sizes、crib-clearance、curtain-rod-length、desk-chair-clearance、dining-chair-pullout、dining-table-sizes、doorway-stair-clearance、dresser-clearance、furniture-clearance-dimensions、kitchen-island-aisle-width、laundry-clearance、mattress-sizes、nightstand-height、rug-sizes、sideboard-depth、sofa-sizes、tv-size-viewing-distance、wall-art-hanging-height）全部 **200**。""",
"""- 站点根 `https://reewii.gitbook.io/reewii-docs` → 200，渲染的就是 Open Data 首页（bookshelf depth sizes），标题 `bookshelf depth sizes | ReeWii Docs`
- 24 个数据页（根即 bookshelf-depth-sizes，另有 bar-stool-height、bathroom-vanity-clearance、bedroom-circulation、closet-aisle、closet-depth-sizes、coffee-table-sizes、crib-clearance、curtain-rod-length、desk-chair-clearance、dining-chair-pullout、dining-table-sizes、doorway-stair-clearance、dresser-clearance、furniture-clearance-dimensions、kitchen-island-aisle-width、laundry-clearance、mattress-sizes、nightstand-height、rug-sizes、sideboard-depth、sofa-sizes、tv-size-viewing-distance、wall-art-hanging-height）全部 **200**
- sitemap-pages.xml 已从 1 条 loc 扩到 **26 条**（24 数据页 + readme + summary）"""))

reps.append((
"""- sitemap-pages.xml 当时仍只列站点根页 1 条（section 刚 undraft，索引未刷新）。""",
"""- 索引延迟：section 刚 undraft 时 sitemap 仍只列 1 条 loc，约 20 分钟后刷新为 26 条。判断是否已收录要看 sitemap，不要只看页面 200。"""))

reps.append((
"""执行 `shopify_sameas_add_netlify.py "https://reewii.gitbook.io/reewii-docs/open-data"`，put 200，30 秒后线上 Organization `sameAs` 由 **22 条 → 23 条**，末条即 GitBook 路径（带真实路径，未触发 `rw-org-sameas.liquid` 的根域白名单过滤，无需再改白名单）。""",
"""先执行 `shopify_sameas_add_netlify.py "https://reewii.gitbook.io/reewii-docs/open-data"`，put 200，30 秒后线上 Organization `sameAs` 由 **22 条 → 23 条**（带真实路径，未触发 `rw-org-sameas.liquid` 的根域白名单过滤，无需再改白名单）。

设 home 后旧前缀变 307，遂用 `scripts/fix_gitbook_sameas_url.py` 把该条替换为最终地址 `https://reewii.gitbook.io/reewii-docs`（备份 `dist/shopify-backup/header.liquid.bak3`，put 200）。复检：**23 条**，末条为 `https://reewii.gitbook.io/reewii-docs`。注意根域不能带尾斜杠，否则会被「最后一段为空」的规则静默丢弃（同 RTD 那次）。"""))

reps.append((
"""| GitBook 站点根 | https://reewii.gitbook.io/reewii-docs/ | 已发布（默认 section 仍为空 Page） |
| GitBook 数据镜像 | https://reewii.gitbook.io/reewii-docs/open-data | 200，24 页 dofollow |""",
"""| GitBook 站点根 | https://reewii.gitbook.io/reewii-docs | 200，即 Open Data 首页（已设为 home） |
| GitBook 数据镜像 | 同上，24 个 `<slug>` 子页 | 24 页全 200，各 1 条 dofollow |"""))

for old, new in reps:
    if old in t:
        t = t.replace(old, new, 1)
        print("patched:", old[:40].replace("\n", " "))
    else:
        print("MISS:", old[:60].replace("\n", " "))

io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(t)
print("new size:", os.path.getsize(LEDGER))
