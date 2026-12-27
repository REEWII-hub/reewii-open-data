# -*- coding: utf-8 -*-
"""Append §36.38 (homepage weight + duplicate merges) to the ledger and master list."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.38 首页减重 + 3 组跨风格重复集合合并（2026-12-20 凌晨）

### 一、首页体重：2,406 KB → 2,207 KB

用浏览器里跑 JS 直接量（`document.documentElement.outerHTML.length` + `document.links.length`），不依赖外部测速工具：

| 指标 | 改前 | 改后 |
|---|---|---|
| HTML 体积 | 2,406 KB | **2,207 KB**（-199 KB / -8.3%） |
| 内链数 | 755 | 743 |

体积解剖（改后，按区块 outerHTML）：

| 区块 | 体积 | 内容 |
|---|---|---|
| `header` | 735 KB | 512 个 `<li>`、562 条链接、80 张图标（图标合计仅 70 KB）——巨型菜单全量渲染 |
| `featcol_6va5Te`（Mattresses Best Sellers） | 241 KB | 6 张卡 / 12 条商品链接；内部 80 个内联 SVG 占 83 KB |
| `promotional_collections`（New Arrivals） | 229 KB（原 429 KB） | 5 个集合 × 6 列，行数 2 → 1，商品卡 60 → 30 |
| `featured_collections_hKFfTF`（Exclusive Offers） | 208 KB | 6 张卡 |

**改了什么**：`templates/index.json` 里 `promotional_collections_yuKzog` 的 `desktop_number_of_rows` 由 2 改为 1，PUT 200，线上实测生效（New Arrivals 变为单行，5 个集合 tab 与商品卡均正常）。

**没动 header 的理由**：735 KB 全是菜单结构本身（用户已锁定主菜单，不再新增顶级项，但结构不能删），每删一个 `<li>` 就是删菜单项；真正的下一步是主题级改造——把 80 个内联 SVG 图标换成 sprite（单个区块就能省 80 KB 级），这属于动公共 snippet、影响全站，需要单独排期验证，不在本轮盲改。

### 二、3 组跨风格重复集合：保留 → 301 → 删除

原 7 组「商品集完全相同」里，剩下的 4 组本轮处理了 3 组；`glam-dining` / `traditional-dining` 在 API 里已不存在（此前已处理），无需再动。

| 被合并（删） | 保留 | 商品数 | 选择依据 |
|---|---|---|---|
| `glam-storage-cabinets` | `traditional-cabinets` | 15 | 入链 0 vs 1 |
| `glam-bookcases` | `traditional-bookcases` | 8 | 入链 1 vs 3 |
| `traditional-chair` | `rustic-chairs` | 9 | 入链 0 vs 1 |

- 三个 handle 都**不在任何菜单里**（菜单引用集合共 249 个，逐个核对过），`templates/*.json` + `config/settings_data.json` + `sections/page-*.liquid` 共 112 个资产扫描 **0 处硬编码引用**，所以可以直接合并。
- 顺序：先 REST `POST /redirects.json`（三条均 201），确认建好再 `collectionDelete`（三条均返回 deletedCollectionId，`userErrors` 为空）。
- 互链重建：`dist/collections.json` 原来缓存了 1,011 个集合（含已删的），直接重算会把死链写回 metafield。必须**先刷新集合清单**（现 1,008 个）再 `build_related_graph.py --apply`，重写 **968 个** metafield、0 报错，图里已无任何被删 handle。
- 校验：11 条集合 301 分页扫 44 页**全部命中**；店面实测 `/collections/glam-bookcases` 落到 `Traditional Bookcases`；保留页 `traditional-bookcases` 的相关链接块 8 条全部有效（Traditional、Boho Bookcases、Traditional Living Room Furniture、Living Room、Traditional Home Office、Traditional Desks、Traditional Small Space、Traditional Bed Frames）。

### 三、互链覆盖分布（本轮重建后）

8 条 655 个、7 条 16、6 条 53、5 条 74、4 条 28、3 条 53、2 条 50、1 条 39、0 条 40（0 商品集合走 Liquid 兜底核心类目）。
"""

MASTER_SEC = """
### 0.12 首页减重与跨风格重复集合收口（2026-12-20 凌晨）

- 首页 HTML 2,406 KB → **2,207 KB**（内链 755 → 743）：`promotional_collections` 行数 2→1，商品卡 60→30。体积大头仍是 header 735 KB（512 个菜单节点全量渲染），下一步是图标 sprite 化，属主题级改造。
- 合并 3 组跨风格重复集合（均不在菜单、模板 0 引用）：`glam-storage-cabinets`→`traditional-cabinets`、`glam-bookcases`→`traditional-bookcases`、`traditional-chair`→`rustic-chairs`，先 301 后删除，全部 201 / 无 userErrors。
- 集合总数 1,008；互链 metafield 重写 968 个、0 报错，图内已无死链；11 条集合 301 分页核对 11/11 命中。
"""


def append(path, sec, marker):
    txt = io.open(path, encoding="utf-8").read()
    if marker in txt:
        print(os.path.basename(path), "already has", marker)
        return
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(txt + sec)
    print(os.path.basename(path), "->", os.path.getsize(path), "bytes")


append(LEDGER, LEDGER_SEC, "## 36.38")
append(MASTER, MASTER_SEC, "### 0.12 首页减重")
