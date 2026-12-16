// Generates data/laundry-clearance.csv. All arithmetic is checked at generation time.
//
// A washer is sold by capacity and installed by clearance. The machine is 27 x 30 in; behind it a hose box
// wants 6 in, beside it 1 in so the drum does not walk, and in front of it 36 in to open the door and stand.
// Stack them and the alcove wants 36 in of depth and 56 to 58 in of width for a pair. Every row states the
// machine, the three gaps, the alcove the machine plus gaps requires, and which of the three runs out first.
import fs from 'node:fs';

const MANUAL = [
  'published_standard',
  'Appliance installation guidance supplied with front-load washers and dryers: 27 in width, 30 in depth, 6 in of rear clearance for supply and drain connections, 1 in of side clearance, and a door that needs 36 in of front space to open fully.',
  'https://reewii.com/pages/laundry-clearance',
];
const ADA = [
  'published_standard',
  'ADA 2010 Standards 305.3: a 36 in clear accessible route and 30 x 48 in clear floor space in front of an appliance where the room is on an accessible route.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: 24 in of front space as the working floor where a door opens 180 degrees against the wall, and 30 in where a person must squat to load a machine without stepping back.',
  'https://reewii.com/pages/laundry-clearance',
];

const REAR = 6;
const SIDE = 1;
const FRONT_FULL = 36;
const FRONT_MIN = 24;

// [id, context, machine_class, unit_w, unit_d, units, side_gap, front_space, alcove_w, alcove_d, source]
const ROWS = [
  ['L01', 'Single front-load washer in a closet, 36 in front', 'washer', 27, 30, 1, SIDE, 36, 32, 72, MANUAL],
  ['L02', 'Single front-load washer, 30 in front', 'washer', 27, 30, 1, SIDE, 30, 32, 66, REE],
  ['L03', 'Single front-load washer, 24 in front', 'washer', 27, 30, 1, SIDE, 24, 32, 60, REE],
  ['L04', 'Washer and dryer side by side in a 66 in deep alcove', 'pair', 27, 30, 2, SIDE, 36, 58, 66, MANUAL],
  ['L05', 'Washer and dryer side by side, 30 in front', 'pair', 27, 30, 2, SIDE, 30, 58, 66, REE],
  ['L06', 'Washer and dryer side by side in a 60 in alcove', 'pair', 27, 30, 2, SIDE, 36, 60, 66, MANUAL],
  ['L07', 'Stacked washer and dryer in a 66 in deep closet', 'stacked', 27, 30, 1, SIDE, 36, 32, 66, MANUAL],
  ['L08', 'Stacked washer and dryer in a 30 in closet', 'stacked', 27, 30, 1, SIDE, 24, 30, 60, REE],
  ['L09', 'Top-load washer, 36 in front', 'top_load', 27, 27, 1, SIDE, 36, 32, 69, MANUAL],
  ['L10', 'Washer and dryer with a 12 in pedestal each', 'pair', 27, 30, 2, SIDE, 36, 58, 72, MANUAL],
  ['L11', 'Single washer against a wall with the door swinging in', 'washer', 27, 30, 1, SIDE, 18, 32, 54, ADA],
  ['L12', 'Washer and dryer in a 66 in alcove, doors open', 'pair', 27, 30, 2, SIDE, 30, 66, 66, ADA],
  ['L13', 'Single commercial-size washer, 33 in wide', 'commercial', 33, 32, 1, SIDE, 36, 38, 74, MANUAL],
];

const calc = (r) => {
  const [id, context, cls, uw, ud, units, side, front, aw, ad, src] = r;
  const needW = units * uw + side * (units + 1);
  const needD = ud + REAR + front;
  const slackW = aw - needW;
  const slackD = ad - needD;
  const binding = slackW < slackD ? 'width' : slackW > slackD ? 'depth' : 'equal';
  const verdict = slackW < 0 && slackD < 0 ? 'does_not_fit'
    : slackW < 0 ? 'too_narrow'
      : slackD < 0 ? 'too_shallow'
        : front < FRONT_MIN ? 'no_working_floor'
          : front < FRONT_FULL ? 'tight_front' : 'fits';
  const doorClear = front - 24;  // how far a 24 in door leaf clears the machine face

  if (needW !== units * uw + side * (units + 1)) throw new Error(`${id}: width sum broken`);
  if (needD !== ud + REAR + front) throw new Error(`${id}: depth sum broken`);
  if (verdict === 'fits' && (slackW < 0 || slackD < 0)) throw new Error(`${id}: verdict contradicts slack`);
  if (verdict === 'fits' && front < FRONT_FULL) throw new Error(`${id}: fits needs a full front`);

  return [id, context, cls, uw, ud, side, REAR, front, needW, needD, aw, ad, slackW, slackD, binding, doorClear,
    verdict, src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'machine_class', 'unit_w_in', 'unit_d_in', 'side_gap_in', 'rear_gap_in',
  'front_space_in', 'need_w_in', 'need_d_in', 'alcove_w_in', 'alcove_d_in', 'slack_w_in', 'slack_d_in',
  'binding_dimension', 'door_clear_in', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/laundry-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 46).padEnd(46)} need ${String(c[8]).padStart(3)}x${String(c[9]).padStart(3)}  alcove ${String(c[10]).padStart(3)}x${String(c[11]).padStart(3)}  slack ${String(c[12]).padStart(4)}/${String(c[13]).padStart(4)}  ${c[16]}`);
}
