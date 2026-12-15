// Appends Datasets 9-16 to SOURCES.md and bumps CITATION.cff to 2.0.0.
import fs from 'node:fs';

const SECTIONS = [
  [9, 'Kitchen island aisle', 'kitchen-island-aisle', `## \`published_standard\` — NKBA aisles and door projections (8 rows)

**Source:** NKBA kitchen planning guidelines: 42 in work aisle for one cook, 48 in for two cooks, 36 in where the aisle is passage only. Appliance door projections (24 in dishwasher or oven, 36 in fridge) are published figures too.

## \`reewii_standard\` — seat depth, standing room, passage (2 rows)

| Constant | Value | Basis |
| --- | --- | --- |
| Seat depth behind an overhang | 32 in | A stool plus a seated person; the published guidance stops at the overhang |
| Standing room beside an open appliance door | 12 in | A person at the open door, measured from the door edge |
| Passage behind occupied stools | 16 in | Kept on top of the seat zone, not inside it |

## Arithmetic

\`\`\`
seat_zone_in = overhang_in + 32
room_span_in = aisle_work_in + aisle_other_in + island_depth_in
\`\`\``],
  [10, 'Desk & chair clearance', 'desk-chair-clearance', `## \`published_standard\` — desk ergonomics (7 rows)

**Source:** published ergonomic desk sizing: 24 in minimum and 30 in working depth, 30 in of width per seated person, 36 in of chair pull-out, 36 in of passage behind the chair, 29-30 in seated height.

## \`reewii_standard\` — the 6 in, and the sit-stand band (1 row)

Ours: 6 in added to the chair pull-out so a chair back does not touch the wall, and the 28-48 in sit-stand travel.

## Arithmetic

\`\`\`
chair_pull_in = 36 + 6
room_depth_in = depth_in + chair_pull_in + walkway_in
\`\`\``],
  [11, 'Bookshelf depth', 'bookshelf-depth', `## \`published_standard\` — book trim widths (5 rows)

**Source:** published book trim sizes measured across the spine: mass-market paperback 4.25 in, trade paperback 5.5, hardcover 6.5, art and oversize 9 or more.

## \`code\` — the aisle (carried as a column)

**Source:** ADA 2010 Standards 403.5.1. 36 in clear width for an accessible route in front of the unit. No row is tagged \`code\`, because the aisle is a column rather than a row: it applies to every shelf.

## \`reewii_standard\` — clearance and turning aisle (5 rows)

Ours: 1 in behind the deepest item, and a 42 in turning aisle in front of a unit deeper than 11 in.

## Arithmetic

\`\`\`
used_depth_in  = deepest_item_in + 1
depth_waste_in = interior_depth_in − used_depth_in
room_depth_in  = interior_depth_in + aisle_in
\`\`\``],
  [12, 'Curtain rod & panel', 'curtain-rod-length', `## \`published_standard\` — every row (9 rows)

**Source:** published curtain sizing rules: rod 4-6 in past each side of the frame, panels about twice the rod length, rod 4 in above the frame or at the ceiling line. This dataset takes the generous end of the band (6 in) and says so.

## Arithmetic

\`\`\`
rod_length_in       = window_width_in + 2 × extension_per_side_in
panel_pair_width_in = rod_length_in × 2
rod_height_in       = window_height_in + 4
ceiling_left_in     = ceiling_height_in − rod_height_in
\`\`\`

The build refuses a row with less than 2 in between rod and ceiling, which is how the low-ceiling case is caught.`],
  [13, 'Dresser clearance', 'dresser-clearance', `## \`published_standard\` — bedroom planning (7 rows)

**Source:** published bedroom figures: 30 in minimum passage, 18-20 in dresser depth, 12 in of side clearance beside a dresser.

## \`code\` — the accessible route (carried as a column)

ADA 2010 Standards 403.5.1, 36 in, where the bedroom is on an accessible route. The 30 in column is the residential passage.

## \`reewii_standard\` — hand clearance and the tall chest (1 row)

| Constant | Value | Basis |
| --- | --- | --- |
| Hand clearance in front of an open drawer | 6 in | A hand on the drawer front, not just the box |
| Side clearance beside a chest above 40 in | 24 in | The top drawer is opened from the side |

## Arithmetic

\`\`\`
drawer_depth_in = depth_in − 3
drawer_pull_in  = drawer_depth_in + 6
room_depth_in   = depth_in + drawer_pull_in + walkway_in
room_width_in   = width_in + side_clearance_in × 2
\`\`\``],
  [14, 'Nightstand height', 'nightstand-height', `## \`industry_standard\` — mattress thickness (6 rows)

**Source:** US retail mattress thickness by size class: 10-12 in innerspring, 12-14 in hybrid, 14-16 in pillow-top, 8-10 in foam. Thickness moves the band more than bed size does.

## \`published_standard\` + \`reewii_standard\`

Published: the nightstand top sits within 0-2 in of the mattress surface, 18-24 in wide, flush to the bed. Ours: the 2 in band itself, the 24 in reach zone from the pillow, and the 14 in minimum depth for a lamp base.

## Arithmetic

\`\`\`
mattress_top_in     = bed_base_height_in + mattress_thickness_in
nightstand_h_min_in = mattress_top_in − 2
nightstand_h_max_in = mattress_top_in + 2
pair_width_in       = nightstand_w_in × 2 + gap_to_bed_in × 2
\`\`\`

No row is tagged \`published_standard\` on its own: the band is derived from the mattress, which is the published part.`],
  [15, 'Sideboard depth', 'sideboard-depth', `## \`published_standard\` — dining-room guidance (6 rows)

**Source:** published dining-room guidance: sideboard 15-18 in deep and 30-36 in high, with 36 in of floor in front for serving.

## \`reewii_standard\` — walkway, bar depth, top area (2 rows)

Ours: the 36 in walkway behind the serving zone, the 20 in bar-cabinet depth, and the top-area check that rejects a unit too small to serve from.

## Arithmetic

\`\`\`
room_span_in   = depth_in + service_zone_in + walkway_in
top_area_sq_in = length_in × depth_in
\`\`\``],
  [16, 'Wall art hanging height', 'wall-art-height', `## \`published_standard\` — two rules (6 rows)

**Source:** published gallery and hanging guidance: centre at 57-60 in above the floor, 6-8 in of wall between the art and the furniture below it, artwork 2/3 to 3/4 the width of that furniture.

## \`reewii_standard\` — the tie-breaker (4 rows)

Ours: the 57 in museum centre used where no furniture binds, and the 10 in maximum gap above a headboard.

## Arithmetic

\`\`\`
center_height_in = furniture_top_in + gap_in + art_height_in / 2   (furniture rule)
center_height_in = 57                                              (museum rule)
drift_in         = center_height_in − 57
art_w_min_in     = furniture_width_in × 2 / 3
\`\`\`

Every row says which rule binds. The drift column exists so a reader can see how far a furniture rule departs from eye level instead of being told one number.`],
];

const p = 'SOURCES.md';
let md = fs.readFileSync(p, 'utf8');
const body = SECTIONS.map(([n, name, file, text]) => `# Dataset ${n} — ${name} (\`data/${file}.csv\`)

${text}`).join('\n\n---\n\n');

if (!md.includes('# Dataset 9 —')) {
  md = md.replace('# Change log', `${body}\n\n---\n\n# Change log`);
}

const logRows = SECTIONS.map(([n, name, , text]) => {
  const rows = (text.match(/\((\d+) rows\)/) || [, ''])[1];
  return `| 1.0.0 | 2026-12-15 | ${name}: first release, ${rows} rows |`;
}).join('\n');
md = md.replace(/(\| 1\.0\.0 \| 2026-12-15 \| TV size and viewing distance[^\n]*\n)/, `$1${logRows}\n`);
fs.writeFileSync(p, md, 'utf8');

// CITATION
let c = fs.readFileSync('CITATION.cff', 'utf8');
c = c.replace(/abstract: >-[\s\S]*?type: dataset/, `abstract: >-
  Sixteen interoperating datasets for US home furnishing and layout: furniture clearances, mattress
  sizes, sofa seats, dining tables, closet depth, rug sizes, coffee tables, TV viewing distance,
  kitchen island aisles, desk clearance, bookshelf depth, curtain rods, dresser clearance, nightstand
  height, sideboard depth and wall art height. Every row is tagged as an industry figure, US
  accessibility code, US federal regulation, a published rule, or a ReeWii editorial standard, with a
  source link and a date last verified.
type: dataset`);
c = c.replace(/version: 1\.4\.0/, 'version: 2.0.0');
fs.writeFileSync('CITATION.cff', c, 'utf8');

console.log(`sources datasets=${(md.match(/^# Dataset \d+/gm) || []).length} log=$((md.match(/^\| 1\.0\.0 \| 2026-12-15/gm) || []).length}`);
console.log(`citation version=${(c.match(/version: ([\d.]+)/) || [, ''])[1]}`);
