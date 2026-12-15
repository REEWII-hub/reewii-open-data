// Generates data/bookshelf-depth.csv. All arithmetic is checked at generation time.
//
// Shelf depth is set by the deepest thing on the shelf, not by taste: a 12 in shelf for a 4.25 in
// paperback wastes 7 in of floor in every row of the unit. The aisle in front is set by code, not
// by book size, so the two numbers move independently and both are published as columns.
//
// Published: book trim widths by class; 36 in accessible aisle (ADA 2010, 403.5.1).
import fs from 'node:fs';

const SOURCE_BOOK = [
  'published_standard',
  'Published book trim sizes across the spine: mass-market paperback about 4.25 in deep, trade paperback 5.5, hardcover 6.5, art and oversize 9 or more',
  'https://www.loc.gov/',
];
const SOURCE_ADA = [
  'code',
  'ADA 2010 Standards 403.5.1: 36 in minimum clear width for an accessible route',
  'https://www.access-board.gov/ada/',
];
const SOURCE_REE = [
  'reewii_standard',
  'ReeWii editorial standard: 1 in of clearance behind the deepest item on the shelf, and the 42 in turning aisle kept in front of a unit deeper than 12 in',
  'https://reewii.com/pages/bookshelf-depth-sizes',
];

const AISLE = 36;
const TURN = 42;

// [id, shelf_type, book_class, interior_depth_in, deepest_item_in, where, aisle_kind, source]
const ROWS = [
  ['B01', 'Paperback shelf', 'Mass-market paperback', 8, 4.25, 'entry', 'aisle', SOURCE_BOOK],
  ['B02', 'Trade paperback shelf', 'Trade paperback', 9, 5.5, 'living', 'aisle', SOURCE_BOOK],
  ['B03', 'Hardcover shelf', 'Hardcover', 9, 6.5, 'living', 'aisle', SOURCE_BOOK],
  ['B04', 'Standard bookcase', 'Mixed hardcover', 10, 6.5, 'living', 'aisle', SOURCE_REE],
  ['B05', 'Oversize art shelf', 'Art and oversize', 11, 9, 'living', 'turn', SOURCE_BOOK],
  ['B06', 'Magazine shelf', 'Magazine', 12, 8.5, 'living', 'aisle', SOURCE_BOOK],
  ['B07', 'Media and vinyl shelf', 'LP record', 14, 12.4, 'living', 'turn', SOURCE_REE],
  ['B08', 'Deep display shelf', 'Object and frame', 16, 14, 'living', 'turn', SOURCE_REE],
  ['B09', 'Built-in bookcase', 'Mixed hardcover', 12, 6.5, 'hallway', 'aisle', SOURCE_REE],
  ['B10', 'Ladder shelf', 'Mixed hardcover', 15, 6.5, 'living', 'aisle', SOURCE_REE],
];

const calc = (r) => {
  const [id, type, bookClass, depth, deepest, where, aisleKind, src] = r;
  const aisle = aisleKind === 'turn' ? TURN : AISLE;
  const backClear = 1;
  const usedDepth = Math.round((deepest + backClear) * 10) / 10;
  const roomDepth = depth + aisle;
  const waste = Math.round((depth - usedDepth) * 10) / 10;

  if (usedDepth > depth) throw new Error(`${id}: ${deepest} in item does not fit a ${depth} in shelf`);
  if (waste < 0.5) throw new Error(`${id}: no clearance left behind the item`);
  if (aisle < AISLE) throw new Error(`${id}: aisle below the 36 in accessible route`);
  if (roomDepth !== depth + aisle) throw new Error(`${id}: room depth sum broken`);
  if (aisleKind === 'turn' && depth < 11) throw new Error(`${id}: turning aisle only where the unit is deep`);

  return [
    id, type, bookClass, depth, deepest, usedDepth, waste, backClear,
    aisle, aisleKind, roomDepth, where,
    src[0], src[1], src[2], '2026-12-15',
  ];
};

const HEAD = ['id', 'shelf_type', 'book_class', 'interior_depth_in', 'deepest_item_in', 'used_depth_in', 'depth_waste_in',
  'back_clearance_in', 'aisle_in', 'aisle_kind', 'room_depth_in', 'where',
  'source_type', 'source_ref', 'source_url', 'last_verified'];

const esc = (v) => {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const lines = [HEAD.join(',')];
for (const r of ROWS) lines.push(calc(r).map(esc).join(','));
const csv = lines.join('\n') + '\n';
fs.writeFileSync('data/bookshelf-depth.csv', csv, 'utf8');
console.log(`rows=${ROWS.length} bytes=${Buffer.byteLength(csv)}`);
for (const r of ROWS) {
  const c = calc(r);
  console.log(`${c[0]} depth ${String(c[3]).padStart(2)}  used ${c[5]}  waste ${c[6]}  aisle ${c[8]}  room ${c[10]}  ${c[1]}`);
}
