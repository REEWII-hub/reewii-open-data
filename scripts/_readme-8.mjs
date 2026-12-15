// Adds the eight 2026-12-15 datasets to README.md (table rows, totals, one section each).
import fs from 'node:fs';

const SECTIONS = [
  ['Kitchen island aisle', 'kitchen-island-aisle-width', 'kitchen-island-aisle', 10, `How much kitchen width an island costs: the working aisle on each side, the seating overhang, the clearance an open appliance door needs, and the room span the three add up to.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | NKBA aisle figures and published appliance door projections | 8 |
| \`reewii_standard\` | Seat depth behind an overhang, standing room beside an open door, passage behind stools | 2 |

\`\`\`
seat_zone_in  = overhang_in + 32          (12 in overhang at counter height)
room_span_in  = aisle_work_in + aisle_other_in + island_depth_in
\`\`\`

A kitchen with an island on one side needs **108 in** run to run for one cook, **120 in** for two, **122 in** once the island seats people, and **138 in** if others walk behind the stools.`],
  ['Desk & chair clearance', 'desk-chair-clearance', 'desk-chair-clearance', 8, `The floor a desk costs: desk depth, the chair pull-out and the walkway behind the chair.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | 24/30 in desk depth, 30 in per person, 36 in pull-out, 36 in passage | 7 |
| \`reewii_standard\` | 6 in added to the pull-out; the sit-stand height band | 1 |

\`\`\`
chair_pull_in  = 36 + 6
room_depth_in  = depth_in + chair_pull_in + walkway_in
\`\`\`

A 48 in desk costs **102 in** of floor; 30 in of desk depth makes it **108 in**. The desk is a third of the footprint.`],
  ['Bookshelf depth', 'bookshelf-depth-sizes', 'bookshelf-depth', 10, `Shelf depth by what stands on the shelf, with the depth nobody uses.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | Book trim widths across the spine | 5 |
| \`code\` | ADA 2010 403.5.1, 36 in accessible route | 0 (carried as the aisle column) |
| \`reewii_standard\` | 1 in behind the deepest item; 42 in turning aisle in front of deep units | 5 |

\`\`\`
used_depth_in   = deepest_item_in + 1
depth_waste_in  = interior_depth_in − used_depth_in
room_depth_in   = interior_depth_in + aisle_in
\`\`\`

A 10 in bookcase uses **7.5 in** for hardcovers and wastes **2.5 in**; a 15 in ladder shelf wastes **7.5 in** of every row.`],
  ['Curtain rod & panel', 'curtain-rod-length', 'curtain-rod-length', 9, `Rod length, panel width and the ceiling check for nine window widths.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | 4-6 in extension per side, panels at 2x the rod, rod 4 in above the frame | 9 |

\`\`\`
rod_length_in        = window_width_in + 2 × extension_per_side_in
panel_pair_width_in  = rod_length_in × 2
rod_height_in        = window_height_in + rod_above_frame_in
\`\`\`

A 60 in window takes a **72 in rod** and **144 in of fabric** (72 in per panel); a 144 in window takes **156 in** and **312 in**.`],
  ['Dresser clearance', 'dresser-clearance', 'dresser-clearance', 8, `The open drawer, not the closed case.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | 30 in passage, 18-20 in case depth, 12 in side clearance | 7 |
| \`reewii_standard\` | 6 in of hand clearance in front of an open drawer; 24 in beside a chest above 40 in | 1 |

\`\`\`
drawer_depth_in = depth_in − 3
drawer_pull_in  = drawer_depth_in + 6
room_depth_in   = depth_in + drawer_pull_in + walkway_in
room_width_in   = width_in + side_clearance_in × 2
\`\`\`

A 48 in dresser costs **71 in** of room depth and **72 in** of wall.`],
  ['Nightstand height', 'nightstand-height', 'nightstand-height', 9, `Height is a band, not a number: the top sits within 2 in of the mattress surface.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`industry_standard\` | US retail mattress thickness by size class | 6 |
| \`reewii_standard\` | The 2 in band, the 24 in reach zone, the 14 in lamp depth | 3 |

\`\`\`
mattress_top_in     = bed_base_height_in + mattress_thickness_in
nightstand_h_min_in = mattress_top_in − 2
nightstand_h_max_in = mattress_top_in + 2
\`\`\`

A standard queen gives **28-32 in**; a pillow-top **31-35 in**; a raised adjustable base **36-40 in**.`],
  ['Sideboard depth', 'sideboard-depth', 'sideboard-depth', 8, `A 16 in case and 88 in of floor.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | 15-18 in depth, 30-36 in height, 36 in of serving floor | 6 |
| \`reewii_standard\` | 36 in walkway, the 20 in bar depth, the top-area check | 2 |

\`\`\`
room_span_in    = depth_in + service_zone_in + walkway_in
top_area_sq_in  = length_in × depth_in
\`\`\`

A 60 in sideboard costs **88 in** of floor; a wall-length unit gives **1,728 sq in** of serving surface.`],
  ['Wall art hanging height', 'wall-art-hanging-height', 'wall-art-height', 10, `Two rules on every row: the 57 in museum centre and the furniture gap.
| \`source_type\` | Meaning | Count |
| --- | --- | --- |
| \`published_standard\` | 57-60 in centre, 6-8 in gap, art at 2/3 to 3/4 the furniture width | 6 |
| \`reewii_standard\` | 57 in as the tie-breaker; 10 in maximum gap above a headboard | 4 |

\`\`\`
center_height_in = furniture_top_in + gap_in + art_height_in / 2      (furniture rule)
center_height_in = 57                                                 (museum rule)
art_w_min_in     = furniture_width_in × 2 / 3
\`\`\`

Over an 84 in sofa the centre lands at **55 in**; over a king headboard at **73 in**; on a bare wall at **57 in**.`],
];

const p = 'README.md';
let md = fs.readFileSync(p, 'utf8');

// 1. table rows
const lastRow = '| Coffee table size & room fit | 10 | <https://reewii.com/pages/coffee-table-sizes> | `data/coffee-table-room.csv` / `.json` |';
const rows = SECTIONS.map(([name, page, file, n]) => `| ${name} | ${n} | <https://reewii.com/pages/${page}> | \`data/${file}.csv\` / \`.json\` |`).join('\n');
if (!md.includes('kitchen-island-aisle.csv')) {
  md = md.replace(lastRow, `${lastRow}
| TV size & viewing distance | 8 | <https://reewii.com/pages/tv-size-viewing-distance> | \`data/tv-viewing-distance.csv\` / \`.json\` |
${rows}`);
} else {
  console.log('table already has the new rows');
}

// 2. totals line
md = md.replace(/All (seven|eight) are v1\.0\.0, last verified 2026-12-15 — \d+ rows in total\./,
  'All sixteen are v1.0.0, last verified 2026-12-15 — 170 rows in total.');

// 3. sections, inserted before "## How it is built"
const body = SECTIONS.map(([name, , , n, text], i) => `## ${9 + i}. ${name} (v1.0.0, ${n} rows)

${text}
`).join('\n---\n\n');
if (!md.includes('## 9. Kitchen island aisle')) {
  md = md.replace('## How it is built', `${body}\n---\n\n## How it is built`);
}

fs.writeFileSync(p, md, 'utf8');
console.log(`README rows=${(md.match(/^\| /gm) || []).length} sections=${(md.match(/^## \d+\./gm) || []).length}`);
