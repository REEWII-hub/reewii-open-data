# -*- coding: utf-8 -*-
"""追加台账 §36.122：JSON-LD 口径体检（DataCatalog 24 vs 25、lighting 无 Dataset）。"""
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

### 36.122 结构化数据口径体检：正文说 25，JSON-LD 只有 24（2026-12-25 晚）
版本巡检管的是**正文**里的数字，管不到 JSON-LD。于是补了一次 `scripts/audit_dataset_schema.py`，
逐页解析 `application/ld+json`，查 Dataset / DataCatalog 的字段完整性与条目数。结果抓到两个真漏，
都属于「页面写 25、机器读到 24」这一类——正是让 AI 引擎答出旧数字的机制。

**漏 1：`/pages/open-data` 的 DataCatalog 只有 24 条**
`rw-catalog-schema.liquid` 的注释写明数据契约：`page.metafields.custom.catalog_json` = 一个完整
DataCatalog。这个 metafield 里 `dataset` 数组只有 24 个对象，缺 `lighting-placement`。
页面正文（由 docs 构建）写的是 25，两者矛盾。

**漏 2：`/pages/lighting-placement` 一个 metafield 都没有**
`rw-dataset-schema.liquid` 的逻辑是「页面带 `custom.dataset_json` 就输出，没有就什么都不输出」，
刻意不写 handle 白名单。第 25 张表是 v2.4.0 才加的，创建页面时只写了正文，**没有写 metafield**，
所以这张页在 Google Dataset Search 和任何读 JSON-LD 的引擎眼里根本不是一个数据集。
同样缺 `faq_json`，但这页正文没有可见问答区，不补 FAQPage（补了就是 schema 有、页面没有的作弊式 markup）。

**修法**（`scripts/fix_lighting_dataset_schema.py`，dry-run 默认，`--apply` 才写）
- 按兄弟页 `bar-stool-height` 的节点结构，为 lighting 生成完整 Dataset：`@id` 用 `#dataset` 锚点、
  `version 1.0.0`、`license CC BY 4.0`、`datePublished/dateModified 2026-12-20`、
  `variableMeasured` 覆盖 12 个实际列、`distribution` 4 条（GitHub CSV/JSON + Kaggle + HF）、
  `identifier` 与 `sameAs` 挂 concept DOI、`measurementTechnique` 说明「每行都带 publisher 与 URL，
  是 published_guidance 不是 ReeWii 实测」。
- `catalog_json` 追加第 25 条（结构与既有 24 条一致：@id/name/description/url/version/dateModified/
  license/isAccessibleForFree/creator/distribution），并补 `datePublished 2026-12-15`（原本没有）。
- 线上核对：`catalog_json` 25 条 / 25 个唯一 URL / datePublished + dateModified 齐；
  `dataset_json` 6 个必备字段齐、distribution 4 条。

**自己踩的一个坑（记下来）**
先跑 `fix_lighting_dataset_schema.py --apply` 修好了 25 条，接着为了补 `datePublished` 写了
`fix_catalog_datepublished.py`，它读的是**本地快照** `theme_snapshot/open-data__catalog_json.json`——
那份快照是修复前保存的 24 条版本。于是 `--apply` 把线上又覆盖回 24 条（只多了 datePublished）。
发现后立刻重跑 `fix_lighting_dataset_schema.py --apply` 才回到 25 条。
**教训：凡是要写回 Shopify metafield 的脚本，必须先 `metafields` 现读线上值再改，不能读本地快照。**
本地快照只用于阅读和 diff，绝不能当写回的输入。已把快照刷新为线上真值，并加了 `_verify_catalog_live.py`。

**巡检脚本加第 6 条断言**（`check_version_consistency.py`）
- `/pages/open-data`：DataCatalog 的 `dataset` 条目数必须等于真值表数，且必须有 `datePublished`；
- 25 个数据表页：每页必须有一个 Dataset 节点，且 name / description / license / datePublished /
  version / distribution 六个字段齐全。
- 为什么加：这两类漏在正文文本里看不见，前五条断言全 PASS 也抓不到。

复跑结果：28/28 PASS（含新断言），站外 9/10（kaggle 仍 FAIL，账号归属问题）。
脚本已推到 GitHub：`scripts/check_version_consistency.py`、`scripts/audit_dataset_schema.py`（commit `471dcb5`）。
`fix_lighting_dataset_schema.py` 依赖本机 `_shop_api.py`，未入库，只留在构建工作区。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT)
print("appended", len(TEXT))
