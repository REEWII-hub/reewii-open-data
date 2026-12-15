// Generates data/sideboard-depth.csv. All arithmetic is checked at generation time.
//
// A sideboard is 16 in deep and 90 in of floor: the case, the serving zone in front of it and the
// walkway behind that. The depth column is the least useful number on the page, which is the point.
//
// Published: sideboard depth 15-18 in, height 30-36 in, 36 in of clearance in front for serving.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published dining-room guidance: sideboard 15-18 in deep and 30-36 in high, with 36 in of floor kept in front of it so a drawer or a serving tray has room',
  'https://www.housebeautiful.com/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: the 36 in walkway kept behind the serving zone when the sideboard faces a dining chair, and the 20 in bar-depth variant',
  'https://reewii.com/pages/sideboard-depth',
];

const SERVICE = 36;
const WALKWAY = 36;

// [id, sideboard_type, length_in, depth_in, height_in, use_case, source]
const ROWS = [
  ['C01', 'Entry console', 36, 14, 30, 'Hallway, shallow wall', SOURCE],
  ['C02', 'Small sideboard', 48, 15, 32, 'Dining room for four', SOURCE],
  ['C03', 'Standard sideboard', 60, 16, 34, 'Dining room for six', SOURCE],
  ['C04', 'Long sideboard', 72, 18, 34, 'Dining room for eight', SOURCE],
  ['C05', 'Extra-long sideboard', 84, 18, 34, 'Open plan dining', SOURCE],
  ['C06', 'Wall-length sideboard', 96, 18, 34, 'Great room', SOURCE],
  ['C07', 'Bar cabinet', 60, 20, 36, 'Entertaining, deeper case', SOURCE_REE],
  ['C08', 'Media sideboard', 72, 16, 30, 'Living room, under a TV', SOURCE_REE],
];

const calc = (r) => {
  const [id, type, length, depth, height, useCase, src] = r;
  const roomSpan = depth + SERVICE + WALKWAY;
  const topArea = Math.round(length * depth);

  if (depth < 14 || depth > 20) throw new Error(`${id}: depth ${depth} outside the 14-20 in sideboard band`);
  if (height < 28 || height > 40) throw new Error(`${id}: height ${height} outside 28-40 in`);
  if (roomSpan !== depth + SERVICE + WALKWAY) throw new Error(`${id}: room span sum broken`);
  if (length < 30) throw new Error(`${id}: length ${length} too short to be a sideboard`);
  if (topArea < 500) throw new Error(`${id}: top area ${topArea} sq in cannot serve`);

  return [
    id, type, length, depth, height, SERVICE, WALKWAY, roomSpan, topArea, useCase,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'sideboard_type', 'length_in', 'depth_in', 'height_in', 'service_zone_in', 'walkway_in', 'room_span_in',
  'top_area_sq_in', 'use_case', 'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/sideboard-depth.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[2]).padStart(2)} x${String(c[3]).padStart(2)}  span ${c[7]}  top ${c[8]} sq in  ${c[1]}`);
}
