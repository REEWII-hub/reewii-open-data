# -*- coding: utf-8 -*-
"""追加台账 §36.115：哈佛 Dataverse 存缴被撤 → 全站去引用。"""
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
SEC = "§36.115"
txt = io.open(LEDGER, encoding="utf-8").read()
if SEC in txt:
    print("exists, skip")
    raise SystemExit(0)

block = u"""
## §36.115 哈佛 Dataverse 存缴被撤 → 全站去引用（2026-12-22）

### 事件

2026-12-21 22:59（美东）Dataverse Support（Sonia Barbosa，Associate Director）回工单 **#436812**：

> Hello, this content is not supported in this repository and will be removed.

即 `doi:10.7910/DVN/QESCI5`（v2.2.0，24 表 275 行）**不再是被支持的存缴**，会被撤下。此前 12-17 起该数据集 `canEditDataset=false`、写入 403，原因至此闭环：不是权限问题，是内容类型不被接受（商店口径的家具尺寸数据集，按科研数据仓库存缴规则不属于支持范围）。

### 处置原则

1. 该 DOI 一旦撤下就是死链，任何 `sameAs` / citation 列表留着都会拖累品牌实体的可验证性 → **全站与仓库去引用**。
2. 不删「曾经存在过」这个事实，改为一句明确的撤回说明（避免第三方引用我们时无据可查）。
3. 唯一可引用口径收敛到 **Zenodo concept DOI `10.5281/zenodo.25243603`**（永远指向最新版，当前 v2.4.0，25 表 287 行），版本 DOI `10.5281/zenodo.25448057`。

### 已改（全部线上核验）

| 位置 | 改法 | 结果 |
| --- | --- | --- |
| 主题 `snippets/rw-sameas-sources.liquid` | 从 sameAs 清单删掉 Dataverse URL | 全站 JSON-LD `dataverse.harvard.edu` 命中 3 → **0** |
| `templates/agents.md.liquid`（同时供给 `/llms.txt`） | 「Other permanent handles」删 Dataverse + 增加撤回说明 | `/llms.txt`、`/agents.md` 各剩 1 处 `10.7910`（撤回说明本身） |
| `/pages/open-data` | 「deposited at Harvard Dataverse」整句改为 Zenodo concept DOI + 撤回说明 | body 55,248 → 55,302 字符 |
| `/pages/cite-reewii-open-data` | 表格 Dataverse 行改为 `withdrawn`；「Which one to cite」删「or Dataverse」 | 19,690 → 19,810 字符 |
| `/pages/open-data-changelog` | 表格行改 `withdrawn`；v2.2.0 行注明副本后撤；收尾句改口径 | 8,058 → 8,095 字符 |
| GitHub `REEWII-hub/reewii-open-data` | 10 个文件（`llms.txt`、`docs/*`、`hf/*`、`render-site/*`、`dist/hf-space/*`）去 DOI；JSON-LD `identifier` 改指 `10.5281/zenodo.25448057`，`sameAs` 删两条死链 | commit **67d17d0**（20+/22−），已 push 到 `main` |

线上复查（清空代理直连）：首页 `10.7910/QESCI5/dataverse.harvard.edu` 全部 **0**；`/pages/open-data`、`/pages/about`、`/pages/faq`、`/pages/size-guide`、`/pages/buying-guide`、`/pages/llms-txt`、`/pages/data-sharing-opt-out` 全部 **0**；`cite` 与 `changelog` 各剩 1 处，均为「withdrawn」说明里的 DOI 字面。

### 顺手补上的 GEO 缺口（原以为被 Cloudflare 卡住，实际不是）

`/llms.txt` 的响应头是 `pageType: llms_txt`、`powered-by: Shopify`、`theme: 192958988582` —— 它**就是主题模板 `templates/agents.md.liquid` 的另一种渲染**（两 URL 内容逐字节相同），不是 Cloudflare 托管。所以此前记的「llms.txt 改动需 Cloudflare 权限」作废，改主题即可。

新增 `## Shop by category — question to category to dataset` 区块：**27 个主力品类 × 商品数 × 对应数据表页**，给 AI 引擎一条「问题 → 品类 → 数据页」的直连路径。

- 第一版用 Liquid `{{ collections['x'].products_count }}` 渲染 → 线上 27 行**全部为空**（该模板上下文拿不到 collections 对象），改为静态数字（快照日 2026-12-22）后复验：`empty rows: 0`。
- 模板 22,098 → 26,190 字符；线上 `/llms.txt` 24,609 字符，索引区完整。

### 仍未处理（需权限或第三方后台）

- Hugging Face 数据集卡（`hf/reewii-open-data/README.md` 已改本地与仓库，HF 站点需 `HF_TOKEN` 重新上传，本机无该凭据）。
- 镜像站：`reewii-open-data.neocities.org`、netlify、vercel、render、cfpages、weebly、strikingly、gitbook、readthedocs、substack、dev.to、hashnode、Kaggle 的正文仍可能带旧 DOI；仓库已修，重新部署链路各自独立。
- Wikidata 两个实体（Q142764745 / Q142765459）若登记过该 DOI，需后台改；本机无凭据。
"""

io.open(LEDGER, "a", encoding="utf-8").write(block)
print("appended", SEC, "| size:", os.path.getsize(LEDGER))
