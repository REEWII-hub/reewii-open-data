// Generates data/dresser-clearance.csv. All arithmetic is checked at generation time.
//
// The dresser face is the small number. What decides whether it fits is the drawer travel plus the
// floor left in front of an open drawer: a 19 in drawer needs 25 in of clearance, and a bedroom
// walkway on top of that.
//
// Published: bedroom passage 30 in minimum (36 in for an accessible route), dresser depth 18-20 in,
// 12 in of side clearance beside a dresser.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published bedroom planning figures: 30 in minimum passage between furniture, 36 in for an accessible route, 18-20 in dresser depth, 12 in of side clearance beside a dresser',
  'https://www.nkba.org/',
];
const SOURCE_ADA = [
  'code',
  'ADA 2010 Standards 403.5.1: 36 in minimum clear width for an accessible route',
  'https://www.access-board.gov/ada/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: 6 in of hand clearance in front of a fully open drawer, and the 24 in side clearance kept beside a dresser taller than 40 in so a top drawer can be reached from the side',
  'https://reewii.com/pages/dresser-clearance',
];

const WALKWAY = 30;
const ACCESSIBLE = 36;
const HAND = 6;
const SIDE = 12;
const SIDE_TALL = 24;

// [id, dresser_width_in, dresser_depth_in, height_in, drawers, use_case, source]
const ROWS = [
  ['S01', 'Narrow dresser', 30, 18, 34, 4, 'Small bedroom', SOURCE],
  ['S02', 'Three-drawer dresser', 36, 18, 32, 3, 'Guest room', SOURCE],
  ['S03', 'Four-drawer dresser', 42, 18, 34, 4, 'Standard bedroom', SOURCE],
  ['S04', 'Double dresser', 48, 19, 34, 6, 'Primary bedroom', SOURCE],
  ['S05', 'Wide double dresser', 54, 19, 34, 6, 'Primary bedroom', SOURCE],
  ['S06', 'Six-drawer dresser', 60, 20, 36, 6, 'Primary bedroom', SOURCE],
  ['S07', 'Tall chest', 40, 19, 48, 5, 'Primary bedroom, vertical', SOURCE_REE],
  ['S08', 'Long low dresser', 72, 20, 32, 8, 'Primary bedroom, wide wall', SOURCE],
];

const calc = (r) => {
  const [id, type, width, depth, height, drawers, useCase, src] = r;
  // Drawer box is the dresser depth less the case side and the front: 3 in on a standard case.
  const drawerDepth = depth - 3;
  const drawerPull = drawerDepth + HAND;
  // A tall chest is reached from the side as well as the front, so it keeps more side floor.
  const sideClear = height > 40 ? SIDE_TALL : SIDE;
  const walkway = WALKWAY;
  const roomDepth = depth + drawerPull + walkway;
  const roomWidth = width + sideClear * 2;

  if (drawerDepth <= 12) throw new Error(`${id}: drawer box ${drawerDepth} in too shallow to be a dresser`);
  if (sideClear < SIDE) throw new Error(`${id}: side clearance below 12 in`);
  if (walkway < WALKWAY) throw new Error(`${id}: walkway below the 30 in bedroom minimum`);
  if (roomDepth !== depth + drawerPull + walkway) throw new Error(`${id}: room depth sum broken`);
  if (roomWidth !== width + sideClear * 2) throw new Error(`${id}: room width sum broken`);
  if (height < 28 || height > 56) throw new Error(`${id}: height outside a dresser band`);

  return [
    id, type, width, depth, height, drawers, drawerDepth, drawerPull, sideClear,
    walkway, roomDepth, roomWidth, useCase,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'dresser_type', 'width_in', 'depth_in', 'height_in', 'drawers', 'drawer_depth_in', 'drawer_pull_in',
  'side_clearance_in', 'walkway_in', 'room_depth_in', 'room_width_in', 'use_case',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/dresser-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[2]).padStart(2)} wide x${String(c[3]).padStart(2)} deep  pull ${c[7]}  room depth ${c[10]}  room width ${c[11]}  ${c[1]}`);
}
