# -*- coding: utf-8 -*-
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
LP = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
txt = io.open(LP, encoding="utf-8").read()
if "<!-- §36.82 -->" in txt:
    print("already")
    raise SystemExit
body = r"""

<!-- §36.82 -->

## §36.82 v2.4.0 落地：25 张表 / 287 行，DOI、仓库、站点、7 个镜像、HF、Kaggle 全链路对齐

**一、Zenodo v2.4.0 已发布（堵塞点已修）**

- 记录 `25448057`，版本 DOI `10.5281/zenodo.25448057`，concept `10.5281/zenodo.25243603`，`version=2.4.0`、`publication_date=2026-12-20`，1 个文件 `reewii-open-data-v2.4.0.zip`（80,433 B），描述表数解析 25 行。
- 两个卡点：① `DELETE` 成功但响应体为空，脚本仍 `json.loads` → `JSONDecodeError`；改为空体直接返回。② 本机解析 zenodo.org 时好时坏（node `ENOENT`、python `11004`），统一走 `http://127.0.0.1:7890`。
- 踩坑记录：`record.links.latest_draft` 会指回已发布的记录本身（`state=done`），拿它做 draft id 会对已发布记录发 DELETE 并吃 403。**必须显式传 draft id**（`ZENODO_DRAFT_ID`）。

**二、GitHub 数据仓库**

- 提交 `61795bb`（数据）+ `2151b21`（镜像），tag `v2.4.0`。
- 新增 `data/lighting-placement.csv`（200，3,477 B）与 `.json`（200，9,956 B，12 行 × 16 字段，`data` 数组 + `source_types`）。
- `datasets.json` 25 条；README 全部数字改 25 表 / 287 行、版本 DOI 换 25448057；`CITATION.cff` 版本 2.4.0、日期 2026-12-20、摘要加照明。
- `docs/`（ghpages）与 `render-site/`（render）各 25 个 CSV。

**三、站内口径全量对齐（此前最危险的一处）**

| 位置 | 处理 |
| --- | --- |
| 53 条集合 `custom.answer_note` | v2.2.0 → v2.4.0 |
| 31 个页面正文 | 「v2.2.0 / 24 tables / 275 rows / 24 datasets」→ v2.4.0 / 25 / 287 |
| `/pages/open-data` | 25 张数据卡（新增 `ds-lighting-placement`）、统计条 25/287、引用块换 25448057 |
| `/pages/open-data-changelog` | 追加 2.4.0 行，历史行不动；「Three versions」段落改写 |
| `/pages/lighting-placement` | 删「不属于 DOI 存款」，改为 CC BY 4.0 + 概念 DOI 引用 |
| 5 个照明块 note | 换回 DOI 口径：`lighting-placement.csv (12 rows …, v2.4.0, concept DOI 10.5281/zenodo.25243603)` |

**四、`/llms.txt` 的真正来源被找到了**

线上 `/llms.txt` 响应头 `pageType=llms_txt`，内容等于主题文件 `templates/agents.md.liquid`（不是 `templates/llms.txt.liquid`，也没有 redirect 或 page 承载）。改这个模板即改 llms.txt：

- 版本表补 `| v2.4.0 | 2026-12-20 | 25 | 287 | … 25448057 …|`；
- 「Today」句、Cite as、数据集计数全部换 v2.4.0；
- 数据集清单加第 25 条照明（含 CSV raw 链接），Catalog 顺延为 26；
- 线上复取：21,702 字符，`2.4.0` ×12、`25448057` ×3、`lighting-placement` ×3；残留 6 处 `2.2.0` 均为历史版本行，属正确。

**五、7 个镜像站全部上线并逐站核验**

| 站点 | 部署回执 | 线上核验 |
| --- | --- | --- |
| GitHub Pages | `docs/` 25 CSV，push `2151b21` | 25 tables 命中 3、287 命中 1、CSV 200 / 3,477 B |
| Netlify | deploy `6b27ec43…` ready | 3 / 1 / 200（3,490 B） |
| HF Space | commit `b8f9d49b` | 3 / 1 / 200 |
| Render | 仓库 `render-site/` 自动部署 | 3 / 1 / 200 |
| Cloudflare Pages | `f3735f0b.reewii-open-data.pages.dev` | 3 / 1 / 200 |
| Neocities | 4 files uploaded, 26 up to date | 3 / 1 / 200 |
| Vercel | `dpl_EA3iHJGJpeP8oqhMW3w3nALwbX5L` READY | 3 / 1 / 200 |

统一改法：`dist/mirrors/<host>/index.html` 里 `<li><b>24</b>tables</li>` → 25、`275` → 287、`All 24 tables` → `All 25 tables`、og/JSON-LD 描述、页脚 Zenodo 链接换 25448057，`const DATA` 数组插入 `{"key":"lighting-placement", … "rows":12}`，`.tables` 列表补一条 `lighting-placement`，`data/lighting-placement.csv` 写进每个 `data/`，sitemap `lastmod` 改 2026-12-20。`llms.txt` 由 `scripts/add_llms_txt.py` 重生成（DATASETS 与 DOC 各加一条，版本 DOI 换 25448057）。

**六、HF 数据集与 Kaggle**

- HF `reewii/reewii-open-data`（dataset）：commit `9aa0da55`，`data/` 25 个 CSV，含 `lighting-placement.csv`。
- Kaggle `reewii/reewii-open-data`：`datasets version` 上传完成，status = `ready`；metadata 里 subtitle / 表格清单均已含「Lighting Placement | 12」。

**七、唯一未完成项**

AEO 基线表 `reewii-aeo-baseline-log.csv` 的 Grok 41–50 十行仍未写入：`lark-cli sheets` 对该 canvas token 连续三次 504（`+csv-get`、`+workbook-info`、带 sheet-id 的 `+csv-get`）。按表格技能规则，canvas 打开期间不得改用 Python 改盘上文件，故保持待写；payload 已备 `dist/grok_e_group_put.json`，通道恢复即一条命令落库。

**八、下一步**

1. 12-22 品牌实体 47 题复测（本轮 GEO 关键观测点，未开始）。
2. 49/50 收录攻坚：站内入口 13 处已满，等抓取周期。
3. 答案块第四批：剩余 8 张未被引用的表（nightstand / dresser / crib / laundry / doorway-stair / closet-aisle / coffee-table / clearance 总表）按 AI 流量补到集合页。
"""
io.open(LP, "a", encoding="utf-8").write(body)
print("ledger %d -> %d" % (len(txt), len(io.open(LP, encoding="utf-8").read())))
