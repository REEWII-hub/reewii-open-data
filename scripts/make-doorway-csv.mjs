// Generates data/doorway-stair-clearance.csv. All arithmetic is checked at generation time.
//
// The question this answers is the one big-furniture returns come from: will it fit through the door,
// up the stair, round the corner. A sofa is not a box - carried on its side it is only as wide as its
// depth, so the doorway that matters is min(width, depth) against the opening, not the width alone.
//
// Published anchors: egress door clear opening 32 in (IRC R311.2), accessible route 36 in (ADA 305.3),
// stair width 36 in (IRC R311.7.1), standard interior door height 80 in.
import fs from 'node:fs';

const ADA = [
  'published_standard',
  'ADA 2010 Standards: a 32 in clear door opening and a 36 in accessible route. IRC R311.2 requires a 32 in clear egress opening, R311.6 a 36 in hallway, R311.7.1 a 36 in stair. Standard interior door height is 80 in.',
  'https://www.ada.gov/law-and-regs/design-standards/',
];
const IRC = [
  'published_standard',
  'IRC R311.2 (32 in clear egress door), R311.6 (36 in hallway), R311.7.1 (36 in stair width), 80 in standard door height.',
  'https://codes.iccsafe.org/',
];

const DOOR_H = 80;
// [id, context, opening_class, opening_w, corridor_w, item_class, item_w, item_d, item_h, carry, turn_platform, source]
const ROWS = [
  ['D01', 'Three-seat sofa through a 30 in interior door', 'interior_door', 30, 36, 'Three-seat sofa', 84, 36, 32, 'sideways', 0, ADA],
  ['D02', 'Three-seat sofa through a 32 in egress door', 'egress_door', 32, 36, 'Three-seat sofa', 84, 36, 32, 'sideways', 0, ADA],
  ['D03', 'Three-seat sofa through a 36 in door', 'wide_door', 36, 42, 'Three-seat sofa', 84, 36, 32, 'sideways', 0, IRC],
  ['D04', 'Two-seat sofa through a 30 in interior door', 'interior_door', 30, 36, 'Two-seat sofa', 58, 34, 30, 'sideways', 0, ADA],
  ['D05', 'Two-seat sofa through a 32 in egress door', 'egress_door', 32, 36, 'Two-seat sofa', 58, 34, 30, 'sideways', 0, ADA],
  ['D06', 'Two-seat sofa through a 36 in door', 'wide_door', 36, 42, 'Two-seat sofa', 58, 34, 30, 'sideways', 0, IRC],
  ['D07', 'Queen mattress through a 30 in door, rolled', 'interior_door', 30, 36, 'Queen mattress', 60, 10, 12, 'rolled', 0, ADA],
  ['D08', 'Wardrobe through a 32 in door, on its side', 'egress_door', 32, 36, 'Two-door wardrobe', 72, 24, 84, 'sideways', 0, ADA],
  ['D09', 'Five-drawer dresser through a 36 in door, on its back', 'wide_door', 36, 42, 'Five-drawer dresser', 60, 18, 32, 'sideways', 0, IRC],
  ['D10', 'Three-seat sofa up a 36 in stair', 'stair', 36, 36, 'Three-seat sofa', 84, 36, 32, 'sideways', 36, IRC],
  ['D11', 'Bookcase up a 36 in stair', 'stair', 36, 36, 'Bookcase', 70, 14, 72, 'sideways', 36, IRC],
  ['D12', 'Twin mattress through a 30 in door, rolled', 'interior_door', 30, 36, 'Twin mattress', 39, 8, 10, 'rolled', 0, ADA],
];

const calc = (r) => {
  const [id, context, cls, openW, corrW, itemClass, w, d, h, carry, turn, src] = r;
  // The section that has to clear the opening depends on how the piece is carried.
  let passW;
  if (carry === 'rolled') passW = d;          // a rolled mattress clears at its coil diameter
  else if (carry === 'sideways') passW = d;   // on its side a sofa clears at its depth
  else passW = w;                             // upright, it clears at its width
  const passH = h;
  const widthMargin = openW - passW;
  const heightMargin = DOOR_H - passH;
  // On a stair the piece also has to turn on the platform, so the platform has to beat the depth.
  const turnMargin = turn ? turn - passW : null;
  const blockedBy = widthMargin < 0 && heightMargin < 0 ? 'both'
    : widthMargin < 0 ? 'width'
      : heightMargin < 0 ? 'height' : 'none';
  const verdict = blockedBy !== 'none' ? 'blocked'
    : (widthMargin === 0 || heightMargin === 0) ? 'tight' : 'passes';

  if (openW < 28 || openW > 48) throw new Error(`${id}: opening ${openW} in outside 28-48 in`);
  if (carry === 'upright' && h > 96) throw new Error(`${id}: upright item ${h} in unrealistic`);
  if (turn && turn !== corrW) throw new Error(`${id}: stair platform should equal stair width`);
  if (verdict === 'passes' && (widthMargin < 0 || heightMargin < 0)) throw new Error(`${id}: verdict contradicts margins`);
  if (verdict === 'blocked' && widthMargin >= 0 && heightMargin >= 0) throw new Error(`${id}: blocked without a negative margin`);

  return [id, context, cls, openW, DOOR_H, corrW, itemClass, w, d, h, carry, passW, passH,
    widthMargin, heightMargin, turnMargin === null ? '' : turnMargin, blockedBy, verdict,
    src[0], src[1], src[2], '2026-12-16'];
};

const HEAD = ['id', 'context', 'opening_class', 'opening_width_in', 'opening_height_in', 'corridor_width_in',
  'item_class', 'item_w_in', 'item_d_in', 'item_h_in', 'carry_mode', 'passable_width_in', 'passable_height_in',
  'width_margin_in', 'height_margin_in', 'turn_margin_in', 'blocked_by', 'verdict',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/doorway-stair-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)} cols=${HEAD.length}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[1]).slice(0, 40).padEnd(40)} opens ${String(c[3]).padStart(2)}  clears ${String(c[11]).padStart(2)}  margin ${String(c[13]).padStart(3)}/${String(c[14]).padStart(3)}  ${c[16]} -> ${c[17]}`);
}
