// Appends four new datasets to datasets.json (idempotent: existing keys are replaced). Run once.
import fs from 'node:fs';

const NEW = [
  {
    key: 'doorway-stair-clearance',
    version: '1.0.0',
    name: 'ReeWii Doorway, Stair & Corridor Clearance Dataset',
    homepage: 'https://reewii.com/pages/doorway-stair-clearance',
    numeric: ['opening_width_in', 'opening_height_in', 'corridor_width_in', 'item_w_in', 'item_d_in', 'item_h_in',
      'passable_width_in', 'passable_height_in', 'width_margin_in', 'height_margin_in', 'turn_margin_in'],
    required: ['id', 'context', 'opening_class', 'opening_width_in', 'item_class', 'carry_mode', 'verdict',
      'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'ADA 2010 Standards (32 in clear door opening, 36 in accessible route) and IRC R311.2 / R311.6 / R311.7.1 (32 in egress door, 36 in hallway, 36 in stair), with the 80 in standard interior door height.',
      reewii_standard: 'ReeWii editorial standard. Used where the carriage method changes which section clears the opening: a sofa on its side clears at its depth, a rolled mattress at its coil diameter.',
    },
  },
  {
    key: 'bar-stool-height',
    version: '1.0.0',
    name: 'ReeWii Bar Stool & Counter Height Dataset',
    homepage: 'https://reewii.com/pages/bar-stool-height',
    numeric: ['counter_height_in', 'gap_min_in', 'gap_max_in', 'seat_height_in', 'actual_gap_in',
      'footrest_height_in', 'knee_clearance_in'],
    required: ['id', 'context', 'counter_class', 'counter_height_in', 'seat_height_in', 'actual_gap_in', 'verdict',
      'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'Standard millwork heights: 30 in dining table, 36 in kitchen counter, 42 in bar counter, with the seat 10-12 in below the surface it serves and a footrest 8-10 in below the seat.',
      reewii_standard: 'ReeWii editorial standard. The 11 in midpoint of the 10-12 in seat gap is used as the tie-breaker, and the footrest is fixed at 9 in below the seat so rows stay comparable across surfaces.',
    },
  },
  {
    key: 'bedroom-circulation',
    version: '1.0.0',
    name: 'ReeWii Bedroom Circulation & Aisle Dataset',
    homepage: 'https://reewii.com/pages/bedroom-circulation',
    numeric: ['bed_w_in', 'bed_l_in', 'side_aisle_in', 'foot_aisle_in', 'need_room_w_in', 'need_room_l_in',
      'room_w_in', 'room_l_in', 'slack_w_in', 'slack_l_in'],
    required: ['id', 'bed_class', 'bed_w_in', 'bed_l_in', 'side_aisle_in', 'foot_aisle_in',
      'need_room_w_in', 'need_room_l_in', 'binding_dimension', 'aisle_rule', 'verdict',
      'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard'],
    source_types: {
      published_standard: 'ADA 2010 Standards 305.3 (36 in accessible route) plus residential design guidance allowing a 24 in passage where the room is not on an accessible route, and US bedding standard mattress sizes (twin 38x75, full 54x75, queen 60x80, king 76x80, cal king 72x84 in).',
    },
  },
  {
    key: 'bathroom-vanity-clearance',
    version: '1.0.0',
    name: 'ReeWii Bathroom Vanity Clearance Dataset',
    homepage: 'https://reewii.com/pages/bathroom-vanity-clearance',
    numeric: ['vanity_w_in', 'vanity_d_in', 'room_w_in', 'room_d_in', 'front_space_in', 'door_swing_in',
      'front_clear_in', 'clear_required_in', 'turning_diameter_in', 'turning_required_in',
      'knee_height_in', 'knee_required_in'],
    required: ['id', 'vanity_class', 'vanity_d_in', 'front_clear_in', 'knee_height_in', 'clearance_rule', 'verdict',
      'source_type', 'source_ref', 'last_verified'],
    needs_url: ['published_standard', 'reewii_standard'],
    source_types: {
      published_standard: 'ADA 2010 Standards: 305.3 clear floor space 30 x 48 in, 304.3.1 turning space of a 60 in diameter circle, 604.6 knee and toe clearance 27 in high, 606.3 lavatory rim 34 in maximum.',
      reewii_standard: 'ReeWii editorial standard. Where a room is not on an accessible route the 24 in residential passage is used as the floor, while the 30 x 48 in clear space is still reported so the same row can be checked against ADA.',
    },
  },
];

const path = 'datasets.json';
const cfg = JSON.parse(fs.readFileSync(path, 'utf8'));
const keys = new Set(NEW.map((d) => d.key));
const before = cfg.datasets.length;
cfg.datasets = cfg.datasets.filter((d) => !keys.has(d.key)).concat(NEW);
fs.writeFileSync(path, JSON.stringify(cfg, null, 2) + '\n', 'utf8');
console.log(`datasets: ${before} -> ${cfg.datasets.length}（新增/替换 ${NEW.length} 条：${[...keys].join(', ')}）`);
