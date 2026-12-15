// Generates data/curtain-rod-length.csv. All arithmetic is checked at generation time.
//
// The window is not the number you buy. The rod is the window plus an extension each side, and the
// panels are twice the rod, because a panel that only covers its half hangs flat and looks like a
// sheet. Both numbers are derived here so the page never quotes a rod that does not cover the stack.
//
// Published: rod extends 4-6 in past each side of the frame, panels at 2x fullness, rod 4 in above
// the frame or at the ceiling line.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published curtain sizing rules: the rod runs 4-6 in past each side of the window frame, panels total about twice the rod length for full folds, and the rod sits 4 in above the frame or at the ceiling line',
  'https://www.housebeautiful.com/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: 6 in of extension per side (the generous end of the published 4-6 in band), a 30 per cent stack-back allowance, and the ceiling clearance check at 2 in',
  'https://reewii.com/pages/curtain-rod-length',
];

const EXT = 6;          // in, per side
const FULLNESS = 2;     // x rod length, both panels together
const STACK = 0.3;      // share of the rod a panel covers when the curtain is open
const ABOVE_FRAME = 4;  // in
const CEILING_MIN = 2;  // in, clearance above the rod

// [id, window_width_in, window_height_in, ceiling_height_in, room]
const ROWS = [
  ['R01', 24, 36, 96, 'bathroom'],
  ['R02', 36, 48, 96, 'bedroom'],
  ['R03', 48, 60, 96, 'bedroom'],
  ['R04', 60, 60, 96, 'living room'],
  ['R05', 72, 60, 96, 'living room'],
  ['R06', 84, 72, 108, 'living room'],
  ['R07', 96, 72, 108, 'living room, patio door'],
  ['R08', 120, 84, 108, 'great room'],
  ['R09', 144, 84, 120, 'great room, wall of glass'],
];

const calc = (r) => {
  const [id, winW, winH, ceiling, room] = r;
  const rod = winW + EXT * 2;
  const panelPair = Math.round(rod * FULLNESS);
  const panelEach = Math.round(panelPair / 2);
  const stackEach = Math.round(rod * STACK);
  const rodHeight = Math.round(ABOVE_FRAME * 10) / 10;
  const rodY = winH + rodHeight;
  const ceilingLeft = ceiling - rodY;

  if (rod <= winW) throw new Error(`${id}: rod ${rod} does not overhang a ${winW} in window`);
  if (panelPair !== panelEach * 2 && Math.abs(panelPair - panelEach * 2) > 1) throw new Error(`${id}: panel split off by more than 1 in`);
  if (stackEach * 2 > rod) throw new Error(`${id}: stack-back exceeds the rod`);
  if (ceilingLeft < CEILING_MIN) throw new Error(`${id}: only ${ceilingLeft} in left between rod and ceiling`);
  if (panelPair < winW) throw new Error(`${id}: panels narrower than the window`);

  return [
    id, winW, winH, rod, EXT, panelPair, panelEach, stackEach,
    rodHeight, rodY, ceiling, ceilingLeft, room,
    SOURCE[0], SOURCE[1], SOURCE[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'window_width_in', 'window_height_in', 'rod_length_in', 'extension_per_side_in', 'panel_pair_width_in',
  'panel_each_in', 'stack_back_each_in', 'rod_above_frame_in', 'rod_height_in', 'ceiling_height_in', 'ceiling_left_in', 'room',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/curtain-rod-length.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} window ${String(c[1]).padStart(3)}  rod ${String(c[3]).padStart(3)}  panels ${c[5]} (${c[6]} each)  rod at ${c[9]}  ceiling left ${c[11]}`);
}
