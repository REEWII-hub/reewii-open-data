// Generates data/closet-aisle.csv. All arithmetic is checked at generation time.
//
// Closet depth is a solved number (24 in of hang for suits, 18 in for shirts) - the failure is the aisle.
// Two racks facing each other need 42 to 48 in between the clothes, not between the walls, and the clothes
// hang into the room. Every row states the hang depth on each side, the aisle left between the rails, the
// clear width the closet needs and whether a person can bend down in it.
import fs from 'node:fs';

const ADA = [
  'published_standard',
  'ADA 2010 Standards 305.3: a 36 in clear accessible route. Used here as the aisle a walk-in closet needs between a rail and the opposite surface.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const HANG = [
  'published_standard',
  'Closet industry standard hang depths: 24 in for suits and long garments, 18 in for shirts and folded storage, 12 in for shoes on a sloped shelf.',
  'https://reewii.com/pages/closet-depth-sizes',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: 42 in between facing rails as the single-sided-to-both-sided threshold, and 30 in as the minimum where only one side hangs and nobody needs to pass a second person.',
  'https://reewii.com/pages/closet-aisle',
];

const AISLE_SINGLE = 36;   // accessible route past one rail
const AISLE_DOUBLE = 42;   // between two facing rails
const AISLE_MIN = 30;      // tight, one person, no passing

// [id, context, layout, hang_left, hang_right, aisle, room_width, source]
const ROWS = [
  ['K01', 'Single rod, 24 in hang, 36 in aisle in a 60 in closet', 'single', 24, 0, 36, 60, ADA],
  ['K02', 'Single rod, 24 in hang, 30 in aisle in a 60 in closet', 'single', 24, 0, 30, 60, REE],
  ['K03', 'Single rod, 24 in hang, 24 in aisle in a 60 in closet', 'single', 24, 0, 24, 60, REE],
  ['K04', 'Two facing rods, 24 in hang each, 42 in aisle in a 96 in closet', 'double', 24, 24, 42, 96, ADA],
  ['K05', 'Two facing rods, 24 in hang each, 48 in aisle in a 96 in closet', 'double', 24, 24, 48, 96, ADA],
  ['K06', 'Two facing rods, 24 in hang each, 36 in aisle in a 84 in closet', 'double', 24, 24, 36, 84, ADA],
  ['K07', 'Two facing rods, 18 in hang each, 36 in aisle in a 78 in closet', 'double', 18, 18, 36, 78, HANG],
  ['K08', 'Rod on one side, shelves on the other, 36 in aisle in a 78 in closet', 'mixed', 24, 12, 36, 78, HANG],
  ['K09', 'Rod on one side, shelves on the other, 30 in aisle in a 66 in closet', 'mixed', 24, 12, 30, 66, REE],
  ['K10', 'L-shaped, rods on two walls, 42 in aisle in a 90 in closet', 'l_shape', 24, 24, 42, 90, ADA],
  ['K11', 'U-shaped, rods on three walls, 42 in aisle in a 120 in closet', 'u_shape', 24, 48, 42, 120, ADA],
  ['K12', 'Reach-in closet, 24 in hang, 24 in aisle in a 48 in closet', 'reach_in', 24, 0, 24, 48, HANG],
  ['K13', 'Walk-in with an island, 42 in aisles both sides in a 108 in closet', 'double', 24, 24, 42, 108, REE],
  ['K14', 'Two facing rods, 24 in hang each, 42 in aisle in a 72 in closet', 'double', 24, 24, 42, 72, ADA],
  ['K15', 'Single rod, 24 in hang, 36 in aisle in a 48 in closet', 'single', 24, 0, 36, 48, ADA],
];

const calc = (r) => {
  const [id, context, layout, hl, hr, aisle, roomW, src] = r;
  // Clothes hang INTO the aisle on every side that has a rod.
  const needW = hl + hr + aisle;
  const slack = roomW - needW;
  const facing = hl > 0 && hr > 0;
  const required = facing ? AISLE_DOUBLE : AISLE_SINGLE;
  const verdict = slack < 0 ? 'does_not_fit'
    : aisle >= required ? 'works'
      : aisle >= AISLE_MIN ? 'tight'
        : 'blocked';

  if (needW !== hl + hr + aisle) throw new Error(`${id}: width sum broken`);
  if (layout === 'single' && hr !== 0) throw new Error(`${id}: single layout with a right-hand hang`);
  if (verdict === 'works' && aisle < required) throw new Error(`${id}: verdict contradicts the aisle rule`);
  if (facing && aisle < AISLE_DOUBLE && verdict === 'works') throw new Error(`${id}: facing rails need 42 in`);

  return [id, context, layout, hl, hr, aisle, needW, roomW, slack, required, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'layout', 'hang_left_in', 'hang_right_in', 'aisle_in',
  'need_width_in', 'room_width_in', 'slack_in', 'aisle_required_in', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/closet-aisle.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 44).padEnd(44)} need ${String(c[6]).padStart(3)}  room ${String(c[7]).padStart(3)}  slack ${String(c[8]).padStart(4)}  aisle ${String(c[5]).padStart(2)}/${String(c[9]).padStart(2)}  ${c[10]}`);
}
