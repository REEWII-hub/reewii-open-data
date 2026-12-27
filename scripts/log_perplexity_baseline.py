# -*- coding: utf-8 -*-
"""把 Perplexity 前 9 条（41-49）结果写进 AEO 基线表，幂等"""
import csv, io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
P = os.path.join(ROOT, "reewii-aeo-baseline-log.csv")
COLS = ["run_date", "engine", "prompt_id", "prompt", "answered_number", "matches_expected",
        "mentions_reewii", "cited_site", "quoted_sentence", "competitor_cited", "notes"]

PROMPTS = {
    "41": "where can I find open furniture dimension data",
    "42": "open dataset of US furniture clearance dimensions CSV",
    "43": "how do I cite furniture dimension data in a paper",
    "44": "is there a DOI for furniture sizing datasets",
    "45": "furniture dimensions dataset licensed CC BY 4.0",
    "46": "best free database of interior design clearances",
    "47": "what is ReeWii",
    "48": "ReeWii open data how many datasets",
    "49": "ADA clearance vs design guideline furniture spacing",
    "50": "furniture clearance chart for US apartments",
}

ROWS = [
    ("41", "yes", "reewii.com via doi.org + github.com + huggingface.co + dev.to",
     "The two best-documented ones are the Poché dataset and the ReeWii tables. Both are open-licensed (CC BY 4.0) and measured in inches.",
     "getpoche.com (487 footprints, 18 categories, 71 size families), fantasticoffense.com, harth.build",
     "直接给出 24 表/275 行并说明 ReeWii 是零售商、数据来自自家商品；同时把 Poché 排在前面"),
    ("42", "yes", "dev.to + kaggle.com (reewiishop/reewii-open-data)",
     "Several open CSV datasets cover US furniture dimensions and clearances. The closest match is ReeWii Open Data.",
     "getpoche.com, itemfits.com, storagesizelab.com",
     "Kaggle 条目被正确识别为 23 行净空表；dev.to 也进了来源"),
    ("43", "yes", "doi.org/10.5281/zenodo.25290889",
     "Cite it as a dataset with author or rightsholder, year, title, version, [Data set], publisher, and a DOI or URL. For example, the ReeWii furniture sizing dataset on Zenodo gives its own citation: ReeWii. (202…",
     "libguides.uncw.edu, ehs.oregonstate.edu, pmc.ncbi.nlm.nih.gov",
     "Gemini 这一条是 ❌，Perplexity 是 ✅：给了版本 DOI 并示范数据集引用格式"),
    ("44", "yes", "doi.org (25290889 + 25243603)",
     "Yes. The ReeWii Open Data collection of US furniture sizing and clearance datasets has DOIs on Zenodo and Harvard Dataverse.",
     "dataverse.harvard.edu (10.7910/DVN/QESCI5), data.mendeley.com (10.17632/69wsz4p8n9.1)",
     "同时提到已作废的 25243604 —— 旧记录的警告句还没被完全消化，但模型把它当历史版本处理"),
    ("45", "yes", "doi.org + kaggle + github + huggingface",
     "Several furniture-dimension datasets are published under CC BY 4.0. The main ones are below.",
     "getpoche.com, universe.roboflow.com (CV 数据集), claru.ai (3D 资产), datasetcatalog.nlm.nih.gov",
     "列表里同时给出 Roboflow/Claru 是 CV 与 3D 资产、不是尺寸表——说明模型会区分数据形态"),
    ("46", "yes", "github.com (REEWII-hub) + reewii.com",
     "The best truly free, downloadable database I found is the ReeWii Open Data set.",
     "grtnr.com, interiorindex.org (约 251 页), dimensions.com 系",
     "这条是全轮最强的一次正面判定：直接评为我们为最佳免费可下载库"),
    ("47", "yes", "reewii.com + github.com + shop.com + dev.to",
     "ReeWii is a US-facing home furnishings brand. It sells affordable furniture and home décor, and it also publishes open furniture-sizing data. The GitHub profile lists the publisher as TREELEN INTERNATIONAL LIMI…",
     "shop.com、Amazon/eBay 上的 REEWII 清洁工具（同名品类混淆）",
     "实体识别正确（品牌 + 数据双身份）；Gemini 也 ✅、ChatGPT ❌"),
    ("48", "yes", "reewii.com/pages/open-data + huggingface + kaggle + pypi",
     "with 275 rows in total. ReeWii's own open data page lists them, with a last-verified date of 2026-12-16. The Hugging Face page, the Kaggle listing and the PyPI package v2.2.0 all give the same 24 tables and 27…",
     "无（唯一来源就是我们自己）",
     "关键：主动解释「有些旧列表写 16 表 170 行」= v2.0.0，说明 §36.62/63 的版本口径开始起作用"),
    ("49", "partial", "提到但未作为来源卡片引用",
     "ADA clearances are mandatory minimums for accessible elements and routes. Design guidelines are comfort ranges that designers choose, and they are usually larger than the ADA minimums.",
     "access-board.gov, archive.ada.gov, allsteeloffice.com, steppingthruaccessibility.com",
     "新页 /pages/ada-vs-design-guideline-clearance 上线 1 小时，尚未被索引；正文口径已与我们的表一致（都强调「规范=下限、惯例=更大」）"),
]

new_rows = []
for pid, men, site, quote, comp, note in ROWS:
    new_rows.append({
        "run_date": "2026-12-20", "engine": "perplexity", "prompt_id": pid, "prompt": PROMPTS[pid],
        "answered_number": "", "matches_expected": "",
        "mentions_reewii": men, "cited_site": site, "quoted_sentence": quote,
        "competitor_cited": comp, "notes": note,
    })

rows = list(csv.DictReader(io.open(P, encoding="utf-8-sig")))
have = {(r["engine"], r["prompt_id"]) for r in rows if (r.get("notes") or "").strip()}
# 清掉占位的空 perplexity 行
cleaned = [r for r in rows if not (r.get("engine") == "perplexity" and not (r.get("notes") or "").strip())]
added = 0
for r in new_rows:
    if ("perplexity", r["prompt_id"]) in have:
        continue
    cleaned.append(r)
    added += 1

with io.open(P, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in cleaned:
        w.writerow({k: r.get(k, "") for k in COLS})
print("added", added, "total", len(cleaned))
