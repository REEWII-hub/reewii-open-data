import json, os, html, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "hf-space")
os.makedirs(OUT, exist_ok=True)

# HF dataset resolve URLs answer with Access-Control-Allow-Origin: https://huggingface.co only,
# so a page served from *.static.hf.space cannot fetch them. Ship the CSVs inside the Space
# and read them same-origin instead.
DATA_SRC = os.path.join(ROOT, "data")
DATA_DST = os.path.join(OUT, "data")
os.makedirs(DATA_DST, exist_ok=True)
copied = 0
for name in os.listdir(DATA_SRC):
    if name.endswith(".csv"):
        shutil.copyfile(os.path.join(DATA_SRC, name), os.path.join(DATA_DST, name))
        copied += 1

meta = json.load(open(os.path.join(ROOT, "datasets.json"), encoding="utf-8"))
datasets = meta["datasets"]

ROWS_URL = "https://huggingface.co/datasets/reewii/reewii-open-data/resolve/main/README.md"
DATA_BASE = "./data/"

items = []
for d in datasets:
    items.append({
        "key": d["key"],
        "name": d["name"].replace("ReeWii ", "").replace(" Dataset", ""),
        "home": d.get("homepage", "https://reewii.com/pages/open-data"),
    })

# derive row counts from local CSV files (keeps the page accurate without network calls)
for it in items:
    p = os.path.join(ROOT, "data", it["key"] + ".csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            it["rows"] = max(sum(1 for _ in f) - 1, 0)
    else:
        it["rows"] = None

items_js = json.dumps(items, ensure_ascii=False)
total_rows = sum(i["rows"] or 0 for i in items)

index = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReeWii Open Data Explorer - furniture dimensions and clearance</title>
<meta name="description" content="Browse 25 open tables of US furniture dimensions and the clearance each piece needs: wall, walkway, door and aisle. CC BY 4.0, sourced row by row.">
<link rel="canonical" href="https://reewii.com/pages/open-data">
<meta property="og:type" content="website">
<meta property="og:title" content="ReeWii Open Data Explorer">
<meta property="og:description" content="25 tables of US furniture dimensions and the clearance each piece needs. Every row names its source.">
<meta property="og:url" content="https://reewii.com/pages/open-data">
<script type="application/ld+json">__JSONLD__</script>
<style>
  :root { --paper:#f3eee6; --ink:#241f1a; --muted:#6d635a; --line:#d9d0c4; --accent:#3f5c4a; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--paper); color:var(--ink);
         font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; }
  header { padding:48px 24px 28px; max-width:1180px; margin:0 auto; }
  h1 { font-size:34px; line-height:1.15; margin:0 0 12px; letter-spacing:-.5px; }
  .lede { max-width:720px; color:var(--muted); margin:0 0 18px; }
  .facts { display:flex; gap:28px; flex-wrap:wrap; margin:22px 0 0; padding:0; list-style:none; }
  .facts li { color:var(--muted); font-size:13px; }
  .facts b { display:block; color:var(--ink); font-size:20px; font-weight:600; }
  main { max-width:1180px; margin:0 auto; padding:0 24px 80px;
         display:grid; grid-template-columns:300px 1fr; gap:28px; align-items:start; }
  nav { background:#fff; border:1px solid var(--line); border-radius:10px; padding:10px; position:sticky; top:24px; }
  nav button { display:block; width:100%; text-align:left; background:none; border:0; border-radius:6px;
               padding:8px 10px; font:inherit; color:var(--ink); cursor:pointer; }
  nav button:hover { background:#f6f2ec; }
  nav button.on { background:var(--accent); color:#fff; }
  nav .n { color:var(--muted); font-size:12px; }
  nav button.on .n { color:#dfe7e1; }
  section { min-width:0; }
  h2 { font-size:22px; margin:0 0 4px; }
  .sub { color:var(--muted); font-size:13px; margin:0 0 16px; }
  .tablewrap { background:#fff; border:1px solid var(--line); border-radius:10px; overflow:auto; max-height:70vh; }
  table { border-collapse:collapse; width:100%; font-size:13px; }
  th, td { padding:7px 10px; border-bottom:1px solid #eee7dd; text-align:left; vertical-align:top; white-space:nowrap; }
  th { position:sticky; top:0; background:#faf7f2; font-weight:600; font-size:12px; }
  td.wrap { white-space:normal; min-width:220px; }
  a { color:var(--accent); }
  .alltables { max-width:1180px; margin:0 auto 8px; padding:0 24px; }
  .alltables h3 { font-size:16px; margin:0 0 10px; }
  .alltables ul { list-style:none; margin:0; padding:0;
                  display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:4px 24px; }
  .alltables li { font-size:13px; border-bottom:1px solid #eee7dd; padding:5px 0; }
  .alltables .n { color:var(--muted); font-size:12px; }
  footer { max-width:1180px; margin:0 auto; padding:0 24px 60px; color:var(--muted); font-size:13px; }
  @media (max-width:820px) { main { grid-template-columns:1fr; } nav { position:static; } }
</style>
</head>
<body>
<header>
  <h1>ReeWii Open Data Explorer</h1>
  <p class="lede">Furniture size charts usually stop at the product. These tables carry what happens after it lands:
  the walkway behind the chair, the drawer that has to open, the aisle an island costs. Every row names where its number
  came from.</p>
  <ul class="facts">
    <li><b>25</b>tables</li>
    <li><b>__TOTAL_ROWS__</b>rows</li>
    <li><b>CC BY 4.0</b>licence</li>
    <li><b>6</b>source tiers</li>
  </ul>
</header>
<main>
  <nav id="list"></nav>
  <section>
    <h2 id="title">Loading</h2>
    <p class="sub" id="meta"></p>
    <div class="tablewrap"><table id="grid"><thead></thead><tbody></tbody></table></div>
  </section>
</main>
<section class="alltables">
  <h3>All 25 tables and their field dictionaries</h3>
  __TABLE_LINKS__
</section>
<footer>
  Full field dictionaries, source tiers and worked examples: <a href="https://reewii.com/pages/open-data" target="_blank" rel="noopener">reewii.com/pages/open-data</a>.
  Same data in Zenodo (the Harvard Dataverse copy was withdrawn in December 2026),
  <a href="https://doi.org/10.5281/zenodo.25290889" target="_blank" rel="noopener">Zenodo</a>,
  <a href="https://www.kaggle.com/datasets/reewiishop/reewii-open-data" target="_blank" rel="noopener">Kaggle</a> and
  <a href="https://github.com/REEWII-hub/reewii-open-data" target="_blank" rel="noopener">GitHub</a>.
</footer>
<script>
const DATA = __ITEMS__;
const BASE = "__DATA_BASE__";
const list = document.getElementById('list');

function parseCSV(text) {
  const rows = [];
  let row = [], field = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i+1] === '"') { field += '"'; i++; } else { q = false; } }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (c === '\\r') { /* skip */ }
    else field += c;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  return rows.filter(r => r.length && r.some(v => v !== ''));
}

async function show(item, btn) {
  document.querySelectorAll('nav button').forEach(b => b.classList.remove('on'));
  if (btn) btn.classList.add('on');
  document.getElementById('title').textContent = item.name;
  document.getElementById('meta').innerHTML = (item.rows ?? '') + ' rows &middot; <a href="' + item.home +
      '" target="_blank" rel="noopener">Field dictionary on reewii.com</a>';
  const thead = document.querySelector('#grid thead');
  const tbody = document.querySelector('#grid tbody');
  thead.innerHTML = '<tr><th>loading</th></tr>'; tbody.innerHTML = '';
  try {
    let url = BASE + item.key + '.csv';
    let res = await fetch(url);
    if (!res.ok) { res = await fetch(url.replace('/data/', '/data/')); }
    const text = await res.text();
    const rows = parseCSV(text);
    if (!rows.length) throw new Error('empty');
    const head = rows[0];
    thead.innerHTML = '<tr>' + head.map(h => '<th>' + h + '</th>').join('') + '</tr>';
    tbody.innerHTML = rows.slice(1).map(r =>
      '<tr>' + r.map((v, i) => {
        const long = v.length > 40 || /source_url|source_ref/.test(head[i] || '');
        if (/^https?:/.test(v)) return '<td><a href="' + v + '" target="_blank" rel="noopener">open</a></td>';
        return '<td' + (long ? ' class="wrap"' : '') + '>' + v + '</td>';
      }).join('') + '</tr>').join('');
  } catch (e) {
    thead.innerHTML = '<tr><th>error</th></tr>';
    tbody.innerHTML = '<tr><td class="wrap">Could not load this table in the browser. The CSV is still available in the dataset repo.</td></tr>';
  }
}

DATA.forEach((item, i) => {
  const b = document.createElement('button');
  b.innerHTML = item.name + '<br><span class="n">' + (item.rows ?? '') + ' rows</span>';
  b.onclick = () => show(item, b);
  list.appendChild(b);
  if (i === 0) show(item, b);
});
</script>
</body>
</html>
"""

index = index.replace("__TOTAL_ROWS__", str(total_rows))
index = index.replace("__DATA_BASE__", DATA_BASE)
index = index.replace("__ITEMS__", items_js)

# static, crawler-visible links: one dofollow anchor per table pointing at its field dictionary on reewii.com
table_links = "\n".join(
    '    <li><a href="{home}" target="_blank" rel="noopener">{name}</a>'
    ' <span class="n">{rows} rows</span></li>'.format(
        home=html.escape(it["home"]), name=html.escape(it["name"]),
        rows=(it["rows"] if it["rows"] is not None else ""))
    for it in items
)
index = index.replace("__TABLE_LINKS__", '<ul class="tables">\n' + table_links + "\n  </ul>")

jsonld = {
    "@context": "https://schema.org",
    "@type": "Dataset",
    "name": "ReeWii Open Data Explorer",
    "description": "25 tables of US furniture dimensions and the clearance each piece needs, with the source of every row.",
    "url": "https://reewii.com/pages/open-data",
    "identifier": "10.5281/zenodo.25448057",
    "license": "https://creativecommons.org/licenses/by/4.0/",
    "isAccessibleForFree": True,
    "keywords": ["furniture dimensions", "clearance", "mattress sizes", "room layout", "ADA clearance"],
    "creator": {
        "@type": "Organization",
        "name": "ReeWii",
        "legalName": "TREELEN INTERNATIONAL LIMITED",
        "url": "https://reewii.com",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "33 Mong Kok Road",
            "addressLocality": "Mong Kok, Kowloon",
            "addressCountry": "HK",
        },
    },
    "sameAs": [
        "https://doi.org/10.5281/zenodo.25243603",
        "https://doi.org/10.5281/zenodo.25290889",
        "https://doi.org/10.5281/zenodo.25243603",
        "https://doi.org/10.6084/m9.figshare.35336998",
        "https://www.kaggle.com/datasets/reewiishop/reewii-open-data",
        "https://github.com/REEWII-hub/reewii-open-data",
        "https://huggingface.co/datasets/reewii/reewii-open-data",
        "https://pypi.org/project/reewii-open-data/",
    ],
    "distribution": [
        {
            "@type": "DataDownload",
            "name": it["name"],
            "encodingFormat": "text/csv",
            "contentUrl": "https://reewii.com/pages/open-data",
        }
        for it in items
    ],
}
index = index.replace("__JSONLD__", json.dumps(jsonld, ensure_ascii=True, separators=(",", ":")))

with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write("User-agent: *\nAllow: /\n")

readme = """---
title: ReeWii Open Data Explorer
emoji: 📐
colorFrom: gray
colorTo: green
sdk: static
app_file: index.html
pinned: false
license: cc-by-4.0
short_description: Browse 25 open tables of furniture dimensions and clearance
---

# ReeWii Open Data Explorer

A static browser for the **ReeWii Open Data** tables: 25 tables, {rows} rows, covering US furniture
dimensions and the clearance each piece needs once it is in use - the walkway behind the chair, the drawer
that has to open, the aisle a kitchen island costs.

Every row carries `source_type`, `source_ref`, `source_url` and `last_verified`, so any number can be traced
back to the code, standard, industry chart or editorial rule it came from.

## Links

- Field dictionaries and worked examples: https://reewii.com/pages/open-data
- Harvard Dataverse (DOI): withdrawn December 2026, not citable - use the Zenodo DOI above
- Zenodo (DOI): https://doi.org/10.5281/zenodo.25290889
- Kaggle: https://www.kaggle.com/datasets/reewiishop/reewii-open-data
- GitHub (source of truth, validator, changelog): https://github.com/REEWII-hub/reewii-open-data

## Licence

CC BY 4.0 - attribute "ReeWii Open Data, reewii.com".

Published by ReeWii (TREELEN INTERNATIONAL LIMITED), Hong Kong.
""".replace("{rows}", str(total_rows))

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index)
with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

print("built:", OUT)
print("tables:", len(items), "rows:", total_rows)
print("index.html bytes:", os.path.getsize(os.path.join(OUT, "index.html")))
