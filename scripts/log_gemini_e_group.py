# -*- coding: utf-8 -*-
"""Append Gemini E-group (41-50) results to the AEO baseline log, idempotent per prompt_id+engine."""
import csv, io, os

CSV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-aeo-baseline-log.csv"
RUN = "2026-12-20"
ROWS = [
    ("41", "where can I find open furniture dimension data", "24 tables / 275 rows", "yes", "yes",
     "ReeWii Open Data (Zenodo / Kaggle / GitHub): A CC BY 4.0 dataset comprising 24 tables and 275 rows of US furniture dimensions alongside functional room clearances (e.g., chair pull-out distance, drawer travel, walkway aisles).",
     "Poche (getpoche.com 487 footprints), Bolt & Oak (GitHub 1589 variants)",
     "cites stale DOI 10.5281/zenodo.25243604 (v2.0.0, 16 tables); source chip mislabelled NLM Dataset Catalog"),
    ("42", "open dataset of US furniture clearance dimensions CSV", "24 CSV tables / 275 rows", "yes", "yes",
     "ReeWii Open Data: US Furniture Sizing & Clearance - 24 CSV tables (275 rows) ... with source citations per row. Available on GitHub, Kaggle ... pip install reewii-open-data",
     "Poche (487 rows CSV), Bolt & Oak (1589 variants)",
     "listed first; gives GitHub + Kaggle + pip command correctly"),
    ("43", "how do I cite furniture dimension data in a paper", "no", "no", "no",
     "generic advice, cites Herman Miller spec sheets and APA/MLA/Chicago formats only",
     "Herman Miller (example)",
     "cite page never surfaced - the biggest fixable gap in this group"),
    ("44", "is there a DOI for furniture sizing datasets", "yes (stale)", "yes", "yes",
     "ReeWii Open Data (Zenodo archive, v2.0.0, Dec 2026): 10.5281/zenodo.25243604 - US furniture sizing and clearance tables",
     "none for ReeWii line",
     "answered with v2.0.0 DOI + figshare 10.6084/m9.figshare.35336998.v1 (16 tables), NOT concept DOI 25243603 / v2.2.0"),
    ("45", "furniture dimensions dataset licensed CC BY 4.0", "yes", "yes", "yes",
     "ReeWii Open Data - CSVs, Zenodo DOI 10.5281/zenodo.25243604, GitHub (REEWII-hub/reewii-open-data), Python package.",
     "Poche",
     "license confirmed CC BY 4.0; DOI again the v2.0.0 one"),
    ("46", "best free database of interior design clearances", "no", "no", "no",
     "not mentioned; answer dominated by Dimensions.com",
     "Dimensions.com",
     "competitor wins this query outright"),
    ("47", "what is ReeWii", "yes", "yes", "yes",
     "ReeWii (reewii.com) is an online U.S. furniture and home decor retailer. Product Lineup: budget-friendly furniture ... free shipping on every order.",
     "none",
     "entity understood correctly, cites reewii.com"),
    ("48", "ReeWii open data how many datasets", "24 datasets / 275 rows", "yes", "yes",
     "The ReeWii Open Data collection contains 24 datasets (tables) totaling 275 rows ... hosted on Kaggle, Hugging Face (each of the 24 tables as its own config), Zenodo, and GitHub.",
     "none",
     "numbers exact; platform list correct - this is the sentence to protect"),
    ("49", "ADA clearance vs design guideline furniture spacing", "no", "no", "no",
     "not mentioned; cites Learn Architecture Online",
     "Learn Architecture Online",
     "regulatory-vs-guideline distinction is exactly our differentiator but we are not cited"),
    ("50", "furniture clearance chart for US apartments", "no", "no", "no",
     "not mentioned; cites Trig Modern",
     "Trig Modern",
     "chart pages not surfaced for apartment-intent query"),
]

with io.open(CSV, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
head, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
exist = {(r[1], r[2]) for r in body if len(r) > 2}
added = 0
for pid, prompt, num, match, ment, quote, comp, note in ROWS:
    if ("gemini", pid) in exist:
        continue
    body.append([RUN, "gemini", pid, prompt, num, match, ment, "gemini.google.com (inline source chips)" if ment == "yes" else "n/a",
                 quote, comp, note])
    added += 1
with io.open(CSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(head)
    w.writerows(body)
print("added", added, "| total rows", len(body), "| size", os.path.getsize(CSV))
