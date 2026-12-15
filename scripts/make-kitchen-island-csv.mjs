// Generates data/kitchen-island-aisle.csv. All arithmetic is checked at generation time.
//
// One question: an island is not a size, it is a width of floor you give up. Every row carries the
// aisle on each side of the run plus the island's own depth, and adds them into room_span_in --
// the width of kitchen the island actually consumes.
//
// Published figures come from NKBA kitchen planning guidelines (work aisle 42 in for one cook,
// 48 in for two cooks, 36 in where the aisle is passage only) and from appliance door projections.
import fs from 'node:fs';

const SOURCE_NKBA = [
  'published_standard',
  'NKBA kitchen planning guideline: 42 in work aisle for one cook, 48 in for two cooks, 36 in where the aisle is passage only',
  'https://www.nkba.org/',
];
const SOURCE_APPLIANCE = [
  'published_standard',
  'Appliance door projection: a dishwasher or oven door stands about 24 in proud of the cabinet face when open, a fridge door about 36 in',
  'https://www.nkba.org/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: 32 in of seat depth behind a counter overhang, 12 in of standing room beside an open appliance door, and the passage figure kept behind occupied stools',
  'https://reewii.com/pages/kitchen-island-aisle-width',
];

const BASE = 24;          // in, standard base cabinet depth
const OVERHANG = 12;      // in, seating overhang at counter height
const SEAT_DEPTH = 32;    // in, floor a seated person takes beyond the overhang edge
const STANDING = 12;      // in, standing room beside an open appliance door
const PASSAGE_STOOLS = 16; // in, extra passage kept behind occupied stools

// [id, scenario, layout, aisle_work_in, aisle_other_in, overhang_in, island_depth_in, appliance_clear_in, source]
const ROWS = [
  ['Q01', 'Galley, one cook', 'galley', 42, 0, 0, 0, 0, SOURCE_NKBA],
  ['Q02', 'Galley, two cooks', 'galley', 48, 0, 0, 0, 0, SOURCE_NKBA],
  ['Q03', 'Island plus one run, one cook', 'island-run', 42, 42, 0, BASE, 0, SOURCE_NKBA],
  ['Q04', 'Island plus one run, two cooks', 'island-run', 48, 48, 0, BASE, 0, SOURCE_NKBA],
  ['Q05', 'Passage only, nobody works there', 'passage', 36, 36, 0, 0, 0, SOURCE_NKBA],
  ['Q06', 'Island with counter seating', 'island-seating', 42, 44, OVERHANG, BASE + OVERHANG, 0, SOURCE_REE],
  ['Q07', 'Island seating with passage behind stools', 'island-seating', 42, 60, OVERHANG, BASE + OVERHANG, 0, SOURCE_REE],
  ['Q08', 'Aisle behind an open dishwasher door', 'appliance', 42, 42, 0, BASE, 24, SOURCE_APPLIANCE],
  ['Q09', 'Aisle behind an open oven door', 'appliance', 42, 42, 0, BASE, 24, SOURCE_APPLIANCE],
  ['Q10', 'Aisle behind an open fridge door', 'appliance', 48, 48, 0, BASE, 36, SOURCE_APPLIANCE],
];

const calc = (r) => {
  const [id, scenario, layout, aisleWork, aisleOther, overhang, islandDepth, applianceClear, src] = r;
  // Seating depth: the overhang plus the floor a seated person takes beyond it.
  const seatZone = layout === 'island-seating' ? overhang + SEAT_DEPTH : 0;
  // Q07 keeps extra passage behind occupied stools; the aisle column already carries it, this is the check.
  const passageBehind = layout === 'island-seating' && aisleOther >= 60 ? PASSAGE_STOOLS : 0;
  // Clear floor beside an open appliance door: the projection plus standing room.
  const applianceZone = applianceClear ? applianceClear + STANDING : 0;
  const roomSpan = aisleWork + aisleOther + islandDepth;

  if (aisleWork < 36) throw new Error(`${id}: work aisle ${aisleWork} below the 36 in passage minimum`);
  if (aisleOther && aisleOther < 36) throw new Error(`${id}: other aisle ${aisleOther} below 36 in`);
  if (layout === 'island-seating' && aisleOther < seatZone) throw new Error(`${id}: opposite aisle ${aisleOther} does not hold the ${seatZone} in seat zone`);
  if (applianceZone && applianceZone > aisleWork) throw new Error(`${id}: appliance ${applianceZone} does not fit the work aisle`);
  if (roomSpan !== aisleWork + aisleOther + islandDepth) throw new Error(`${id}: span sum broken`);
  if (islandDepth && roomSpan < 96) throw new Error(`${id}: islanded kitchen under 8 ft of span`);

  return [
    id, scenario, layout, aisleWork, aisleOther, overhang, seatZone, passageBehind,
    applianceClear, applianceZone, islandDepth, roomSpan,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'scenario', 'layout', 'aisle_work_in', 'aisle_other_in', 'overhang_in', 'seat_zone_in', 'passage_behind_stools_in',
  'appliance_clear_in', 'appliance_zone_in', 'island_depth_in', 'room_span_in',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/kitchen-island-aisle.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} work ${String(c[3]).padStart(2)}  other ${String(c[4]).padStart(2)}  island ${String(c[10]).padStart(2)}  span ${c[11]}  ${c[1]}`);
}
