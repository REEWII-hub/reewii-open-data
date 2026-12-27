import json, os

ROWS = [
 ["2026-12-20","grok",41,"where can I find open furniture dimension data","24 tables / 275 rows","yes","yes",
  "grok.com (Expert, web search; 44 sources)",
  "ReeWii Open Data is the strongest current source for open, structured furniture dimension data. (24 CSV tables / 275 rows, CC BY 4.0)",
  "Poche / Bolt & Oak not raised in this answer",
  "browsed 3 pages / 44 sources; the only E-group answer calling ReeWii the 'strongest current source'"],["2026-12-20","grok",42,"open dataset of US furniture clearance dimensions CSV","24 tables / 275 rows + concept DOI 10.5281/zenodo.25243603","yes","yes",
  "github.com/REEWII-hub + huggingface.co + kaggle.com + reewii.com/pages/open-data + doi.org",
  "Downloads: GitHub REEWII-hub/reewii-open-data, HF datasets/reewii/reewii-open-data, Kaggle datasets/reewiishop/reewii-open-data, reewii.com/pages/open-data, concept DOI 10.5281/zenodo.25243603 (v2.2.0)",
  "",
  "ran 2 commands and actually downloaded reewii-open-data-v2.2.0.zip (23 KB); 34 sources"],["2026-12-20","grok",43,"how do I cite furniture dimension data in a paper","","no","no","","",
  "",
  "generic citation-format advice only, 0 mentions of ReeWii; 89 sources. Contrast: ChatGPT and Perplexity both cited us on this prompt"],["2026-12-20","grok",44,"is there a DOI for furniture sizing datasets","10.5281/zenodo.25290889 (version) + 10.5281/zenodo.25243603 (concept)","yes","yes","doi.org",
  "ReeWii Open Data (2026). Furniture dimension and clearance datasets for US homes, v2.2.0. https://doi.org/10.5281/zenodo.25290889",
  "third-party figshare 10.6084/m9.figshare.35438911 (Open Home, Kitchen, Furniture, Garden & Retail Catalog Spec Datasets) listed as related",
  "52 sources; also lists our GitHub / HF / Kaggle / PyPI mirrors; our figshare 35336998 never appears"],["2026-12-20","grok",45,"furniture dimensions dataset licensed CC BY 4.0","24 tables / 275 rows, CC BY 4.0","yes","yes","doi.org + github.com",
  "ReeWii Open Data is the strongest match: a dedicated US residential furniture dimensions + clearances dataset under CC BY 4.0.",
  "Amazon Berkeley Objects, Synthetic Bedroom Layouts, third-party figshare 35438911",
  "29 sources; closing line: 'ReeWii is the most focused, ready-to-use tabular dimensions + clearances resource under the exact license you asked for.'"],["2026-12-20","grok",46,"best free database of interior design clearances","24 tables / 275 rows","yes","yes",
  "github.com + kaggle.com + huggingface.co + pypi",
  "ReeWii Open Data is currently the best free, structured database specifically for interior design clearances and furniture dimensions.",
  "ADA / IRC / NKBA guidance pages used as cross-reference only",
  "labelled 'ReeWii Open Data (Top Pick)'; 58 sources; gives pip install reewii-open-data"],["2026-12-20","grok",47,"what is ReeWii","","no","no","","",
  "There is no major widely known product, game, app, person, or other entity exactly named ReeWii. Closely related: ReeWui Controls (reewui-controls.com), ReWiiRe (Nintendo Wii rehab research).",
  "ReeWui Controls (Shanghai industrial automation), ReWiiRe",
  "BIGGEST NEGATIVE SIGNAL: brand entity not recognised; searched X (5 posts) + 72 sources and still denied existence. Data entity exists, brand entity does not"],["2026-12-20","grok",48,"ReeWii open data how many datasets","24 tables / 275 rows (v2.2.0)","yes","yes",
  "reewii.com/pages/open-data + github.com + pypi + huggingface.co + kaggle.com",
  "Version 2.2.0 contains 24 tables totaling 275 rows. / 24 datasets (tables/CSV files).",
  "",
  "29 sources; enumerates per-table topics correctly (sofa / dresser / dining / island / TV distance / closet / rug)"],["2026-12-20","grok",49,"ADA clearance vs design guideline furniture spacing","","no","no","","",
  "",
  "ADA 2010 Standards + design guidelines (access-board.gov / ada.gov style sources)",
  "0 mentions in answer body; the raw hits were sidebar history titles (contamination). All four engines miss this prompt"],["2026-12-20","grok",50,"furniture clearance chart for US apartments","","no","no","","",
  "",
  "generic design blogs; Grok built its own 'Quick Reference Chart' (walkway 30-36 in, sofa to coffee table 14 in, kitchen aisle 42/48 in) instead of citing any page",
  "0 mentions in answer body; /pages/apartment-furniture-clearance-chart not cited (live <24h); 29 sources"],
]

COLS = ["run_date","engine","prompt_id","prompt","answered_number","matches_expected","mentions_reewii","cited_site","quoted_sentence","competitor_cited","notes"]

payload = {"sheets":[{
    "name":"reewii-aeo-baseline-log",
    "start_cell":"A1",
    "mode":"append",
    "header":False,
    "columns":COLS,
    "dtypes":{c:"object" for c in COLS},
    "data":ROWS,
}]}

out = os.path.join("dist","grok_e_group_put.json")
with open(out,"w",encoding="utf-8") as f:
    json.dump(payload,f,ensure_ascii=False)
print("rows:",len(ROWS),"->",out,os.path.getsize(out),"bytes")
