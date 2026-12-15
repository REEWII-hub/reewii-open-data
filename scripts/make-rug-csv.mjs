// 生成 data/rug-size-room.csv：先算后写，算术在生成时就校验，避免手抄出错。
import fs from 'node:fs';

const STANDARDS = [
  [24, 36, '2 x 3'],
  [24, 72, '2 x 6'],
  [24, 96, '2 x 8'],
  [30, 96, '2.5 x 8 runner'],
  [36, 60, '3 x 5'],
  [48, 72, '4 x 6'],
  [60, 96, '5 x 8'],
  [72, 108, '6 x 9'],
  [96, 120, '8 x 10'],
  [108, 144, '9 x 12'],
  [120, 168, '10 x 14'],
  [144, 180, '12 x 15'],
];

// rule: sofa_edge（沙发两端各留 side，沙发前留 front）
//       dining_pullout（桌子四周各留 24，椅子拉出来还在毯上）
//       bed_three_sides（床两侧各 18，床尾 24）
//       runner_gap（走廊两侧各留 6 in 地面）
const ROWS = [
  // living
  ['L01', 'living', 'sofa_edge', 'Three-seat sofa', 84, 38, 8, 18, 0],
  ['L02', 'living', 'sofa_edge', 'Loveseat', 58, 34, 8, 18, 0],
  ['L03', 'living', 'sofa_edge', 'L-shaped sectional', 120, 90, 8, 18, 0],
  ['L04', 'living', 'sofa_edge', 'Pair of armchairs', 62, 36, 8, 18, 0],
  // dining
  ['D01', 'dining', 'dining_pullout', 'Square table for 4', 48, 48, 24, 24, 24],
  ['D02', 'dining', 'dining_pullout', 'Table for 6 (72 x 36)', 72, 36, 24, 24, 24],
  ['D03', 'dining', 'dining_pullout', 'Table for 8 (96 x 40)', 96, 40, 24, 24, 24],
  ['D04', 'dining', 'dining_pullout', 'Round table, 60 in', 60, 60, 24, 24, 24],
  // bedroom
  ['B01', 'bedroom', 'bed_three_sides', 'Twin bed', 38, 75, 18, 24, 0],
  ['B02', 'bedroom', 'bed_three_sides', 'Full bed', 54, 75, 18, 24, 0],
  ['B03', 'bedroom', 'bed_three_sides', 'Queen bed', 60, 80, 18, 24, 0],
  ['B04', 'bedroom', 'bed_three_sides', 'King bed', 76, 80, 18, 24, 0],
  // hallway
  ['H01', 'hallway', 'runner_gap', 'Hallway 42 in wide, 8 ft run', 42, 96, 6, 0, 0],
  ['H02', 'hallway', 'runner_gap', 'Hallway 36 in wide, 6 ft run', 36, 72, 6, 0, 0],
];

const SOURCES = {
  sofa_edge: [
    'living_room_guidance',
    'Living-room rule of thumb: rug runs about 8 in past each sofa end and at least 18 in in front of the seat so the front legs sit on it',
    'https://www.architecturaldigest.com/story/how-to-choose-the-right-rug-size',
  ],
  dining_pullout: [
    'dining_room_guidance',
    'Dining rule of thumb: 24 in of rug beyond every table edge, so a chair stays on the rug when it is pulled out',
    'https://www.housebeautiful.com/design-inspiration/a6039/dining-room-rug-size/',
  ],
  bed_three_sides: [
    'bedroom_guidance',
    'Bedroom rule of thumb: 18 in of rug on each side of the bed and 24 in past the foot',
    'https://www.thespruce.com/rug-size-guide-4126122',
  ],
  runner_gap: [
    'hallway_guidance',
    'Runner rule of thumb: leave 6 in of bare floor on each side so the runner reads as a path, not wall-to-wall carpet',
    'https://www.realsimple.com/home-organizing/decorating/runners-size-guide',
  ],
};

const calc = ([id, room, rule, furniture, w, d, side, front, back]) => {
  let minW;
  let minD;
  if (rule === 'runner_gap') {
    minW = w - 2 * side;
    minD = d;
  } else if (rule === 'dining_pullout') {
    minW = w + 2 * side;
    minD = d + front + back;
  } else {
    minW = w + 2 * side;
    minD = d + front + back;
  }

  const fits = (sw, sd) => sw >= minW && sd >= minD;
  let pick = null;
  for (const s of STANDARDS) {
    if (fits(s[0], s[1]) || fits(s[1], s[0])) {
      if (!pick || s[0] * s[1] < pick[0] * pick[1]) pick = s;
    }
  }
  if (!pick) pick = STANDARDS[STANDARDS.length - 1];
  let orientation;
  if (fits(pick[0], pick[1])) orientation = 'as_laid';
  else if (fits(pick[1], pick[0])) orientation = 'rotated';
  else orientation = 'none';
  // 方位说明：走廊没有“旋转”的概念
  if (rule === 'runner_gap') orientation = 'lengthwise';

  const [ref, url] = [SOURCES[rule][1], SOURCES[rule][2]];
  const sourceType = SOURCES[rule][0];

  // 自检：旋转后必须真的放得下，否则数据自相矛盾
  const sw = pick[0];
  const sd = pick[1];
  const ok = orientation === 'as_laid' ? fits(sw, sd)
    : orientation === 'rotated' ? fits(sd, sw)
      : orientation === 'lengthwise' ? sw <= w - 2 * side && sd <= d
        : false;
  if (!ok) throw new Error(`${id}: standard ${pick[2]} does not satisfy ${minW} x ${minD}`);

  return [
    id, furniture, room, rule.replace(/_/g, ' '),
    w, d, side, front, back,
    minW, minD,
    pick[2], sw, sd, orientation,
    sourceType, ref, url, '2026-12-15',
  ];
};

const HEAD = ['id', 'furniture', 'room', 'rule', 'furniture_width_in', 'furniture_depth_in',
  'side_clearance_in', 'front_clearance_in', 'back_clearance_in', 'rug_min_width_in', 'rug_min_depth_in',
  'nearest_standard', 'standard_width_in', 'standard_depth_in', 'orientation',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/rug-size-room.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[9]).padStart(3)} x ${String(c[10]).padStart(3)} -> ${String(c[11]).padEnd(14)} ${c[12]}x${c[13]} (${c[14]})`);
}
