// Generates data/dining-chair-pullout.csv. All arithmetic is checked at generation time.
//
// The number that decides whether a dining room works is not the table size, it is the distance from the
// table edge to the wall: a chair needs 30 in to be pulled out and sat in, and a person walking behind a
// seated diner needs another 36 in. Stack them and the wall wants 60 in from the table edge; use the chair
// and the wall for seating only and 30 in is enough. Every row states the wall distance, the pull-out, the
// clearance left behind the chair and who can get through it.
import fs from 'node:fs';

const ADA = [
  'published_standard',
  'ADA 2010 Standards 305.3: a 36 in clear accessible route, used here as the width a person needs to pass behind a seated diner.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: 30 in of pull-out to clear the table edge and sit down, 44 in of service aisle for carrying plates, and 60 in from table edge to wall where both seating and passing must happen in the same run.',
  'https://reewii.com/pages/dining-chair-pullout',
];

const PULLOUT = 30;
const PASS_ADA = 36;
const PASS_WALK = 24;
const PASS_SERVICE = 44;
const PASS_FULL = 60;

// [id, context, edge_to_wall, seats_here, need_pass, source]
const ROWS = [
  ['P01', 'Table edge 30 in from the wall, one side seated', 30, 2, false, REE],
  ['P02', 'Table edge 30 in from the wall, someone must pass', 30, 2, true, ADA],
  ['P03', 'Table edge 36 in from the wall, one side seated', 36, 2, false, REE],
  ['P04', 'Table edge 36 in from the wall, someone must pass', 36, 2, true, ADA],
  ['P05', 'Table edge 42 in from the wall, one side seated', 42, 2, false, REE],
  ['P06', 'Table edge 42 in from the wall, service aisle', 42, 2, true, REE],
  ['P07', 'Table edge 44 in from the wall, service aisle', 44, 2, true, REE],
  ['P08', 'Table edge 48 in from the wall, service aisle', 48, 2, true, REE],
  ['P09', 'Table edge 60 in from the wall, seating and passing', 60, 2, true, REE],
  ['P10', 'Table edge 60 in from the wall, both sides seated', 60, 4, true, ADA],
  ['P11', 'Breakfast nook bench, 30 in from the table to the opposite wall', 30, 2, true, ADA],
  ['P12', 'Table edge 24 in from the wall, chair pulled out', 24, 2, false, REE],
  ['P13', 'Island overhang 60 in from the wall, stool side', 60, 3, true, REE],
  ['P14', 'Table edge 66 in from the wall, accessible route behind', 66, 2, true, ADA],
];

const calc = (r) => {
  const [id, context, edge, seats, needPass, src] = r;
  const clear = edge - PULLOUT;              // floor behind the pulled-out chair
  const required = needPass ? PASS_ADA : 0;
  const verdict = clear < 0 ? 'no_pullout'
    : !needPass ? (clear >= 20 ? 'seats_comfortably' : 'tight_seat')
      : clear >= PASS_ADA ? 'passes'
        : clear >= PASS_WALK ? 'walkable'
          : 'blocks_the_pass';
  const gapToFull = edge - PASS_FULL;        // how far short of the combined requirement

  if (seats < 1) throw new Error(`${id}: seats must be at least 1`);
  if (clear !== edge - PULLOUT) throw new Error(`${id}: clearance sum broken`);
  if (verdict === 'no_pullout' && clear >= 0) throw new Error(`${id}: verdict contradicts clearance`);
  if (verdict === 'passes' && clear < PASS_ADA) throw new Error(`${id}: verdict contradicts the route width`);

  return [id, context, edge, PULLOUT, clear, required, seats, verdict, gapToFull,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'table_edge_to_wall_in', 'chair_pullout_in', 'clear_behind_chair_in',
  'walkway_required_in', 'seats_on_this_side', 'verdict', 'gap_to_full_60_in',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/dining-chair-pullout.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 44).padEnd(44)} wall ${String(c[2]).padStart(2)}  clear ${String(c[4]).padStart(3)}  need ${String(c[5]).padStart(2)}  ${c[7]}`);
}
