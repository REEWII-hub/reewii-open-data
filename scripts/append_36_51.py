# -*- coding: utf-8 -*-
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- 36.51 -->"

BLOCK = r"""
<!-- 36.51 -->
## §36.51 商品级清理三件（标题脏前缀 / 错放商品 / 重复上架）

**A. 标题里的 `<Old SKU: …>` 前缀，全站扫净 6 条**

用 `products(query:"title:Old SKU")` 全店分页扫，命中 6 条（不止户外家具那 4 条），正则 `^\s*<\s*Old\s*SKU\s*:[^>]*>\s*` 剥掉前缀并压掉多余空格，`productUpdate` 写回、读回一致，6/6 成功：

| handle | 新标题 |
|---|---|
| `old-sku-fg201232aaa-…` | GO 3-pieces Outdoor Dining Table With 2 Benches |
| `old-sku-fg201216aae-…` | GO 5-pieces Outdoor Patio Wicker Bar Set, Furniture |
| `old-sku-n704g201246e-…` | GO 4-Piece Outdoor Furniture Sofa Set for 5 People |
| `old-sku-n704g201251a-…` | Luxury Patio Furniture Set with Removable Cushions |
| `old-sku-fv201207aae-…` | Wood Structure Outdoor Sofa Set |
| `old-sku-fv201207aak-…` | Wood Structure Outdoor Sofa Set |

**B. `bath-pillows` 里混进的 10 件非浴枕商品**

第一次尝试 `collectionRemoveProducts` 被拒：该集合是**智能集合**，规则只有一条 `TAG equals bath_textile_bathpillow`，智能集合不允许手工移除。改为治本——把错标商品的这个标签摘掉（`productUpdate` 传完整剩余标签数组，非破坏性，商品本身仍正常在售）：

| 商品 | 处置 |
|---|---|
| 自闭症儿童旋转椅 | 摘标签 |
| 保险箱 4 件（2.6 cu ft 双门 / 3.51 cu ft 防火 / 0.23 cu ft 指纹 / 0.27 cu ft 存款 / 双门投币式） | 摘标签 |
| 美发椅 2 件 + 纹身/美容床 1 件 + 美发地垫 1 件 | 摘标签 |

结果：带标签商品 58 → **48**（唯一），10 件全部摘除成功、0 报错，集合内已无错放商品。`productsCount` 因智能集合异步重算仍显示 58，稍后自会回落到 48。

**C. `bedroom-furniture-sets-full` 的 6 对重复上架**

复核发现不是"同标题同价"，而是**同标题、不同价、不同库存**（两套供应商货源），例如 Mercer Black 一对是 \$1,819.04 / 5 件 与 \$1,998.80 / 5 件。处置：保留低价一侧（对客户更有利，也让 listing 唯一），把高价副本改成 **DRAFT 草稿**而非删除——随时一条 `productUpdate(status:ACTIVE)` 可恢复。

| 套装 | 保留 | 下架为草稿 |
|---|---|---|
| Maxwell White Full 4-piece | \$1,548.77 | \$1,635.10 |
| Mercer Black Full 4-piece | \$1,819.04 | \$1,998.80 |
| Mercer White Full 4-piece | \$1,819.04 | \$1,998.80 |
| Halcyon White High Gloss Full 5-Piece | \$2,568.22 | \$2,672.24 |
| Wesley Grey Oak Full 4-piece | \$1,600.56 | \$1,611.15 |
| Zephyr White High Gloss Full 4-Piece | \$2,245.73 | \$2,408.48 |

集合内 42 个商品 / 36 个不同标题（6 条草稿仍在后台集合里，前台不可见）。回滚依据 `dist\bedroom_dedupe_applied.json`、`dist\product_cleanup_plan.json`、`dist\bath_pillow_tag_fix.json`。
"""

c = io.open(DOC, encoding="utf-8").read()
if MARK in c:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    c = io.open(DOC, encoding="utf-8").read()
    print("appended, len=%d, ctrl=%d" % (len(c), len([ch for ch in c if ord(ch) < 32 and ch not in "\n\r\t"])))
