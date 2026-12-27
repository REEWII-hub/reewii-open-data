# -*- coding: utf-8 -*-
"""追加台账 §36.121：巡检脚本加 --offsite，把十个副本纳入同一套断言。"""
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.121 巡检脚本加法：`--offsite` 覆盖 10 个外站副本（2026-12-25）

### 36.121.1 动机
§36.120 证明了一件事：主站 28 页全对，Gemini 仍然答 24/275/v2.2.0，因为它读的是 Kaggle 卡片。只巡主站的巡检天然有盲区，所以把副本纳入同一套断言。**默认开启**，这样已有的每日 11:20 定时任务不需要改 query 就自动多查十站；`--no-offsite` 可跳过。

### 36.121.2 十个目标与网络路径
| site | URL | 获取方式 |
| --- | --- | --- |
| ghpages | reewii-hub.github.io/reewii-open-data/ | 直连 |
| netlify | reewii-open-data-explorer.netlify.app | 直连 |
| vercel | reewii-open-data-explorer.vercel.app | **代理**（直连 10060 超时） |
| cfpages | reewii-open-data.pages.dev | 直连 |
| neocities | reewii-open-data.neocities.org | 直连 |
| render | reewii-open-data.onrender.com | 直连 |
| hf-dataset-card | huggingface.co/datasets/…/raw/main/README.md | **代理** |
| hf-space | huggingface.co/spaces/…/raw/main/index.html | **代理** |
| kaggle | kaggle.com/datasets/reewiishop/reewii-open-data | 直连（描述在页面内嵌 JSON 里，抓正文文本即可） |
| readthedocs | reewii-data-reference.readthedocs.io/en/latest/ | 直连 |

### 36.121.3 五条断言在副本上的改法
1. 双轨表述：原样保留（`Catalogue vX · data`）。
2. **新增「旧值黑名单」**：副本不一定像主页那样写「N tables, M rows」整句，还会散落 `275 rows` / `24 tables` / `422 columns` / `v2.2.0` / `zenodo.25290889`，逐个命中判定，历史语境（superseded / withdrawn / do not cite 等）放行。这条是针对真实故障形态加的——Kaggle 卡片就是 `data v2.2.0 (catalogue release v2.3.0) · 275 rows across 24 tables` 这种拆散写法。
3. 捆绑版本 / 捆绑计数：沿用主站正则。
4. `10.7910` 必须带 withdrawn，另加 `collectionName="…dataverse…"` 的兜底形态。
5. 当前版本断言放宽：`v2.4.0` 或 `version: 2.4.0` 或 `25 tables` 或 `287 rows` 任一出现即通过——HF 卡片 frontmatter 写的是 `version: 2.4.0`，没有 `v` 前缀。

### 36.121.4 首跑结果（2026-12-25）
- 站内：**28 checked / 0 failed**，真值 `version=2.4.0 (zenodo)`、25 表 / 287 行。
- 站外：**10 checked / 3 failed** —— 恰好是 §36.120.5 那三个拿不到权限的：
  - **render**：`24 tables 275 rows`、`422 columns`、无当前版本；需 Render 后台手动 Deploy（仓库无 deploy hook / API token）。
  - **kaggle**：无任何当前版本或当前计数（卡片仍是 v2.2.0 口径）；需 REEWIIshop 的 token。
  - **readthedocs**：`24 CSV tables, 275 rows, 422 columns` + `25290889`；需登录 RTD 点 Build version。
- 其余七站（ghpages / netlify / vercel / cfpages / neocities / hf-dataset-card / hf-space）全 PASS。

### 36.121.5 设计取舍
- 每个 FAIL 条目在报告里附 `hint` 字段写清「修复前提」（例如「数据集属 REEWIIshop，本机 kaggle 凭据是 reewii 账号（403）」），避免下次看到 FAIL 又从头排查一遍。
- 退出码把站外计入：站内有错或站外有错都返回 1。**不做「站外失败降级为警告」**——§36.119.6 的教训是别让兜底把红灯变绿灯。
- 遗留风险：kaggle 页面是 JS 渲染，正文文本能抓到但结构会变；若哪天描述改成图片或折叠，这条断言会退化成「抓不到 → 报无当前版本」，届时按 fetch 失败处理而不是静默通过。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT)
print("appended", len(TEXT))
