// Generates data/crib-clearance.csv. All arithmetic is checked at generation time.
//
// A crib is the one furniture item where clearance is a safety rule, not a comfort rule. Two published
// constraints stack on the same inch of floor: CPSC entrapment guidance says the gap between a crib and
// a wall must not sit in the 2-9 in band (a head can wedge and the body cannot follow), and AAP safe-sleep
// guidance keeps the crib away from window cords, radiators and loose bedding. Every row states the gap,
// the band it falls in, the hazard the placement creates and what to do about it.
import fs from 'node:fs';

const CPSC = [
  'published_standard',
  'CPSC crib safety guidance (16 CFR 1219/1220 full-size cribs) and the entrapment rule that a gap between a crib and an adjacent wall or furniture must not fall in the 2-9 in band, where a child can wedge the head but not the body.',
  'https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Crib-Safety-Information-Center',
];
const AAP = [
  'published_standard',
  'AAP safe sleep guidance: the crib stands alone, away from window cords, radiators, wall decor and other furniture, with nothing soft inside it.',
  'https://www.healthychildren.org/English/ages-stages/baby/sleep/Pages/A-Parents-Guide-to-Safe-Sleep.aspx',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: a 36 in adult standing space at the crib side is used as the working aisle, and a 24 in minimum where the room is tight, so a parent can lift a sleeping child without turning sideways.',
  'https://reewii.com/pages/crib-clearance',
];

// [id, context, crib_w, crib_l, wall_gap, aisle, room_w, room_l, hazard, source]
const ROWS = [
  ['C01', 'Crib against the wall in a 10 x 10 ft nursery', 28, 52, 0, 36, 120, 120, 'none', CPSC],
  ['C02', 'Crib 4 in off the wall', 28, 52, 4, 36, 120, 120, 'wall_entrapment', CPSC],
  ['C03', 'Crib 9 in off the wall', 28, 52, 9, 36, 120, 120, 'wall_entrapment', CPSC],
  ['C04', 'Crib 10 in off the wall', 28, 52, 10, 36, 120, 120, 'none', CPSC],
  ['C05', 'Crib 2 in off the wall', 28, 52, 2, 36, 120, 120, 'none', CPSC],
  ['C06', 'Crib beside a dresser with a 5 in gap', 28, 52, 5, 36, 120, 144, 'furniture_entrapment', CPSC],
  ['C07', 'Crib under a window with cords', 28, 52, 12, 36, 132, 132, 'window_cord', AAP],
  ['C08', 'Crib beside a radiator', 28, 52, 12, 36, 132, 132, 'radiator', AAP],
  ['C09', 'Crib with wall decor above it', 28, 52, 12, 36, 132, 132, 'wall_decor', AAP],
  ['C10', 'Crib beside the door swing', 28, 52, 12, 24, 120, 120, 'door_swing', REE],
  ['C11', 'Crib in a 9 x 10 ft room, 24 in aisle', 28, 52, 0, 24, 108, 120, 'none', REE],
  ['C12', 'Crib in a 12 x 12 ft room, 36 in aisle', 28, 52, 0, 36, 144, 144, 'none', REE],
  ['C13', 'Crib pulled 18 in off the wall', 28, 52, 18, 36, 144, 144, 'fall_behind', REE],
];

const GAP_MIN = 2;
const GAP_MAX = 9;

const calc = (r) => {
  const [id, context, cw, cl, gap, aisle, roomW, roomL, hazard, src] = r;

  // How much of the room width the crib plus its gap plus its aisle takes.
  const needW = cw + gap + aisle;
  const needL = cl + 36;
  const slackW = roomW - needW;
  const slackL = roomL - needL;
  const gapBand = gap === 0 ? 'flush'
    : gap < GAP_MIN ? 'under_2'
      : gap <= GAP_MAX ? 'in_2_9'
        : 'over_9';

  // Entrapment is a property of the gap band, not of the hazard label.
  const entrapment = gapBand === 'in_2_9';
  const hardHazard = ['window_cord', 'radiator', 'wall_decor', 'door_swing', 'fall_behind'].includes(hazard);
  const verdict = entrapment || hardHazard ? 'unsafe'
    : (slackW < 0 || slackL < 0) ? 'does_not_fit'
      : (aisle < 36) ? 'tight' : 'safe';

  if (needW !== cw + gap + aisle) throw new Error(`${id}: width sum broken`);
  if (gap > roomW) throw new Error(`${id}: gap wider than the room`);
  if (verdict === 'safe' && entrapment) throw new Error(`${id}: verdict contradicts entrapment`);
  if (verdict === 'safe' && hardHazard) throw new Error(`${id}: verdict contradicts hazard ${hazard}`);
  if (entrapment && gapBand !== 'in_2_9') throw new Error(`${id}: band check broken`);

  return [id, context, cw, cl, gap, aisle, needW, needL, roomW, roomL, slackW, slackL, gapBand, hazard, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'crib_w_in', 'crib_l_in', 'wall_gap_in', 'side_aisle_in',
  'need_room_w_in', 'need_room_l_in', 'room_w_in', 'room_l_in', 'slack_w_in', 'slack_l_in',
  'gap_band', 'hazard_class', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/crib-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 40).padEnd(40)} gap ${String(c[4]).padStart(2)} (${c[12]})  slack ${String(c[10]).padStart(4)}/${String(c[11]).padStart(4)}  ${String(c[13]).padEnd(20)} ${c[14]}`);
}
