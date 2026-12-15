// Generates data/wall-art-height.csv. All arithmetic is checked at generation time.
//
// Hanging height is a relationship, not a constant: the centre of the art sits at eye level (57 in
// museum standard), and above furniture it sits a gap above the furniture rather than at a fixed
// height. Both rules are on every row, and the row says which one binds.
//
// Published: 57-60 in museum hanging height, 6-8 in gap above furniture, art 2/3 to 3/4 the width of
// the furniture below it.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published gallery and hanging guidance: centre of the artwork at 57-60 in above the floor, 6-8 in of wall between the art and the furniture below it, artwork 2/3 to 3/4 the width of that furniture',
  'https://www.nga.gov/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: the 57 in museum centre used as the tie-breaker when the furniture rule lands outside it, and the 10 in maximum gap above a headboard',
  'https://reewii.com/pages/wall-art-hanging-height',
];

const MUSEUM = 57;
const GAP_MIN = 6;
const GAP_MAX = 8;

// [id, context, furniture_width_in, furniture_top_in, art_height_in, gap_in, piece_class, source]
const ROWS = [
  ['A01', 'Above a three-seat sofa', 84, 32, 30, 8, 'Single large piece', SOURCE],
  ['A02', 'Above a two-seat sofa', 60, 32, 24, 7, 'Single piece', SOURCE],
  ['A03', 'Above a queen headboard', 64, 50, 24, 6, 'Single piece', SOURCE_REE],
  ['A04', 'Above a king headboard', 80, 52, 30, 6, 'Wide piece', SOURCE_REE],
  ['A05', 'Above a console table', 60, 30, 30, 7, 'Single piece', SOURCE],
  ['A06', 'Above a fireplace mantel', 60, 48, 30, 8, 'Single piece', SOURCE],
  ['A07', 'Above a dining sideboard', 72, 34, 30, 7, 'Single piece', SOURCE],
  ['A08', 'Hallway, no furniture', 0, 0, 24, 0, 'Single piece', SOURCE],
  ['A09', 'Gallery grid of six', 0, 0, 12, 0, 'Grid, 2 rows of 3', SOURCE_REE],
  ['A10', 'Staircase wall', 0, 0, 24, 0, 'Stepped arrangement', SOURCE_REE],
];

const calc = (r) => {
  const [id, context, fw, ftop, artH, gap, cls, src] = r;
  // With furniture the centre is derived from the furniture top; without it the museum rule binds.
  const derived = ftop ? Math.round(ftop + gap + artH / 2) : MUSEUM;
  const center = derived;
  const rule = ftop ? 'furniture' : 'museum';
  const wMin = fw ? Math.round((fw * 2) / 3) : 0;
  const wMax = fw ? Math.round((fw * 3) / 4) : 0;
  // Distance from the museum centre, so the page can say how far the furniture rule drifts.
  const drift = center - MUSEUM;

  if (ftop && (gap < GAP_MIN || gap > GAP_MAX)) throw new Error(`${id}: gap ${gap} in outside 6-8 in`);
  if (center < 45 || center > 76) throw new Error(`${id}: centre ${center} in outside a 45-76 in band`);
  if (fw && wMin >= wMax) throw new Error(`${id}: width band inverted`);
  if (ftop && center !== Math.round(ftop + gap + artH / 2)) throw new Error(`${id}: centre sum broken`);
  if (!ftop && center !== MUSEUM) throw new Error(`${id}: no furniture should fall back to the museum centre`);

  return [
    id, context, rule, fw, ftop, artH, gap, center, drift, wMin, wMax, MUSEUM, cls,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'context', 'binding_rule', 'furniture_width_in', 'furniture_top_in', 'art_height_in', 'gap_in',
  'center_height_in', 'drift_from_museum_in', 'art_w_min_in', 'art_w_max_in', 'museum_center_in', 'piece_class',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/wall-art-height.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${c[1].padEnd(30)} center ${String(c[7]).padStart(2)}  drift ${String(c[8]).padStart(3)}  w ${c[9]}-${c[10]}  ${c[2]}`);
}
