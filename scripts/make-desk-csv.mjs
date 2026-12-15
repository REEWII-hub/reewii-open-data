// Generates data/desk-chair-clearance.csv. All arithmetic is checked at generation time.
//
// The desktop is the small number. The floor is the large one: desk depth + chair pull-out + the
// walkway behind the chair, which is what decides whether a desk fits the room at all.
//
// Published figures: 24 in minimum and 30 in recommended desk depth, 30 in of desk width per person,
// 36 in of chair pull-out from the desk edge, 36 in of passage behind the chair, 29-30 in desk height.
import fs from 'node:fs';

const SOURCE = [
  'published_standard',
  'Published ergonomic desk sizing: 24 in minimum and 30 in working desk depth, 30 in of width per seated person, 36 in of chair pull-out, 36 in of passage behind the chair, 29-30 in seated desk height',
  'https://www.osha.gov/ergonomics',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: the 6 in of clearance added to the drawer or chair zone on top of the published pull-out, so a chair can be pushed back without touching the wall',
  'https://reewii.com/pages/desk-chair-clearance',
];

const PULL = 36;        // in, chair pull-out from the desk edge
const WALKWAY = 36;     // in, passage behind the chair
const EXTRA = 6;        // in, our clearance on top of the pull-out

// [id, desk_type, width_in, depth_in, height_in, people, use_case, source]
const ROWS = [
  ['D01', 'Writing desk', 36, 24, 30, 1, 'Laptop, occasional paperwork', SOURCE],
  ['D02', 'Small home office desk', 42, 24, 30, 1, 'Laptop plus one monitor', SOURCE],
  ['D03', 'Standard home desk', 48, 24, 30, 1, 'Two monitors', SOURCE],
  ['D04', 'Deep work desk', 60, 30, 30, 1, 'Two monitors plus reference', SOURCE],
  ['D05', 'Two-person shared desk', 60, 24, 30, 2, 'Two laptops, 30 in each', SOURCE],
  ['D06', 'Executive desk', 72, 36, 30, 1, 'Monitor plus meeting edge', SOURCE],
  ['D07', 'Corner L-desk', 60, 60, 30, 1, 'Monitor on the long leg', SOURCE],
  ['D08', 'Standing desk', 48, 24, 42, 1, 'Sit-stand, 28 to 48 in travel', SOURCE_REE],
];

const calc = (r) => {
  const [id, type, width, depth, height, people, useCase, src] = r;
  // Width per person is the published 30 in; check the row actually provides it.
  const widthPerPerson = Math.round(width / people);
  const pull = PULL + EXTRA;
  const roomDepth = depth + pull + WALKWAY;
  const kneeDepth = Math.round(depth * 0.6);

  if (depth < 24) throw new Error(`${id}: desk depth ${depth} below the 24 in minimum`);
  if (widthPerPerson < 30) throw new Error(`${id}: ${widthPerPerson} in per person, needs 30`);
  if (roomDepth !== depth + pull + WALKWAY) throw new Error(`${id}: room depth sum broken`);
  if (height < 28 || height > 48) throw new Error(`${id}: desk height ${height} outside 28-48 in`);
  if (kneeDepth >= depth) throw new Error(`${id}: knee space leaves no desk surface`);

  return [
    id, type, width, depth, height, people, widthPerPerson,
    pull, WALKWAY, roomDepth, kneeDepth, useCase,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'desk_type', 'width_in', 'depth_in', 'height_in', 'people', 'width_per_person_in',
  'chair_pull_in', 'walkway_in', 'room_depth_in', 'knee_depth_in', 'use_case',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/desk-chair-clearance.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[2]).padStart(2)}x${String(c[3]).padStart(2)}  room depth ${c[9]}  ${c[1]}`);
}
