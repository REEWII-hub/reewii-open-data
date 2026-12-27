// Builds the publication payloads for Zenodo, Hugging Face and Kaggle from datasets.json.
// Everything here is derived from the repo, so re-running it after a data change keeps the three
// listing pages in step. Writes into dist/.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const DIST = path.join(ROOT, 'dist');
fs.mkdirSync(path.join(DIST, 'huggingface', 'data'), { recursive: true });
fs.mkdirSync(path.join(DIST, 'kaggle'), { recursive: true });

const index = JSON.parse(fs.readFileSync(path.join(ROOT, 'datasets.json'), 'utf8'));
const VERSION = '2.4.0';
const REPO = 'https://github.com/REEWII-hub/reewii-open-data';
const SITE = 'https://reewii.com/pages/open-data';
const DATE = '2026-12-20';
// Minted 2026-12-15 by publish-zenodo.mjs (record 25243604) and mirrored on Kaggle and the Hub.
const DOI = '10.5281/zenodo.25243603';
const DOI_URL = `https://doi.org/${DOI}`;
const KAGGLE_URL = 'https://www.kaggle.com/datasets/reewiishop/reewii-open-data';
const HF_URL = 'https://huggingface.co/datasets/reewii/reewii-open-data';

// datasets.json carries key/name/homepage, not a display title or a row count, so both are derived.
const list = index.datasets.map((d) => {
  const csv = fs.readFileSync(path.join(ROOT, 'data', `${d.key}.csv`), 'utf8').trim().split('\n');
  return {
    ...d,
    title: d.name.replace(/^ReeWii /, '').replace(/ Dataset$/, ''),
    rows: csv.length - 1,
    page: d.homepage,
  };
});
const TOTAL_ROWS = list.reduce((n, d) => n + d.rows, 0);

// A first sentence per dataset, taken from the page each dataset feeds.
const BLURB = {
  'furniture-clearances': 'Wall, walkway and door clearances for the twenty-three furniture types that appear in US floor plans.',
  'mattress-sizes': 'Mattress dimensions by size, the frame each needs, and the floor a bed actually takes.',
  'sofa-seat-room': 'Sofa length by seat count, with the wall and floor each one consumes.',
  'dining-table-room': 'Table size by seating, plus the chair pull-out and passage behind it.',
  'wardrobe-closet-depth': 'Closet depth by what hangs inside it, with the aisle outside.',
  'rug-size-room': 'Rug sizes by room, and the reveal each leaves at the wall.',
  'coffee-table-room': 'Coffee table length and height relative to the sofa, and the walkway around it.',
  'tv-viewing-distance': 'Screen size to viewing distance and mounting height.',
  'kitchen-island-aisle': 'How much kitchen width an island costs, including seating overhang and open appliance doors.',
  'desk-chair-clearance': 'The floor a desk costs once the chair pulls out and someone walks behind.',
  'bookshelf-depth': 'Shelf depth by what stands on the shelf, and the depth nobody uses.',
  'curtain-rod-length': 'Rod length and panel width by window width, with the ceiling check.',
  'dresser-clearance': 'Dresser footprint with the drawer open, not closed.',
  'nightstand-height': 'Nightstand height as a band against the mattress surface, by bed and mattress type.',
  'sideboard-depth': 'A sixteen-inch case and the eighty-eight inches of floor it needs.',
  'wall-art-height': 'Hanging height from two rules at once: the museum centre and the furniture gap.',
  'doorway-stair-clearance': 'Door, stair and corridor clearances, including whether a rolled mattress actually passes the door.',
  'bar-stool-height': 'Seat height against counter height, with the mismatched pairs that leave a stool unusable.',
  'bedroom-circulation': 'The walkway a bedroom keeps once the bed, dresser and closet doors are all in use.',
  'bathroom-vanity-clearance': 'Vanity, door swing and toilet in one small bathroom, and the inches left over.',
  'crib-clearance': 'Crib placement against walls and furniture, with the CPSC gap band that turns a fix into a fall hazard.',
  'dining-chair-pullout': 'The pull-out behind a dining chair and the passage left once someone sits down.',
  'closet-aisle': 'The aisle a closet needs in front of it, by door type and depth of what hangs inside.',
  'laundry-clearance': 'Washer and dryer doors, the working floor in front of them, and closets too shallow to take both.',
  'lighting-placement': 'Pendant drop, sconce height and recessed spacing, with the publisher behind every number.',
};

const table = list
  .map((d, i) => `<tr><td>${i + 1}</td><td>${d.title}</td><td>${d.rows}</td><td><code>data/${d.key}.csv</code></td></tr>`)
  .join('\n');

// ---------------------------------------------------------------- Zenodo
const zenodo = {
  metadata: {
    upload_type: 'dataset',
    publication_type: 'dataset',
    title: `ReeWii Open Data: ${list.length} US furniture sizing and clearance datasets (v${VERSION})`,
    version: VERSION,
    publication_date: DATE,
    description:
      `<p>${list.length} interoperating tables (${TOTAL_ROWS} rows) for US home furnishing and room layout, published as CSV and JSON with a stable row id per line item. Every row is tagged as an industry figure, US accessibility code, US federal regulation, a published rule, or a ReeWii editorial standard, each with a source link and a date last verified.</p>` +
      `<p>The set answers two questions in sequence: what size the piece is, and how much room it costs once it is used. Inputs and results are in separate columns, so the arithmetic can be re-run rather than copied.</p>` +
      `<table><thead><tr><th>#</th><th>Dataset</th><th>Rows</th><th>File</th></tr></thead><tbody>${table}</tbody></table>` +
      `<p>Landing page with field dictionaries, worked examples and per-dataset version history: <a href="${SITE}">${SITE}</a>. Source repository: <a href="${REPO}">${REPO}</a>.</p>`,
    creators: [{ name: 'ReeWii', affiliation: 'ReeWii, reewii.com' }],
    license: 'cc-by-4.0',
    access_right: 'open',
    language: 'eng',
    keywords: [
      'furniture dimensions', 'clearance', 'interior design', 'home furnishing',
      'space planning', 'US housing', 'retrieval augmented generation', 'AI citation',
    ],
    related_identifiers: [
      { relation: 'isSupplementTo', identifier: SITE, resource_type: 'publication-other' },
      { relation: 'isVersionOf', identifier: `${REPO}/releases/tag/v${VERSION}`, resource_type: 'software' },
    ],
    notes: `Licence CC BY 4.0. Attribute "ReeWii Open Data, reewii.com". Row ids are stable across versions; source links and verification dates move, so cite the version used.`,
  },
};
fs.writeFileSync(path.join(DIST, 'zenodo-metadata.json'), JSON.stringify(zenodo, null, 2), 'utf8');

// ---------------------------------------------------------------- Hugging Face
const hfCard = `---
license: cc-by-4.0
language:
  - en
pretty_name: ReeWii Open Data - furniture sizing and clearance
version: ${VERSION}
size_categories:
  - n<1K
task_categories:
  - table-question-answering
tags:
  - furniture
  - interior-design
  - space-planning
  - dimensions
  - clearance
  - tabular
  - csv
configs:
  - config_name: furniture-clearances
    data_files: data/furniture-clearances.csv
${list.filter((d) => d.key !== 'furniture-clearances').map((d) => `  - config_name: ${d.key}
    data_files: data/${d.key}.csv`).join('\n')}
---

# ReeWii Open Data — ${list.length} US furniture sizing and clearance datasets

![ReeWii Open Data](assets/reewii-cover-1128x568.jpg)

${TOTAL_ROWS} rows across ${list.length} tables, for the two questions a room plan has to answer: how big is the piece, and how much floor does it cost once somebody uses it.

Each row carries a stable id (\`F07\`, \`K03\`, \`A08\`), the inputs it was computed from, the result, and a named clearance standard. Inputs and results sit in separate columns, so the arithmetic can be re-run instead of copied.

## Tables

| # | Dataset | Rows | File |
| --- | --- | --- | --- |
${list.map((d, i) => `| ${i + 1} | ${d.title} | ${d.rows} | \`data/${d.key}.csv\` |`).join('\n')}

## Each table has its own page

The CSV is the data; the page is the explainer, with the field dictionary, a worked example and the source behind every row. Cite the page when you need the reasoning, the CSV when you need the numbers.

| Dataset | Page |
| --- | --- |
${list.map((d) => `| ${d.title} | <${d.page}> |`).join('\n')}

## How rows are sourced

Every row is tagged, and the tag is part of the data rather than a footnote:

- \`published_standard\`, \`industry_standard\`, \`published_guidance\` — figures from published planning guidance such as NKBA kitchen aisles, ergonomic desk depth, or gallery hanging height.
- \`code\` — US accessibility code (ADA 2010 Standards 403.5.1, 304.3, 305.3) or a US federal regulation (Fair Housing Act 24 CFR 100.205).
- \`reewii_standard\` — constants we added and label as ours, such as six inches of hand clearance in front of an open drawer.

\`SOURCES.md\` lists the link behind each file; \`datasets.json\` carries the per-file metadata and row count.

## Usage

\`\`\`python
import pandas as pd

df = pd.read_csv("hf://datasets/reewii/reewii-open-data/data/kitchen-island-aisle.csv")
df[["id", "scenario", "room_span_in", "source_type"]].head()
\`\`\`

Typical questions these tables answer directly:

- "How much wall does a 60-inch dresser need?" — \`dresser-clearance\`, row \`S03\`.
- "What aisle do I need around a kitchen island that seats three?" — \`kitchen-island-aisle\`, row \`Q07\`.
- "How wide should curtain panels be for a 60-inch window?" — \`curtain-rod-length\`, row \`R04\`.

## Licence and citation

Data files are CC BY 4.0. Attribute "ReeWii Open Data, reewii.com". Cite the version you used: ids are stable, links and verification dates move. \`CITATION.cff\` in the source repository is authoritative.

Source repository: <${REPO}> · Landing page with field dictionaries: <${SITE}>

Same files, same row ids, elsewhere:

- Archival copy with DOI **${DOI}**: <${DOI_URL}>
- Kaggle mirror: <${KAGGLE_URL}>
- Source of truth: <${REPO}>
`;
fs.writeFileSync(path.join(DIST, 'huggingface', 'README.md'), hfCard, 'utf8');
for (const d of list) {
  fs.copyFileSync(path.join(ROOT, 'data', `${d.key}.csv`), path.join(DIST, 'huggingface', 'data', `${d.key}.csv`));
}
fs.copyFileSync(path.join(ROOT, 'CITATION.cff'), path.join(DIST, 'huggingface', 'CITATION.cff'));
// Brand assets the dataset card references; kept small so the card stays a quick page.
const HF_ASSETS = path.join(DIST, 'huggingface', 'assets');
fs.mkdirSync(HF_ASSETS, { recursive: true });
for (const f of ['reewii-cover-1128x568.jpg', 'reewii-mark-512.png']) {
  fs.copyFileSync(path.join(ROOT, 'assets', f), path.join(HF_ASSETS, f));
}

// ---------------------------------------------------------------- Kaggle
const kaggle = {
  title: 'ReeWii Open Data: US Furniture Sizing & Clearance',
  id: 'reewii/reewii-open-data',
  licenses: [{ name: 'CC-BY-4.0' }],
  subtitle: `${TOTAL_ROWS} rows, ${list.length} tables of US furniture dimensions and the floor each one needs`,
  description:
    `# What this is\n\n` +
    `${list.length} tables and ${TOTAL_ROWS} rows covering US furniture dimensions and the clearance each piece needs once it is used, not just when it is closed.\n\n` +
    `## Why it is different\n\n` +
    `Most furniture size charts stop at the product. These tables carry the consequence: the drawer that opens, the chair that pulls out, the island that needs an aisle on both sides. Inputs and results are separate columns, so the arithmetic can be re-run.\n\n` +
    `Every row is tagged \`published_standard\`, \`industry_standard\`, \`code\` (ADA 2010, Fair Housing Act), or \`reewii_standard\` - our own constants, labelled as ours.\n\n` +
    `## Tables\n\n` +
    `| Dataset | Rows | Blurb |\n| --- | --- | --- |\n` +
    list.map((d) => `| ${d.title} | ${d.rows} | ${BLURB[d.key] || ''} |`).join('\n') +
    `\n\n## Columns\n\n` +
    `\`id\` (stable row id), the input dimensions the row was computed from, the result column(s), \`clearance_standard\` (which rule the number comes from), \`source_type\`, \`source_url\`, \`last_verified\`.\n\n` +
    `## Licence\n\n` +
    `CC BY 4.0 - attribute "ReeWii Open Data, reewii.com". Landing page with field dictionaries and worked examples: ${SITE}\n\n` +
    `## Same data elsewhere\n\n` +
    `- Zenodo (archival, DOI ${DOI}): ${DOI_URL}\n` +
    `- Hugging Face (one config per table): ${HF_URL}\n` +
    `- GitHub (source of truth, validator, changelog): ${REPO}`,
  // Kaggle only accepts ids from its own tag vocabulary, and rejects the whole field otherwise,
  // so tags are added once by hand in the UI rather than guessed here.
  keywords: [],
};
fs.writeFileSync(path.join(DIST, 'kaggle', 'dataset-metadata.json'), JSON.stringify(kaggle, null, 2), 'utf8');
fs.writeFileSync(
  path.join(DIST, 'kaggle', 'README.md'),
  kaggle.description.replace(/^# What this is\n\n/, '') + `\n\nSource: ${REPO}\n`,
  'utf8');
for (const d of list) {
  fs.copyFileSync(path.join(ROOT, 'data', `${d.key}.csv`), path.join(DIST, 'kaggle', `${d.key}.csv`));
}

console.log(`zenodo metadata ok: ${list.length} datasets, ${TOTAL_ROWS} rows`);
console.log(`huggingface card ok: ${list.length} configs`);
console.log(`kaggle metadata ok: ${list.length} files staged`);
