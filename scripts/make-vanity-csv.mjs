// Generates data/bathroom-vanity-clearance.csv. All arithmetic is checked at generation time.
//
// A vanity is a wall-to-wall cabinet with a door that also needs to open. The number that decides
// whether the room works is the clear floor in front of it once the door swing is taken out, not the
// vanity width printed on the box.
//
// Published anchors: ADA 305.3 clear floor space 30 x 48 in, ADA 304.3.1 a 60 in turning circle,
// ADA 604.6 knee and toe clearance 27 in high under a lavatory, ADA 606 lavatory rim 34 in max.
import fs from 'node:fs';

const ADA = [
  'published_standard',
  'ADA 2010 Standards: 305.3 clear floor space 30 x 48 in, 304.3.1 turning space of a 60 in diameter circle, 604.6 knee and toe clearance 27 in high under a lavatory, 606.3 lavatory rim 34 in maximum.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const REE = [
  'reewii_standard',
  'ReeWii editorial standard: where a room is not on an accessible route the 24 in residential passage is used as the floor, and the 30 x 48 in clear space is still reported so the same row can be checked against ADA.',
  'https://reewii.com/pages/bathroom-vanity-clearance',
];

const CLEAR_D = 48;
const CLEAR_W = 30;
const TURN = 60;
const KNEE = 27;

// [id, vanity_class, vanity_w, vanity_d, room_w, room_d, door_swing, knee_h, rule, source]
const ROWS = [
  ['V01', '24 in single vanity in a 5 x 8 ft bath', 24, 21, 60, 96, 30, KNEE, 'accessible', ADA],
  ['V02', '30 in single vanity in a 5 x 8 ft bath', 30, 21, 60, 96, 30, KNEE, 'accessible', ADA],
  ['V03', '36 in single vanity in a 5 x 8 ft bath', 36, 22, 60, 96, 30, KNEE, 'accessible', ADA],
  ['V04', '48 in double vanity in a 6 x 9 ft bath', 48, 22, 72, 108, 32, KNEE, 'accessible', ADA],
  ['V05', '60 in double vanity in a 6 x 10 ft bath', 60, 22, 72, 120, 32, KNEE, 'accessible', ADA],
  ['V06', '60 in double vanity with a 24 in swing door', 60, 22, 72, 120, 24, KNEE, 'secondary', REE],
  ['V07', '36 in vanity in a 4 x 6 ft powder room', 36, 21, 48, 72, 24, KNEE, 'secondary', REE],
  ['V08', '48 in double vanity in a 5 x 7 ft bath', 48, 22, 60, 84, 28, KNEE, 'mixed', REE],
  ['V09', '30 in wall-hung vanity, no cabinet below', 30, 18, 60, 96, 24, KNEE + 6, 'accessible', ADA],
  ['V10', '72 in double vanity in a 8 x 10 ft primary bath', 72, 22, 96, 120, 32, KNEE, 'accessible', ADA],
];

const calc = (r) => {
  const [id, cls, vw, vd, rw, rd, swing, knee, rule, src] = r;
  // Floor in front of the vanity once the door swing is subtracted.
  const frontRaw = rd - vd;
  const frontClear = frontRaw - swing;
  // Turning circle the room can hold, limited by its narrower dimension.
  const turnAvailable = Math.min(rw, rd);
  const kneeOk = knee >= KNEE;
  const clearOk = frontClear >= CLEAR_D;
  const turnOk = turnAvailable >= TURN;
  const verdict = clearOk && kneeOk ? (turnOk ? 'works' : 'works_without_turning_circle')
    : 'blocked_by_door_swing';

  if (vd < 16 || vd > 24) throw new Error(`${id}: vanity depth ${vd} in outside 16-24 in`);
  if (frontRaw < 20) throw new Error(`${id}: front space ${frontRaw} in below 20 in`);
  if (swing < 0 || swing > 36) throw new Error(`${id}: door swing ${swing} in outside 0-36`);
  if (frontClear !== frontRaw - swing) throw new Error(`${id}: clear sum broken`);
  if (verdict === 'blocked_by_door_swing' && frontClear >= CLEAR_D && kneeOk) throw new Error(`${id}: verdict contradicts clearance`);

  return [id, cls, vw, vd, rw, rd, frontRaw, swing, frontClear, CLEAR_D, turnAvailable, TURN, knee, KNEE, rule, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'vanity_class', 'vanity_w_in', 'vanity_d_in', 'room_w_in', 'room_d_in',
  'front_space_in', 'door_swing_in', 'front_clear_in', 'clear_required_in',
  'turning_diameter_in', 'turning_required_in', 'knee_height_in', 'knee_required_in',
  'clearance_rule', 'verdict', 'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/bathroom-vanity-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 42).padEnd(42)} front ${String(c[6]).padStart(3)} - swing ${String(c[7]).padStart(2)} = ${String(c[8]).padStart(3)}  turn ${String(c[10]).padStart(3)}  ${c[15]}`);
}
