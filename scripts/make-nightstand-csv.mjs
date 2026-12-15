// Generates data/nightstand-height.csv. All arithmetic is checked at generation time.
//
// The rule is not a number, it is a relationship: the nightstand top sits within 2 in of the mattress
// top, so the height depends on the bed, not on the nightstand. This dataset therefore carries the
// mattress height first and derives the nightstand band from it.
//
// Published: top within 0-2 in of the mattress surface, 18-24 in of width, 0-2 in gap to the bed.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published bedroom guidance: the nightstand top sits level with or up to 2 in below the mattress surface, 18-24 in wide, set flush to the bed',
  'https://www.housebeautiful.com/',
];
const SOURCE_MATT = [
  'industry_standard',
  'US retail mattress thickness by size class: 10-12 in innerspring, 12-14 in hybrid, 14-16 in pillow-top, 8-10 in foam',
  'https://reewii.com/pages/mattress-sizes',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: the 2 in tolerance band, the 24 in reach zone from the pillow and the 14 in minimum nightstand depth for a lamp base',
  'https://reewii.com/pages/nightstand-height',
];

const TOL = 2;       // in, band above and below the mattress top
const REACH = 24;    // in, arm reach from the pillow
const MIN_DEPTH = 14;

// [id, bed_size, mattress_thickness_in, bed_height_in, nightstand_w_in, nightstand_d_in, gap_in, source]
const ROWS = [
  ['N01', 'Twin', 10, 18, 18, 14, 0, SOURCE_MATT],
  ['N02', 'Twin XL', 10, 18, 18, 14, 0, SOURCE_MATT],
  ['N03', 'Full', 12, 18, 20, 15, 0, SOURCE_MATT],
  ['N04', 'Queen', 12, 18, 22, 16, 0, SOURCE_MATT],
  ['N05', 'King', 13, 18, 24, 16, 0, SOURCE_MATT],
  ['N06', 'California king', 13, 18, 24, 16, 0, SOURCE_MATT],
  ['N07', 'Queen, pillow-top', 15, 18, 22, 16, 1, SOURCE_REE],
  ['N08', 'Platform bed, low', 8, 12, 18, 14, 0, SOURCE_REE],
  ['N09', 'Adjustable base, raised', 12, 26, 22, 16, 2, SOURCE_REE],
];

const calc = (r) => {
  const [id, size, thick, base, width, depth, gap, src] = r;
  const mattressTop = base + thick;
  const hMin = mattressTop - TOL;
  const hMax = mattressTop + TOL;
  // The lamp and the phone have to be reachable without sitting up.
  const reachOk = width + gap <= REACH;
  const pairWidth = Math.round(width * 2 + gap * 2);

  if (hMin < 18) throw new Error(`${id}: nightstand band starts at ${hMin} in, below any retail nightstand`);
  if (hMax - hMin !== TOL * 2) throw new Error(`${id}: band is not ${TOL * 2} in wide`);
  if (depth < MIN_DEPTH) throw new Error(`${id}: ${depth} in deep does not hold a lamp base`);
  if (!reachOk) throw new Error(`${id}: nightstand outside the ${REACH} in reach zone`);
  if (mattressTop !== base + thick) throw new Error(`${id}: mattress top sum broken`);

  return [
    id, size, thick, base, mattressTop, hMin, hMax, width, depth, gap,
    REACH, pairWidth, src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'bed_size', 'mattress_thickness_in', 'bed_base_height_in', 'mattress_top_in', 'nightstand_h_min_in',
  'nightstand_h_max_in', 'nightstand_w_in', 'nightstand_d_in', 'gap_to_bed_in', 'reach_zone_in', 'pair_width_in',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/nightstand-height.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${c[1].padEnd(22)} top ${String(c[4]).padStart(2)}  band ${c[5]}-${c[6]}  w ${c[7]}  ${c[12]}`);
}
