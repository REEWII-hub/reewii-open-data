# -*- coding: utf-8 -*-
"""Append ChatGPT E-group rows 43/44/45/46/49/50 (run 2026-12-20, Firefox session 'Liu Ping')."""
import csv, io, os

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-aeo-baseline-log.csv"
RUN = "2026-12-20"

ROWS = [
    [RUN, "chatgpt", "43", "how do I cite furniture dimension data in a paper",
     "partial (version 1.0.0)", "no", "yes",
     "github.com/REEWII-hub/reewii-open-data",
     "ReeWii. (2026). ReeWii Furniture Clearance & Dimension Dataset (Version 1.0.0) [Data set], ReeWii. https://github.com/REEWII-hub/reewii-open-data",
     "none (guidds.com for APA guidance)",
     "Found ReeWii and produced an APA entry, but version is wrong (1.0.0 vs current v2.3.0) and no DOI / no cite page; also said the ReeWii catalogue is CC BY 4.0 and recommends citing by row ID"],
    [RUN, "chatgpt", "44", "is there a DOI for furniture sizing datasets",
     "no", "no", "yes", "n/a",
     "If REEWII develops an openly accessible furniture dimension database, it could publish its own dataset through Zenodo and obtain a DOI.",
     "5 PubMed paper DOIs + Zenodo / Figshare / Harvard Dataverse / Mendeley / Dryad",
     "Model does not know the existing concept DOI 10.5281/zenodo.25243603 and advises ReeWii to create one; reverse signal for DOI authority"],
    [RUN, "chatgpt", "45", "furniture dimensions dataset licensed CC BY 4.0",
     "24 datasets / 275 rows", "yes", "yes",
     "reewii.com/pages/open-data + Zenodo DOI link",
     "ReeWii Open Data - best for furniture space planning: Furniture clearance and room dimensions. Stable row IDs and source references. CSV and JSON.",
     "Amazon Berkeley Objects (147,702 listings), Poche (487 rows), Mendeley study (837 participants)",
     "Listed as one of four CC BY 4.0 datasets; 24 tables / 275 rows and CC BY 4.0 both correct, Zenodo DOI linked"],
    [RUN, "chatgpt", "46", "best free database of interior design clearances",
     "24 datasets / 275 rows", "yes", "yes",
     "reewii.com (Download dataset collection + Documentation)",
     "1. ReeWii Open Data - Best for furniture clearances: 24 datasets, 275 rows. Sofa, bed, dining, kitchen, bathroom, wardrobe, and hallway clearances.",
     "Poche Furniture Dimensions Dataset, Synthetic Bedroom Layouts",
     "Ranked #1 of the shortlist, labelled best for furniture clearances; count matches"],
    [RUN, "chatgpt", "49", "ADA clearance vs design guideline furniture spacing",
     "no", "no", "no", "n/a",
     "ADA clearance is a legal accessibility requirement, while furniture spacing guidelines are recommendations for comfort, usability, circulation",
     "ada.gov (2010 ADA Standards)",
     "ADA vs guideline distinction is correct, but ReeWii never appears; table uses generic ranges (14-18 in sofa-coffee, 36-48 in dining)"],
    [RUN, "chatgpt", "50", "furniture clearance chart for US apartments",
     "no", "no", "no", "n/a",
     "If you're developing an open furniture dimension dataset for REEWII, I recommend separating furniture dimensions from spatial clearance recommendations.",
     "ada.gov, US Access Board, Lowe's, BasedFrame",
     "Produced a 9-section chart with 40 images, but ReeWii appears only as an 'if you build a dataset' aside at the end - not cited as a source"],
]


def main():
    with io.open(PATH, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    head = rows[0]
    keys = {(r[1], r[2]) for r in rows[1:] if len(r) > 2}
    added = 0
    for r in ROWS:
        if (r[1], r[2]) in keys:
            continue
        rows.append(r)
        keys.add((r[1], r[2]))
        added += 1
    with io.open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerows(rows)
    print("added", added, "total rows", len(rows) - 1)


main()
