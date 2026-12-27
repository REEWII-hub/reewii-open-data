# -*- coding: utf-8 -*-
"""追加台账 §36.120：外站旧口径清洗与七站重部署（2026-12-25）。"""
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.120 外站旧口径清洗：把 24/275/v2.2.0 从所有副本里拔掉（2026-12-25）

### 36.120.1 为什么要做这件事
四引擎复测里 Gemini 答「24 datasets, 275 rows, v2.2.0，数据也放在 Harvard Dataverse」。主站 `/pages/open-data` 当天已是 25/287/v2.4.0，说明它读的不是主站，而是某个外站旧副本。AI 引擎引用的是「它上次抓到的那个副本」，所以只要有一份副本还写着旧数，GEO 就会被拖回旧口径。§36.119 的巡检只看 reewii.com 的 28 页，管不到外站——这是巡检的盲区，本轮补上。

### 36.120.2 扫描结果（`scripts/scan_offsite_version.py`，15 个副本）
| 副本 | 命中 |
| --- | --- |
| Kaggle 数据集卡 | `data v2.2.0 (catalogue release v2.3.0) · 275 rows across 24 tables`，正文 3 处 `24 tables`、3 处 `275 rows`、`25290889`；subtitle 也写 275/24 |
| gh-pages 镜像 | 正文「24 tables 275 rows」「Release 2.2.0, 275 rows」 |
| readthedocs | 首页「24 CSV tables, 275 rows, 422 columns」+ 旧版本 DOI |
| GitHub 仓库 docs/ 根页 | og:description、表清单「All 24 tables」、stats 条 `<b>275</b>rows`、Zenodo 版本 DOI |
| HF 数据集卡 | frontmatter `version: 2.2.0`、标题「24 US … datasets」、首段「275 rows across 24 tables」、configs 只有 24 个（缺 lighting-placement） |
| HF Space / netlify / vercel / cfpages / neocities / render | 同上（均由 docs/index.html 派生） |
| Zenodo | 已是 25/287/v2.4.0，无需改 |

真值：**25 表 / 287 行 / 438 列 / v2.4.0 / 版本 DOI 10.5281/zenodo.25448057**（`scripts/count_truth.py` 从 25 个 CSV 逐表统计）。

### 36.120.3 改了什么
1. **GitHub 仓库**：14 个文件批量换口径（docs/、gitbooks、mkdocs、CITATION.cff、packages、dist/kaggle、dist/huggingface、hf/live-README）；随后补三处漏网：
   - `docs/index.html` 的 `<li><b>275</b>rows</li>` stats 条（纯文本替换规则抓不到，因为它被标签切成 `275`+`rows`）；
   - 表清单从 24 个 `<li>` 补到 25 个，把 `lighting-placement`（12 行）列进去——页头写「All 25 tables」而清单只有 24 条，本身就是打脸；
   - `docs/llms.txt` 与 cite 链接里的 `zenodo.25290889`。
   提交：`3fdf935`（14 文件）→ `8240066`（收尾清理）→ `6b47fe3`（补第 25 表）→ `8fdd33e`（stats 行数）。
2. **HF 数据集卡**：补第 25 个 config（`lighting-placement`）、`version: 2.4.0`、标题与首段改 25/287。commit `e66db04`。
3. **七个镜像站重建**：`differentiate_mirrors.py` 里的 edition note 硬编码 `Release 2.2.0, 275 rows`、`24 tables`（其中 cfpages 那句被字符串折行切成 `the 24 " + "tables`，单行替换抓不到），改完后从 `docs/index.html` 全量重生成，7 站每站 25 个表锚点 + lighting 行。
4. **重新部署**：ghpages（push 自动）、netlify、vercel、neocities、hf space、cfpages（`wrangler pages deploy`，28 个文件已存在只传 2 个）。

### 36.120.4 线上复验（直连，带 cache-bust）
| 站点 | 25 tables | 287 rows | lighting | 旧值 | 结论 |
| --- | --- | --- | --- | --- | --- |
| reewii-hub.github.io | 3 | 2 | 1 | 0 | PASS |
| netlify | 4 | 3 | 1 | 0 | PASS |
| vercel | 3 | 3 | 1 | 0 | PASS |
| pages.dev (cfpages) | 4 | 2 | 1 | 0 | PASS |
| neocities | 4 | 2 | 1 | 0 | PASS |
| HF Space | 3 | 2 | 1 | 0 | PASS |
| HF 数据集卡 | configs=25 | v2.4.0 | — | 0 | PASS |

### 36.120.5 三处本机拿不到权限、留给人工的
- **Kaggle 数据集卡**（最可能被 Gemini 读到的副本）：数据集属 `REEWIIshop`，本机 `~/.kaggle/kaggle.json` 是 `reewii` 账号，`UpdateDatasetMetadata` 回 **403 Forbidden**；浏览器里 Kaggle 登录的也是 `reewii`。改这张卡片需要 REEWIIshop 的 API token，或以该账号登录后台。
- **readthedocs**：最后一次构建停在 2026-12-18，说明 GitHub webhook 没生效；`app.readthedocs.org` 打开是「Add project」页，本机未登录该 RTD 账号，无法点 Build。mkdocs 源文件已改好（`mkdocs/*.md` 版本 DOI 全换 25448057），只等一次重建。
- **render**（reewii-open-data.onrender.com）：仓库里没有 render.yaml、没有 deploy hook、没有 API token，`deploy_variants.py` 也不支持 render，线上仍 24/275。

### 36.120.6 踩坑记录
- **rebase 的 `--theirs` 是「我的提交」，不是远端**：解冲突时 `git checkout --theirs` 取到的是被 replay 的那个 commit，正好是本轮改好的版本，replaced=0 residual=0 是正确的，不是失败信号。
- **两套工作副本**：`reewii-open-data`（构建工作区，镜像生成脚本读它的 `docs/index.html`）与 `_tmp_gh_repo`（推送用干净克隆）曾是两份不同内容，只改推送克隆时镜像仍按旧源码生成。`scripts/_sync_build_workspace.py` 统一把 66 个活体文档从推送克隆覆盖回工作区。
- **文本替换的三类漏网**：标签切断的数字（`<b>275</b>rows`）、字符串折行拼接（`the 24 " + "tables`）、以及只改计数不改清单条数（写 25 却说 24 张表）。收尾必须逐站打印「旧值计数 + 表锚点数」两个指标，只看字符串替换数会漏。
- **CRLF 保留**（沿用上轮教训）：读写都带 `newline=""`，否则 `docs/README.md` 整文件换行符被改，diff 从 2 行涨到 34 行。

### 36.120.7 给巡检脚本的下一版建议
`check_version_consistency.py` 目前只覆盖 reewii.com。建议加 `--offsite` 开关：把 ghpages / netlify / vercel / cfpages / neocities / hf / kaggle / readthedocs / render 九个 URL 纳入同一套五条断言，旧值命中即 FAIL。否则「主站对了、副本还错」会一直靠人肉发现。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT)
print("appended", len(TEXT), "chars")
