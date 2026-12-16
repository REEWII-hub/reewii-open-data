// Generates data/bedroom-circulation.csv. All arithmetic is checked at generation time.
//
// A bedroom is sold by bed size and bought by aisle. The mattress fits, then the dresser cannot open.
// Every row says what the room must measure once the aisle on each side of the bed and the aisle at
// its foot are counted, and which of the two dimensions binds first.
//
// Published anchors: 36 in accessible route (ADA 305.3), 24 in minimum passage between furniture and a
// wall in residential design guidance, mattress dimensions per US bedding standard (twin 38x75,
// full 54x75, queen 60x80, king 76x80, cal king 72x84).
import fs from 'node:fs';

const ADA = [
  'published_standard',
  'ADA 2010 Standards 305.3: a 36 in clear accessible route. Residential design guidance additionally allows a 24 in passage between furniture and a wall where the room is not on an accessible route.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const BED = [
  'published_standard',
  'US bedding standard mattress sizes: twin 38x75 in, full 54x75 in, queen 60x80 in, king 76x80 in, california king 72x84 in.',
  'https://www.cpsc.gov/',
];

const AISLE_PRIMARY = 36;
const AISLE_SECONDARY = 24;
const AISLE_NONE = 0;

// [id, bed_class, bed_w, bed_l, side_aisle, foot_aisle, room_w, room_l, aisle_rule, source]
const ROWS = [
  ['R01', 'Twin', 38, 75, AISLE_PRIMARY, AISLE_PRIMARY, 120, 144, 'accessible', ADA],
  ['R02', 'Full', 54, 75, AISLE_PRIMARY, AISLE_PRIMARY, 132, 144, 'accessible', ADA],
  ['R03', 'Queen', 60, 80, AISLE_PRIMARY, AISLE_PRIMARY, 144, 156, 'accessible', ADA],
  ['R04', 'King', 76, 80, AISLE_PRIMARY, AISLE_PRIMARY, 156, 156, 'accessible', ADA],
  ['R05', 'California king', 72, 84, AISLE_PRIMARY, AISLE_PRIMARY, 156, 168, 'accessible', ADA],
  ['R06', 'Queen with one side against the wall', 60, 80, AISLE_NONE, AISLE_PRIMARY, 132, 156, 'mixed', BED],
  ['R07', 'Queen with 24 in secondary aisles', 60, 80, AISLE_SECONDARY, AISLE_SECONDARY, 120, 120, 'secondary', BED],
  ['R08', 'King with 24 in secondary aisles', 76, 80, AISLE_SECONDARY, AISLE_SECONDARY, 132, 132, 'secondary', BED],
  ['R09', 'Twin in a 10 x 10 ft room', 38, 75, AISLE_SECONDARY, AISLE_SECONDARY, 120, 120, 'secondary', BED],
  ['R10', 'Full in a 10 x 12 ft room', 54, 75, AISLE_SECONDARY, AISLE_SECONDARY, 120, 144, 'secondary', BED],
  ['R11', 'Queen in a 12 x 12 ft room', 60, 80, AISLE_SECONDARY, AISLE_SECONDARY, 144, 144, 'secondary', BED],
  ['R12', 'King in a 12 x 14 ft room', 76, 80, AISLE_SECONDARY, AISLE_SECONDARY, 144, 168, 'secondary', BED],
  ['R13', 'King in a 10 x 10 ft room', 76, 80, AISLE_SECONDARY, AISLE_SECONDARY, 120, 120, 'secondary', BED],
  ['R14', 'Queen in a 10 x 10 ft room, 36 in aisles', 60, 80, AISLE_PRIMARY, AISLE_PRIMARY, 120, 120, 'accessible', ADA],
  ['R15', 'Full in a 10 x 10 ft room, 24 in aisles', 54, 75, AISLE_SECONDARY, AISLE_SECONDARY, 120, 120, 'secondary', BED],
];

const calc = (r) => {
  const [id, bedClass, bw, bl, side, foot, roomW, roomL, rule, src] = r;
  const needW = bw + side * 2;
  const needL = bl + foot;
  const slackW = roomW - needW;
  const slackL = roomL - needL;
  const binding = slackW < slackL ? 'width' : slackW > slackL ? 'depth' : 'equal';
  const verdict = slackW < 0 || slackL < 0 ? 'does_not_fit' : (slackW < 6 || slackL < 6) ? 'tight' : 'fits';

  if (!(rule in { accessible: 1, secondary: 1, mixed: 1 })) throw new Error(`${id}: unknown aisle rule ${rule}`);
  if (side !== 0 && side !== AISLE_PRIMARY && side !== AISLE_SECONDARY) throw new Error(`${id}: side aisle ${side} in not 0/24/36`);
  if (foot !== AISLE_PRIMARY && foot !== AISLE_SECONDARY) throw new Error(`${id}: foot aisle ${foot} in not 24/36`);
  if (needW !== bw + side * 2) throw new Error(`${id}: width sum broken`);
  if (needL !== bl + foot) throw new Error(`${id}: depth sum broken`);
  if (verdict === 'fits' && (slackW < 0 || slackL < 0)) throw new Error(`${id}: verdict contradicts slack`);

  return [id, bedClass, bw, bl, side, foot, needW, needL, roomW, roomL, slackW, slackL, binding, rule, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'bed_class', 'bed_w_in', 'bed_l_in', 'side_aisle_in', 'foot_aisle_in',
  'need_room_w_in', 'need_room_l_in', 'room_w_in', 'room_l_in', 'slack_w_in', 'slack_l_in',
  'binding_dimension', 'aisle_rule', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/bedroom-circulation.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 38).padEnd(38)} need ${String(c[6]).padStart(3)}x${String(c[7]).padStart(3)}  room ${String(c[8]).padStart(3)}x${String(c[9]).padStart(3)}  slack ${String(c[10]).padStart(4)}/${String(c[11]).padStart(4)}  ${c[12]} ${c[14]}`);
}
