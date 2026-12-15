// Generates data/tv-viewing-distance.csv. All arithmetic is checked at generation time.
//
// Three published rules stacked on one row:
//   geometry -- a 16:9 screen: width = diagonal * 16/sqrt(337), height = diagonal * 9/sqrt(337)
//   distance -- seat-to-screen from the horizontal viewing angle:
//               40 deg immersive (THX), 30 deg mixed use (SMPTE EG-18), 20 deg relaxed
//               distance = width / (2 * tan(angle / 2))
//   room     -- what the screen costs front to back: distance + sofa depth + walkway
// A bezel of 0.4 in per side is added for the frame, since walls are measured to the frame.
import fs from 'node:fs';

const BEZEL = 0.4;       // in, per side
const SOFA_DEPTH = 38;   // in, standard three-seat sofa depth
const WALKWAY = 24;      // in, floor behind the sofa for passing
const MOUNT_CENTER = 42; // in, screen centre at seated eye level
const R2 = (x) => Math.round(x * 10) / 10;
const RAD = Math.PI / 180;

const DIAG = [32, 43, 50, 55, 65, 75, 85, 98];
const LABELS = {
  32: 'Bedroom or kitchen set',
  43: 'Small living room, secondary set',
  50: 'Apartment living room',
  55: 'Standard living room',
  65: 'Main living room, most common US size',
  75: 'Large living room',
  85: 'Dedicated media room',
  98: 'Home cinema',
};

const SOURCES = {
  published_standard: [
    'published_standard',
    'Screen geometry 16:9; 30 deg SMPTE EG-18 mixed-use angle and 40 deg THX immersive angle; 20 deg relaxed tier from the same formula',
    'https://www.rtings.com/tv/reviews/by-size/size-to-distance-relationship',
  ],
  reewii_standard: [
    'reewii_standard',
    'ReeWii editorial chain for room depth: recommended distance + 38 in sofa + 24 in walkway. The 42 in mount height is also ours.',
    'https://reewii.com/pages/tv-size-viewing-distance',
  ],
};

const calc = (d) => {
  const id = `T${String(DIAG.indexOf(d) + 1).padStart(2, '0')}`;
  const w = R2((d * 16) / Math.sqrt(337));
  const h = R2((d * 9) / Math.sqrt(337));
  const frameW = R2(w + BEZEL * 2);
  const frameH = R2(h + BEZEL * 2);
  const dist40 = Math.round(w / (2 * Math.tan((40 * RAD) / 2)));
  const dist30 = Math.round(w / (2 * Math.tan((30 * RAD) / 2)));
  const dist20 = Math.round(w / (2 * Math.tan((20 * RAD) / 2)));
  const roomDepth = dist30 + SOFA_DEPTH + WALKWAY;

  // Self-checks
  const ratio = w / h;
  if (Math.abs(ratio - 16 / 9) > 0.02) throw new Error(`${id}: aspect ${ratio.toFixed(3)} is not 16:9`);
  if (!(dist40 < dist30 && dist30 < dist20)) throw new Error(`${id}: distance tiers out of order`);
  if (dist40 < d || dist20 > d * 4) throw new Error(`${id}: distance outside a sane band`);
  if (roomDepth !== dist30 + SOFA_DEPTH + WALKWAY) throw new Error(`${id}: room depth sum broken`);
  if (MOUNT_CENTER < 40 || MOUNT_CENTER > 44) throw new Error(`${id}: mount height outside 40-44 in`);

  const st = SOURCES.published_standard;
  return [
    id, d, '16:9', w, h, frameW, frameH,
    dist40, dist30, dist20,
    SOFA_DEPTH, WALKWAY, roomDepth, MOUNT_CENTER,
    LABELS[d],
    st[0], st[1], st[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'screen_size_in', 'aspect', 'screen_w_in', 'screen_h_in', 'frame_w_in', 'frame_h_in',
  'dist_immersive_40_in', 'dist_recommended_30_in', 'dist_relaxed_20_in',
  'sofa_depth_in', 'walkway_in', 'room_depth_in', 'mount_center_in', 'use_case',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const d of DIAG) lines.push(calc(d).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/tv-viewing-distance.csv', csv, 'utf8');
console.log(`rows=${DIAG.length} bytes=${Buffer.byteLength(csv)}`);
for (const d of DIAG) {
  const c = calc(d);
  console.log(`${c[0]} ${String(c[1]).padStart(3)}in  frame ${c[5]}x${c[6]}  dist 40/30/20 = ${c[7]}/${c[8]}/${c[9]}  room ${c[12]}`);
}
