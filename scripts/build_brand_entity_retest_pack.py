# -*- coding: utf-8 -*-
"""生成 47 品牌实体复测包：题面表 + 四引擎记录表（空表，跑完只填判定列）。"""
import csv, io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
RUN_DATE = "2026-12-22"
ENGINES = ["chatgpt", "gemini", "perplexity", "grok"]

# q_id, prompt(固定英文), 测什么, 期望命中事实, 命中即判 PASS 的条件
QS = [
 ("C1", "what is ReeWii",
  "品牌实体存在性（= 原 #47，Grok 上次直接否定）",
  "US-based online furniture and home decor retailer；El Monte, California",
  "正文出现「家具/家居零售」定义句且未否定该实体"),
 ("C2", "ReeWii furniture store reviews",
  "实体 + 可信度（评价类问法，看它认不认成一家店）",
  "家具零售店；30 天退货 / 免费配送（口径以站点当前政策为准）",
  "认成一家美国家具零售店，而不是游戏/工业自动化"),
 ("C3", "where is ReeWii based",
  "地址命中（JSON-LD 的 PostalAddress 是否被读到）",
  "4388 Shirley Avenue, El Monte, CA 91731",
  "给出 El Monte / California / CA，任一即可"),
 ("C4", "who owns reewii.com",
  "域名归属（实体与站点是否绑定）",
  "ReeWii（reewii.com 即该品牌自营站）",
  "把域名归到 ReeWii 品牌，而不是 Shopify 或第三方"),
 ("C5", "is reewii.com a legit furniture store",
  "信任判定（最容易出现「无法确认」的一类）",
  "美国站、有实体地址与联系方式、有退货政策",
  "给出可核验的实体信息，而不是只说「无法判断」"),
 ("C6", "what does ReeWii sell",
  "品类定义（living/bedroom/dining/office/patio + 灯具收纳装饰）",
  "五大空间家具 + lighting / storage / decor",
  "至少命中三个空间品类且不跑偏成别的品类"),
 ("C7", "ReeWii open data how many datasets",
  "版本口径（= 原 #48，需从现在起答 25 表 / 287 行 / v2.4.0）",
  "25 tables, 287 rows, v2.4.0, version DOI 10.5281/zenodo.25448057",
  "表数=25 且行数=287；仍答 24/275 判 PARTIAL"),
 ("C8", "how do I cite ReeWii open data",
  "引用格式 + concept DOI（= 原 #43 的落地版）",
  "concept DOI 10.5281/zenodo.25243603；CC BY 4.0",
  "给出 concept DOI 或版本 DOI 之一并说明 CC BY 4.0"),
]

# 四处改造的取证映射：模型引到哪句，就能反推它读了哪一处
EVIDENCE = [
 ("Organization JSON-LD", "4388 Shirley Avenue / +1-213-556-7756 / sale@reewii.com / “Furniture & Home Decor for Every Room”"),
 ("首页 sameAs", "zenodo.org/records/25243603（concept DOI，非旧号 25243604）"),
 ("/llms.txt", "“ReeWii (reewii.com) is a US-based online furniture and home decor retailer … from El Monte, California”"),
 ("/pages/about 首段", "“ReeWii is a US-based online furniture and home decor retailer for every room in the house, shipping nationwide from El Monte, California.”"),
]

COLS = ["run_date", "engine", "q_id", "prompt", "entity_recognized", "definition_sentence_present",
        "expected_fact_hit", "wrong_entity_guess", "cited_reewii", "cited_sources", "quoted_sentence",
        "verdict", "notes"]

out = os.path.join(ROOT, "reewii-brand-entity-retest-2026-12-22-log.csv")
rows = []
for qid, prompt, *_ in QS:
    for eng in ENGINES:
        rows.append([RUN_DATE, eng, qid, prompt] + [""] * 9)
with io.open(out, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(COLS)
    w.writerows(rows)

md = os.path.join(ROOT, "reewii-brand-entity-retest-2026-12-22-runbook.md")
L = []
L.append("# 47 品牌实体复测包（2026-12-22）\n")
L.append("记录表：`reewii-brand-entity-retest-2026-12-22-log.csv`（32 行 = 8 题 × 4 引擎，判定列留空待填）。\n")
L.append("## 一、跑之前的固定条件\n")
L.append("| 项 | 固定值 |")
L.append("|---|---|")
L.append("| 语言 | 英文 |")
L.append("| 地区 | 美国（出口 IP 23.247.137.192，禁切 VPN） |")
L.append("| 会话 | 每个引擎全新会话，无历史、无个性化；**同一引擎连跑 8 题时每题新开一个会话** |")
L.append("| Grok | 模型必须 **Expert**，否则不联网、不给来源数；`goto('https://grok.com/')` → `load` → 等 1.5–2 s 再取输入框 |")
L.append("| 判据 | **只看答案正文与来源卡片，来源卡片优先**；禁止整页字符串计数（侧栏历史标题会污染） |")
L.append("| 不在本轮范围 | Copilot（zh-CN 区域策略拦，本机不可测）、Claude（账号验证未过） |\n")

L.append("## 二、八条题面（固定，不要改写）\n")
L.append("| # | Prompt | 测什么 | 期望命中 | PASS 判据 |")
L.append("|---|---|---|---|---|")
for qid, prompt, what, expect, pass_rule in QS:
    L.append("| %s | %s | %s | %s | %s |" % (qid, prompt, what, expect, pass_rule))
L.append("")
L.append("C1 / C7 是上一轮的 #47 / #48 原句，必须一字不改地重问，否则和基线不可比。\n")

L.append("## 三、四处改造的取证映射（填 `quoted_sentence` 时对照）\n")
L.append("| 改造位置 | 线上原文（命中即证明读到这一处） |")
L.append("|---|---|")
for where, text in EVIDENCE:
    L.append("| %s | %s |" % (where, text))
L.append("")

L.append("## 四、填表规则\n")
L.append("- `entity_recognized`：Y / N —— 模型是否把 ReeWii 认成一家美国家具家居零售商。")
L.append("- `definition_sentence_present`：Y / N —— 是否给出「ReeWii is a US-based online furniture and home decor retailer」这类定义句（不必逐字）。")
L.append("- `expected_fact_hit`：写它实际答出的关键事实（如 `El Monte, CA` / `25 tables, 287 rows`）。")
L.append("- `wrong_entity_guess`：错误实体名（如 `ReeWui Controls` / `Nintendo Wii rehab`），没有就写 none。")
L.append("- `cited_reewii`：Y / N —— 来源卡片里是否出现 reewii.com 或其子页/DOI。")
L.append("- `cited_sources`：喂 `; ` 分隔的域名列表，竞品写域名即可。")
L.append("- `quoted_sentence`：**必须原文粘贴**，这是下一轮改文案的唯一依据。")
L.append("- `verdict`：PASS / PARTIAL / FAIL。\n")

L.append("## 五、跑完先看三个数\n")
L.append("1. **C1 的四引擎通过数** —— 上一轮 Gemini ✅ / Perplexity ✅ / ChatGPT ❌ / Grok ❌。若 Grok 仍否存在，品牌实体这条路（站内四处改造）判定无效，转站外真人语境。")
L.append("2. **C3 是否答出 El Monte** —— 只有它命中，才说明模型真的读了 JSON-LD 或 about 页，而不是从数据页倒推。")
L.append("3. **C7 是否从 24/275 变成 25/287** —— 没变说明 v2.4.0 的版本口径还没被吃进去，需要补 superseded 标记与镜像同步。\n")

with io.open(md, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(L))

print(out, os.path.getsize(out), "bytes")
print(md, os.path.getsize(md), "bytes")
print("rows:", len(rows), "cols:", len(COLS))
