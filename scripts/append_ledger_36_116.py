# -*- coding: utf-8 -*-
"""追加台账 §36.116：镜像站与外站去 Dataverse 全量重部署。"""
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.116 镜像站与外站去 Dataverse：全量重部署与线上复验（2026-12-22）

### 36.116.1 起因
§36.115 只清了主站 + GitHub 仓库。镜像站是各自独立的部署链路，仓库改了不会自动生效，因此需要逐个重传。

### 36.116.2 扫描基线（重部署前）
| 站点 | 首页 10.7910 | llms.txt 10.7910 | 状态 |
| --- | --- | --- | --- |
| reewii-hub.github.io | 0 | 0 | ok |
| reewii-open-data.onrender.com | 0 | 0 | ok |
| reewii-open-data-explorer.netlify.app | 3 | 1 | STALE |
| reewii-open-data.pages.dev | 4 | 1 | STALE |
| reewii-open-data.neocities.org | 3 | 1 | STALE |
| reewii-reewii-open-data-explorer.static.hf.space | 3 | 1 | STALE |
| reewii-data-reference.readthedocs.io | 0 | — | ok |
| reewii.gitbook.io/reewii-docs | 0 | — | ok |
| kaggle.com/datasets/reewiishop | 0 | — | ok |
| dev.to/reewii | 0 | — | ok |
| vercel / substack | 探测超时 | — | 需走代理 |
| weebly 403 / strikingly 451 | 平台锁 | — | 无法改 |

### 36.116.3 根因：内容源本身还带 DOI
镜像页由 `docs/index.html` 生成，该文件 3 处未清：
1. JSON-LD `"identifier":"10.7910/DVN/QESCI5"`；
2. JSON-LD `sameAs` 第一条；
3. 正文 `Same data on <a href="https://doi.org/10.7910/DVN/QESCI5">Harvard Dataverse</a>`。

另 `docs/llms.txt`、`render-site/llms.txt`、根 `llms.txt`、`docs/README.md`、`hf/reewii-open-data/README.md`、`hf/live-README.md`、`scripts/build_hf_space.py`（HF Space 的独立模板，4 处）同样残留。新增脚本 `purge_docs_index_dataverse.py`、`purge_source_dataverse_all.py` 按精确串替换、字节级写入。

### 36.116.4 顺带修的三处旧问题
- `differentiate_mirrors.py` 的 `CANON_OLD/OGURL_OLD` 仍指向 `reewii.com/pages/open-data`，而 `docs/index.html` 早已改成自指 ghpages → 脚本直接 `SystemExit`。改为 ghpages 自指。
- 各站 edition note 里「Same 24 tables, same 275 rows ... as the Harvard Dataverse deposit」「deposited under 10.7910/DVN/QESCI5」→ 改「25 tables / 287 rows ... as the Zenodo release」「Zenodo concept DOI 10.5281/zenodo.25243603」。
- `add_llms_txt.py` 的 `## Persistent identifiers` 里 Dataverse 行 → 改「copy withdrawn in December 2026 (content type not supported there) — not citable」。

### 36.116.5 重部署执行
| 平台 | 方式 | 结果 |
| --- | --- | --- |
| Netlify | `deploy_variants.py netlify` | RESULT netlify OK（deploy 6b2973fad9af5f4a8d1d7ed4） |
| Neocities | `deploy_variants.py neocities` | 200，1 file uploaded / 29 up to date |
| Vercel | `deploy_variants.py vercel` | READY，别名 reewii-open-data-explorer.vercel.app |
| Cloudflare Pages | `wrangler@3 pages deploy dist/mirrors/cfpages` | Deployment complete（d93136ed） |
| HF Space | `deploy_variants.py hf`（必须设 `HTTPS_PROXY=http://127.0.0.1:7890`，否则 WinError 10060） | commit 707e897 |
| HF 数据集卡 | `push_hf_card_readme.py` → `hf/live-README.md` 覆盖 README.md | commit beeb24e |
| GitHub Pages / Render | 直接 push 仓库（docs/、render-site/），平台自动构建 | push 67d17d0→c507c16 |

### 36.116.6 线上复验（全部直连、清空代理）
| 站点 | 首页 doi | llms.txt doi | 判定 |
| --- | --- | --- | --- |
| netlify | 0 | 0 | PASS |
| pages.dev | 0 | 0 | PASS |
| neocities | 0 | 0 | PASS |
| hf.space | 0 | 0 | PASS |
| vercel（走代理测） | 0 | 0 | PASS |
| github.io | 0 | 0 | PASS |
| onrender.com | 0 | 0 | PASS |
| HF 数据集卡 README | 1（仅「withdrawn…do not cite」句内字面） | — | PASS（刻意保留事实） |

各站首页与 llms.txt 均出现 `withdrawn=1`，即「撤回说明」句，而不是引用位。

### 36.116.7 未清（客观限制）
- **Kaggle 数据集卡**：线上正文实测 0 命中，无需动；若要重传需 Kaggle API 凭据，本机无。
- **weebly（403）/ strikingly（451）**：平台侧拒绝访问，本机无后台凭据，无法改。
- **dev.to / hashnode / substack / Wikidata Q142764745、Q142765459**：本机无对应 token；其中 dev.to 线上实测 0 命中，hashnode 与 substack 未做正文抓取。
- 如果后续要补：需用户提供对应平台登录态，或直接在浏览器里改。

### 36.116.8 仓库提交
`REEWII-hub/reewii-open-data`
- `67d17d0`（上一轮）Dataverse 撤下处置；
- `c507c16`（本节）drop withdrawn Harvard Dataverse DOI from mirrors and content sources —— 包含 docs/、render-site/、llms.txt、hf/、dist/hf-space/、4 个新增/修改脚本。
- 过程中踩坑：本地未跟踪的 `data/lighting-placement.csv` 阻塞 rebase → 暂移到 `dist/_stash_lighting-placement.csv.bak`；rebase 冲突按「哪一侧 10.7910 更少取哪侧」自动解（`scripts/_resolve_rebase_conflicts.py`），10 个文件全部取本提交侧。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(TEXT)
print("appended §36.116 | size:", os.path.getsize(LEDGER))
