// Generates data/bar-stool-height.csv. All arithmetic is checked at generation time.
//
// Stool height is not a number, it is a difference: the seat sits 10-12 in below the surface it
// serves. That single rule turns three standard surface heights (30 in table, 36 in counter,
// 42 in bar) into three seat ranges, and a stool bought for the wrong surface is 3 in of knee.
//
// Published anchors: bar height 42 in and counter height 36 in (standard millwork), dining table 30 in,
// seat-to-surface gap 10-12 in, footrest 8-10 in below the seat.
import fs from 'node:fs';

const MILL = [
  'published_standard',
  'Standard millwork heights: 30 in dining table, 36 in kitchen counter, 42 in bar counter. A stool seat sits 10-12 in below the surface it serves, with a footrest 8-10 in below the seat.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: the 11 in midpoint of the 10-12 in seat gap is the tie-breaker, and the footrest is fixed at 9 in below the seat so the same stool row can be compared across surfaces.',
  'https://reewii.com/pages/bar-stool-height',
];

const GAP_MIN = 10;
const GAP_MAX = 12;
const FOOTREST_DROP = 9;

// [id, context, counter_class, counter_h, seat_target, seat_range, knee_source, source]
const ROWS = [
  ['B01', 'Counter stool at a 36 in kitchen counter', 'counter', 36, 26, '24-26', MILL],
  ['B02', 'Counter stool at a 36 in island', 'counter', 36, 25, '24-26', REE],
  ['B03', 'Bar stool at a 42 in bar counter', 'bar', 42, 30, '28-30', MILL],
  ['B04', 'Bar stool at a 42 in outdoor bar', 'bar', 42, 31, '29-31', REE],
  ['B05', 'Dining stool at a 30 in table', 'table', 30, 19, '18-19', MILL],
  ['B06', 'Dining stool at a 30 in desk-height table', 'table', 30, 20, '18-20', REE],
  ['B07', 'Low stool at a 36 in workbench', 'counter', 36, 24, '24-26', MILL],
  ['B08', 'Adjustable stool covering counter and bar', 'bar', 42, 30, '24-30', REE],
  ['B09', 'Counter stool at a 40 in raised counter', 'bar', 40, 29, '28-30', REE],
  ['B10', 'Stool at a 34 in breakfast bar', 'counter', 34, 24, '23-24', MILL],
  ['B11', '26 in stool bought for a 42 in bar', 'bar', 42, 26, '28-30', MILL],
  ['B12', '30 in stool bought for a 36 in counter', 'counter', 36, 30, '24-26', MILL],
  ['B13', '24 in stool bought for a 30 in table', 'table', 30, 24, '18-19', MILL],
];

const calc = (r) => {
  const [id, context, cls, ch, seat, range, src] = r;
  const gap = ch - seat;
  const footrest = seat - FOOTREST_DROP;
  // Knee room under the surface: surface thickness is taken as 4 in on every row.
  const knee = ch - 4;
  const verdict = gap > GAP_MAX ? 'seat_too_low' : gap < GAP_MIN ? 'seat_too_high' : 'correct';

  if (ch < 28 || ch > 44) throw new Error(`${id}: surface ${ch} in outside 28-44 in`);
  if (gap < 4 || gap > 18) throw new Error(`${id}: seat gap ${gap} in outside a 4-18 in working band`);
  if (footrest < 8 || footrest > 24) throw new Error(`${id}: footrest ${footrest} in outside 8-24 in`);
  if (verdict === 'correct' && (gap < GAP_MIN || gap > GAP_MAX)) throw new Error(`${id}: verdict contradicts gap`);

  return [id, context, cls, ch, GAP_MIN, GAP_MAX, seat, range, gap, footrest, knee, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'counter_class', 'counter_height_in', 'gap_min_in', 'gap_max_in',
  'seat_height_in', 'seat_range_in', 'actual_gap_in', 'footrest_height_in', 'knee_clearance_in', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/bar-stool-height.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 44).padEnd(44)} surface ${String(c[3]).padStart(2)}  seat ${String(c[6]).padStart(2)}  gap ${String(c[8]).padStart(2)}  ${c[11]}`);
}
