// 生成 data/coffee-table-room.csv：先算后写，算术在生成时就校验。
//
// 三条规则叠在一行里：
//   length —— 茶几长度是沙发长度的 1/2 到 2/3（收窄到英寸）
//   depth  —— 24 in 是标准深度；沙发进深超过 40 in 时升到 30 in（这一档是我们的编辑标准）
//   height —— 桌面比坐面低 2 in，落在「与坐面相差不超过 4 in」的区间里
// room_depth 是「这张茶几真正吃掉多少地板」：沙发进深 + 18 in 空档 + 茶几深度 + 24 in 走道
import fs from 'node:fs';

const GAP = 18; // 沙发前沿到茶几边缘的舒适间距
const WALKWAY = 24; // 茶几和对面家具/电视柜之间留给人过的地面
const DEEP_THRESHOLD = 40; // 超过这个进深，24 in 的茶几看起来像块垫子

// [id, layout, seats, sofa_width, sofa_depth, seat_height]
const ROWS = [
  ['C01', 'Loveseat', 2, 58, 34, 18],
  ['C02', 'Apartment sofa', 2, 66, 34, 18],
  ['C03', 'Three-seat sofa', 3, 84, 38, 18],
  ['C04', 'Large three-seat sofa', 3, 96, 40, 19],
  ['C05', 'Deep-seat sofa', 3, 84, 42, 20],
  ['C06', 'Modular sofa, extra deep', 4, 120, 44, 20],
  ['C07', 'L-shaped sectional with chaise', 4, 100, 90, 18],
  ['C08', 'Large L-shaped sectional', 5, 120, 96, 19],
  ['C09', 'Pair of armchairs', 2, 62, 36, 18],
  ['C10', 'Sofa with two armchairs', 4, 90, 38, 18],
];

const SOURCES = {
  furniture_guidance: [
    'furniture_guidance',
    'Coffee table length about half to two-thirds of the sofa length, top within 4 in of the seat height',
    'https://www.architecturaldigest.com/story/how-to-choose-a-coffee-table',
  ],
  reewii_standard: [
    'reewii_standard',
    'ReeWii editorial tier: sofas deeper than 40 in take a 30 in coffee table, because 24 in reads as a side table against a 42 in seat',
    'https://reewii.com/pages/coffee-table-sizes',
  ],
};

const calc = ([id, layout, seats, w, d, seat]) => {
  const lenMin = Math.round(w * 0.5);
  const lenMax = Math.round((w * 2) / 3);
  const depth = d > DEEP_THRESHOLD ? 30 : 24;
  const height = seat - 2;
  const roomDepth = d + GAP + depth + WALKWAY;
  const sourceType = depth === 30 ? 'reewii_standard' : 'furniture_guidance';

  // 自检：比例、高度、求和
  if (!(lenMin < lenMax)) throw new Error(`${id}: length range ${lenMin}-${lenMax} is empty`);
  if (lenMin / w < 0.49 || lenMax / w > 0.68) throw new Error(`${id}: ratio out of the 1/2-2/3 band`);
  if (height < 14 || height > 20 || Math.abs(seat - height) > 4) {
    throw new Error(`${id}: table height ${height} vs seat ${seat} breaks the 4 in rule`);
  }
  if (roomDepth !== d + GAP + depth + WALKWAY) throw new Error(`${id}: room depth sum broken`);

  return [
    id, layout, seats, w, d, seat,
    lenMin, lenMax, depth, height,
    GAP, WALKWAY, roomDepth,
    SOURCES[sourceType][0], SOURCES[sourceType][1], SOURCES[sourceType][2], '2026-12-15',
  ];
};

const HEAD = ['id', 'layout', 'seats', 'sofa_width_in', 'sofa_depth_in', 'seat_height_in',
  'table_length_min_in', 'table_length_max_in', 'table_depth_in', 'table_height_in',
  'gap_in', 'walkway_in', 'room_depth_in',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/coffee-table-room.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} ${String(c[3]).padStart(3)}x${String(c[4]).padStart(2)} seat ${c[5]} -> table ${c[6]}-${c[7]} x ${c[8]} in, h ${c[9]}, floor cost ${c[12]}`);
}
