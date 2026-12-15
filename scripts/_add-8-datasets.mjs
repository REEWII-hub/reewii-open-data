// Appends the eight 2026-12-15 datasets to datasets.json. Run once, then delete.
// Written as a script because hand-editing JSON is how the last comma went missing.
import fs from 'node:fs';

const NEW = [
  {
    key: 'kitchen-island-aisle',
    version: '1.0.0',
    name: 'ReeWii Kitchen Island Aisle Dataset',
    homepage: 'https://reewii.com/pages/kitchen-island-aisle-width',
    numeric: ['aisle_work_in', 'aisle_other_in', 'overhang_in', 'seat_zone_in', 'passage_behind_stools_in', 'appliance_clear_in', 'appliance_zone_in', 'island_depth_in', 'room_span_in'],
    required: ['id', 'scenario', 'layout', 'aisle_work_in', 'aisle_other_in', 'island_depth_in', 'room_span_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'NKBA kitchen planning guidelines and published appliance door projections: 42 in work aisle for one cook, 48 in for two, 36 in where the aisle is passage only, 24 in dishwasher or oven door projection.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 32 in seat depth behind a counter overhang, the 12 in of standing room beside an open appliance door, and the passage kept behind occupied stools.',
    },
  },
  {
    key: 'desk-chair-clearance',
    version: '1.0.0',
    name: 'ReeWii Desk & Chair Clearance Dataset',
    homepage: 'https://reewii.com/pages/desk-chair-clearance',
    numeric: ['width_in', 'depth_in', 'height_in', 'people', 'width_per_person_in', 'chair_pull_in', 'walkway_in', 'room_depth_in', 'knee_depth_in'],
    required: ['id', 'desk_type', 'width_in', 'depth_in', 'height_in', 'chair_pull_in', 'room_depth_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published ergonomic desk sizing: 24 in minimum and 30 in working depth, 30 in of width per seated person, 36 in of chair pull-out, 36 in of passage behind the chair, 29-30 in seated height.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 6 in added to the chair pull-out so a chair can be pushed back without touching the wall, and the sit-stand height band.',
    },
  },
  {
    key: 'bookshelf-depth',
    version: '1.0.0',
    name: 'ReeWii Bookshelf Depth Dataset',
    homepage: 'https://reewii.com/pages/bookshelf-depth-sizes',
    numeric: ['interior_depth_in', 'deepest_item_in', 'used_depth_in', 'depth_waste_in', 'back_clearance_in', 'aisle_in', 'room_depth_in'],
    required: ['id', 'shelf_type', 'book_class', 'interior_depth_in', 'deepest_item_in', 'used_depth_in', 'aisle_in', 'room_depth_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['code', 'published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published book trim sizes across the spine: mass-market paperback about 4.25 in deep, trade paperback 5.5, hardcover 6.5, art and oversize 9 or more.',
      code: 'US accessibility code, quoted with section number. ADA 2010 Standards 403.5.1 gives the 36 in accessible route in front of the unit.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 1 in of clearance behind the deepest item and the 42 in turning aisle in front of a unit deeper than 11 in.',
    },
  },
  {
    key: 'curtain-rod-length',
    version: '1.0.0',
    name: 'ReeWii Curtain Rod & Panel Dataset',
    homepage: 'https://reewii.com/pages/curtain-rod-length',
    numeric: ['window_width_in', 'window_height_in', 'rod_length_in', 'extension_per_side_in', 'panel_pair_width_in', 'panel_each_in', 'stack_back_each_in', 'rod_above_frame_in', 'rod_height_in', 'ceiling_height_in', 'ceiling_left_in'],
    required: ['id', 'window_width_in', 'window_height_in', 'rod_length_in', 'panel_pair_width_in', 'rod_height_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published curtain sizing rules: rod 4-6 in past each side of the frame, panels about twice the rod length, rod 4 in above the frame or at the ceiling line.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 6 in extension per side, the 30 per cent stack-back allowance and the 2 in ceiling clearance check.',
    },
  },
  {
    key: 'dresser-clearance',
    version: '1.0.0',
    name: 'ReeWii Dresser Clearance Dataset',
    homepage: 'https://reewii.com/pages/dresser-clearance',
    numeric: ['width_in', 'depth_in', 'height_in', 'drawers', 'drawer_depth_in', 'drawer_pull_in', 'side_clearance_in', 'walkway_in', 'room_depth_in', 'room_width_in'],
    required: ['id', 'dresser_type', 'width_in', 'depth_in', 'drawer_depth_in', 'drawer_pull_in', 'room_depth_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'code', 'reewii_standard'],
    source_types: {
      published_standard: 'Published bedroom planning figures: 30 in minimum passage, 18-20 in dresser depth, 12 in of side clearance beside a dresser.',
      code: 'US accessibility code, quoted with section number. ADA 2010 Standards 403.5.1 gives the 36 in accessible route where the bedroom is on one.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 6 in of hand clearance in front of a fully open drawer and the 24 in side clearance beside a chest taller than 40 in.',
    },
  },
  {
    key: 'nightstand-height',
    version: '1.0.0',
    name: 'ReeWii Nightstand Height Dataset',
    homepage: 'https://reewii.com/pages/nightstand-height',
    numeric: ['mattress_thickness_in', 'bed_base_height_in', 'mattress_top_in', 'nightstand_h_min_in', 'nightstand_h_max_in', 'nightstand_w_in', 'nightstand_d_in', 'gap_to_bed_in', 'reach_zone_in', 'pair_width_in'],
    required: ['id', 'bed_size', 'mattress_top_in', 'nightstand_h_min_in', 'nightstand_h_max_in', 'nightstand_w_in', 'nightstand_d_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'industry_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published bedroom guidance: nightstand top level with or up to 2 in below the mattress surface, 18-24 in wide, set flush to the bed.',
      industry_standard: 'US retail mattress thickness by size class, quoted from published size charts. Mattress thickness moves the band more than bed size does.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 2 in tolerance band, the 24 in reach zone from the pillow and the 14 in minimum depth for a lamp base.',
    },
  },
  {
    key: 'sideboard-depth',
    version: '1.0.0',
    name: 'ReeWii Sideboard Depth Dataset',
    homepage: 'https://reewii.com/pages/sideboard-depth',
    numeric: ['length_in', 'depth_in', 'height_in', 'service_zone_in', 'walkway_in', 'room_span_in', 'top_area_sq_in'],
    required: ['id', 'sideboard_type', 'length_in', 'depth_in', 'height_in', 'service_zone_in', 'walkway_in', 'room_span_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published dining-room guidance: sideboard 15-18 in deep and 30-36 in high, with 36 in of floor in front for serving.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 36 in walkway behind the serving zone, the 20 in bar-cabinet depth and the top-area check.',
    },
  },
  {
    key: 'wall-art-height',
    version: '1.0.0',
    name: 'ReeWii Wall Art Hanging Height Dataset',
    homepage: 'https://reewii.com/pages/wall-art-hanging-height',
    numeric: ['furniture_width_in', 'furniture_top_in', 'art_height_in', 'gap_in', 'center_height_in', 'drift_from_museum_in', 'art_w_min_in', 'art_w_max_in', 'museum_center_in'],
    required: ['id', 'context', 'binding_rule', 'art_height_in', 'center_height_in', 'museum_center_in', 'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Published gallery and hanging guidance: centre at 57-60 in, 6-8 in of wall between the art and the furniture below it, art 2/3 to 3/4 the width of that furniture.',
      reewii_standard: 'ReeWii editorial standard. On this dataset it is the 57 in museum centre used as the tie-breaker and the 10 in maximum gap above a headboard.',
    },
  },
];

const path = 'datasets.json';
const doc = JSON.parse(fs.readFileSync(path, 'utf8'));
const have = new Set(doc.datasets.map((d) => d.key));
const added = [];
for (const d of NEW) {
  if (have.has(d.key)) continue;
  doc.datasets.push(d);
  added.push(d.key);
}
fs.writeFileSync(path, JSON.stringify(doc, null, 2) + '\n', 'utf8');
console.log(`datasets=${doc.datasets.length} added=${added.length}`);
console.log(added.join('\n'));
