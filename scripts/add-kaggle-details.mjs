// Adds per-file descriptions and column descriptors to the Kaggle metadata payload.
// Kaggle reads them from dist/kaggle/dataset-metadata.json -> resources[]; the CLI maps
// each resource to a file description plus a column list (see kaggle_api_extended.metadata_update).
// Run after build-publication-assets.mjs, then: kaggle datasets metadata reewii/reewii-open-data -p dist/kaggle

import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const META = path.join(ROOT, 'dist', 'kaggle', 'dataset-metadata.json');
const DATA = path.join(ROOT, 'data');

const FILE_DOC = {
  'furniture-clearances.csv':
    'One row per furniture type by dimension type: the minimum, recommended and maximum figure, the unit, and the condition it applies under. The index table — start here when you do not know which per-type table you need.',
  'mattress-sizes.csv':
    'Mattress sizes in inches and centimetres with the frame, headboard and maker tolerance each one implies, then the walkway and foot clearance a bed needs in a real room.',
  'sofa-seat-room.csv':
    'Seating capacity by sofa configuration: overall width and depth, end and back clearance, front walkway, and the room depth once a coffee table is added.',
  'dining-table-room.csv':
    'Dining tables by shape and seat count: table length and width, inches per seat, pull-out distance, and the room length and width needed to walk behind seated diners.',
  'coffee-table-room.csv':
    'Coffee table length and depth matched to sofa width and seat count, with the sofa-to-table gap and the walkway that has to survive on the far side.',
  'tv-viewing-distance.csv':
    'Screen size to viewing distance at 40, 30 and 20 degree viewing angles, plus the room depth once the sofa and the walkway behind it are counted.',
  'rug-size-room.csv':
    'Rug size per furniture and room pairing: the clearance rule being applied, the resulting minimum rug, and the nearest standard size that satisfies it.',
  'kitchen-island-aisle.csv':
    'Kitchen island aisle widths by scenario: work aisle, secondary aisle, seating overhang and the passage behind stools, plus appliance clearance.',
  'desk-chair-clearance.csv':
    'Desk size by type and seat count with chair pull-out, knee depth and walkway, and the room depth the combination consumes.',
  'closet-depth-sizes.csv':
    'Closet interior depth by door type: what the door and its swing take, the usable interior, rod and shelf depth, and the aisle needed in front.',
  'wardrobe-closet-depth.csv':
    'Closet interior depth by door type: what the door and its swing take, the usable interior, rod and shelf depth, and the aisle needed in front.',
  'bookshelf-depth.csv':
    'Shelf depth by book class: how much of the shelf a real book uses, how much depth is wasted, and the aisle needed to read a spine.',
  'dresser-clearance.csv':
    'Dresser width, depth and drawer pull distance, with the side and walkway clearance a bedroom needs to open every drawer.',
  'nightstand-height.csv':
    'Nightstand height relative to the mattress top, with top width and depth, the gap to the bed, and the pair width for two nightstands.',
  'sideboard-depth.csv':
    'Sideboard length, depth and height with the service zone in front, the walkway behind it and the top surface area available for serving.',
  'wall-art-height.csv':
    'Hanging height by context: the rule that binds, the furniture top it relates to, the resulting centre height, and how far that drifts from museum centre.',
  'curtain-rod-length.csv':
    'Rod length and panel width for a given window: side extension, stack-back when the curtains are open, height above the frame and the ceiling room left over.',
};

const COLUMN_DOC = {
  id: 'Stable row id, unique inside this table and unchanged between versions (for example F07, Q03).',
  source_type:
    'What the figure rests on: published_standard, industry_standard, published_guidance, code, or reewii_standard. reewii_standard marks our own constant, never a code requirement.',
  source_ref: 'Short citation for the figure: the standard with its clause, or the manufacturer spec sheet.',
  source_url: 'Link to the source behind source_ref.',
  last_verified: 'Date the source was last checked against this row.',
  unit: 'Unit the min, recommended and max values are expressed in (in, or degrees where noted).',
  constraint_condition: 'The situation the figure applies to, for example "drawer fully open" or "two people passing".',
  source_ref_note: 'Free-text note about how the source was read.',

  // furniture-clearances
  item: 'Furniture type the row describes.',
  dimension_type: 'Which measurement the row gives: width, depth, height or clearance.',
  min_value: 'Lowest figure that still works in the cited condition.',
  recommended_value: 'Figure ReeWii recommends when the room allows it.',
  max_value: 'Upper bound beyond which the piece stops fitting the stated condition.',

  // mattress
  size: 'Mattress size label as sold in the US (Twin, Full, Queen, King, California King).',
  size_class: 'Grouping used by frame and bedding makers.',
  width_in: 'Mattress width in inches.',
  length_in: 'Mattress length in inches.',
  width_cm: 'Mattress width converted to centimetres.',
  length_cm: 'Mattress length converted to centimetres.',
  maker_tolerance_in: 'Selling tolerance between nominal and actual mattress size.',
  frame_rail_in: 'Width the bed frame rail adds on each side.',
  headboard_in: 'Depth the headboard occupies.',
  frame_width_in: 'Overall frame width once rails are included.',
  frame_length_in: 'Overall frame length once the headboard is included.',
  walkway_side_in: 'Walkway left beside the bed.',
  clearance_foot_in: 'Floor left at the foot of the bed for dressing and drawers.',
  room_width_in: 'Room width the listed arrangement needs.',
  room_length_in: 'Room length the listed arrangement needs.',
  typical_sleepers: 'How many adults the size is normally bought for.',

  // sofa
  config: 'Sofa configuration: loveseat, three-seat, sectional and so on.',
  seats: 'Seats the configuration provides.',
  depth_in: 'Sofa depth in inches.',
  width_cm: 'Overall width converted to centimetres.',
  depth_cm: 'Overall depth converted to centimetres.',
  end_clear_in: 'Clearance left at each end of the sofa.',
  back_clear_in: 'Gap needed behind the sofa, for example for a recliner.',
  front_walkway_in: 'Walkway between the sofa front and the next obstacle.',
  room_width_in: 'Room width required by this arrangement.',
  room_depth_in: 'Room depth required by this arrangement.',
  coffee_gap_in: 'Gap between sofa front and coffee table.',
  coffee_table_depth_in: 'Depth of the coffee table in the pairing.',
  walkway_past_table_in: 'Walkway left past the coffee table.',
  room_depth_coffee_in: 'Room depth once the coffee table is included.',
  typical_room: 'Room size class the arrangement normally appears in.',

  // dining
  shape: 'Table shape: rectangular, round, oval, square.',
  size_label: 'Retail size label for the table.',
  seats_max: 'Maximum seats the table holds with the table ends used.',
  per_seat_in: 'Linear inches of table edge allowed per seated person.',
  pull_out_in: 'Space a seated diner needs behind the chair when getting up.',
  walkway_behind_in: 'Walkway left behind seated diners.',
  room_length_in: 'Room length the table needs.',
  room_width_in: 'Room width the table needs.',
  room_length_walk_in: 'Room length once a walkway behind diners is added.',
  room_width_walk_in: 'Room width once a walkway behind diners is added.',

  // coffee table
  layout: 'Sofa and table arrangement being described.',
  sofa_width_in: 'Sofa width the table is matched to.',
  sofa_depth_in: 'Sofa depth in the arrangement.',
  seat_height_in: 'Seat height, which sets the usable table height range.',
  table_length_min_in: 'Shortest table that still serves the sofa.',
  table_length_max_in: 'Longest table that still leaves the sofa ends clear.',
  table_depth_in: 'Coffee table depth in inches.',
  table_height_in: 'Coffee table height in inches.',
  gap_in: 'Gap between the sofa front and the table edge.',
  walkway_in: 'Walkway left around the table.',

  // tv
  screen_size_in: 'Diagonal screen size in inches.',
  aspect: 'Screen aspect ratio assumed for the width and height conversion.',
  screen_w_in: 'Screen width implied by size and aspect.',
  screen_h_in: 'Screen height implied by size and aspect.',
  frame_w_in: 'Overall width including the bezel.',
  frame_h_in: 'Overall height including the bezel.',
  dist_immersive_40_in: 'Viewing distance at a 40 degree viewing angle (immersive).',
  dist_recommended_30_in: 'Viewing distance at a 30 degree viewing angle (mixed use).',
  dist_relaxed_20_in: 'Viewing distance at a 20 degree viewing angle (relaxed).',
  mount_center_in: 'Height of the screen centre above the floor.',

  // rug
  furniture: 'Furniture grouping the rug is sized for.',
  room: 'Room the pairing applies to.',
  rule: 'The clearance rule applied: front legs on, all legs on, or full furniture clearance.',
  furniture_width_in: 'Width of the furniture group.',
  furniture_depth_in: 'Depth of the furniture group.',
  side_clearance_in: 'Rug extension beyond the furniture on each side.',
  front_clearance_in: 'Rug extension in front of the furniture.',
  back_clearance_in: 'Rug extension behind the furniture.',
  rug_min_width_in: 'Minimum rug width the rule produces.',
  rug_min_depth_in: 'Minimum rug depth the rule produces.',
  nearest_standard: 'Nearest standard retail rug size that satisfies the minimum.',
  standard_width_in: 'Width of that standard size.',
  standard_depth_in: 'Depth of that standard size.',
  orientation: 'How the standard size should be turned to fit the room.',

  // kitchen island
  scenario: 'Seating and work situation being described.',
  layout: 'Island and run arrangement.',
  aisle_work_in: 'Work aisle between island and the facing run.',
  aisle_other_in: 'Secondary aisle width.',
  overhang_in: 'Counter overhang for seating.',
  seat_zone_in: 'Depth of the seating zone behind the counter.',
  passage_behind_stools_in: 'Passage left behind occupied stools.',
  appliance_clear_in: 'Clearance in front of an open appliance door.',
  appliance_zone_in: 'Zone the appliance door needs when open.',
  island_depth_in: 'Island depth including overhang.',
  room_span_in: 'Room span the layout needs.',

  // desk
  desk_type: 'Desk type: writing, computer, standing, corner.',
  width_in: 'Desk width in inches.',
  height_in: 'Desk height in inches.',
  people: 'Number of people the desk is sized for.',
  width_per_person_in: 'Linear inches allowed per person.',
  chair_pull_in: 'Space the chair needs to pull out and stand up.',
  knee_depth_in: 'Knee clearance depth under the desk.',

  // closet / wardrobe
  closet_type: 'Closet type: reach-in, walk-in, wardrobe.',
  door_type: 'Door type: hinged, sliding, bifold, open.',
  opening_in: 'Door opening width.',
  interior_depth_in: 'Usable interior depth after the door zone.',
  door_zone_in: 'Depth the door and its hardware take out of the closet interior.',
  swing_in: 'Depth a hinged door adds to the footprint when open.',
  footprint_in: 'Total floor depth the closet occupies with its door.',
  aisle_effective_in: 'Aisle width left usable after the door is open.',
  opposite_depth_in: 'Depth of whatever faces the closet across the aisle.',
  rod_height_in: 'Height of the hanging rod above the floor.',
  shelf_depth_in: 'Depth of the shelf above the rod.',
  typical_use: 'The storage use the configuration is normally bought for.',

  // curtain
  window_width_in: 'Window width, frame to frame.',
  window_height_in: 'Window height, frame to floor or frame to top.',
  rod_length_in: 'Rod length produced by the side extension rule.',
  extension_per_side_in: 'Extension beyond the frame on each side.',
  panel_pair_width_in: 'Combined width of the two panels before gathering.',
  panel_each_in: 'Width of each panel.',
  stack_back_each_in: 'Width each panel takes when pushed open.',
  rod_above_frame_in: 'Distance the rod sits above the window frame.',
  ceiling_height_in: 'Ceiling height, which caps how high the rod can go.',
  ceiling_left_in: 'Room left between the rod and the ceiling.',

  // bookshelf
  shelf_type: 'Shelf type being described.',
  book_class: 'Book size class the shelf is meant for.',
  interior_depth_in: 'Shelf depth from front edge to back panel.',
  deepest_item_in: 'Deepest item the shelf is expected to hold.',
  used_depth_in: 'Shelf depth the item actually uses.',
  depth_waste_in: 'Depth left unused behind the item.',
  back_clearance_in: 'Clearance needed behind the shelf.',
  aisle_in: 'Aisle needed in front of the shelf.',
  aisle_kind: 'What the aisle is for: browsing, reading, passing.',
  where: 'Where the shelf sits in the room.',

  // dresser
  dresser_type: 'Dresser type: standard, tall, wide.',
  drawers: 'Number of drawers.',
  drawer_depth_in: 'Depth of a drawer box.',
  drawer_pull_in: 'Distance a drawer projects when fully open.',
  side_clearance_in: 'Clearance left beside the dresser.',
  use_case: 'The use the row assumes.',

  // nightstand
  bed_size: 'Bed size the nightstand is paired with.',
  mattress_thickness_in: 'Mattress thickness, which sets the top height.',
  bed_base_height_in: 'Height of the bed base or frame.',
  mattress_top_in: 'Height of the mattress top above the floor.',
  nightstand_h_min_in: 'Lowest nightstand height that still works.',
  nightstand_h_max_in: 'Highest nightstand height that still works.',
  nightstand_w_in: 'Nightstand width.',
  nightstand_d_in: 'Nightstand depth.',
  gap_to_bed_in: 'Gap between nightstand and bed.',
  reach_zone_in: 'Distance a person can reach from lying down.',
  pair_width_in: 'Wall width two nightstands and the bed need.',

  // sideboard
  sideboard_type: 'Sideboard type: dining, media, entry.',
  service_zone_in: 'Zone kept clear in front for serving.',
  room_span_in: 'Wall span the sideboard and its clearances need.',
  top_area_sq_in: 'Usable top surface area in square inches.',

  // wall art
  context: 'Where the art hangs: above sofa, above bed, gallery wall, hallway.',  binding_rule: 'The rule that decides the height in this context.',
  furniture_width_in: 'Width of the furniture the art relates to.',
  furniture_top_in: 'Height of that furniture top above the floor.',
  art_height_in: 'Height of the piece being hung.',
  gap_in: 'Gap between furniture top and the bottom of the art.',
  center_height_in: 'Resulting centre height of the art above the floor.',
  drift_from_museum_in: 'How far that centre sits from museum standard centre height.',
  art_w_min_in: 'Narrowest art width that still looks right at this scale.',
  art_w_max_in: 'Widest art width that still looks right at this scale.',
  museum_center_in: 'Museum standard centre height used as the reference.',
  piece_class: 'Size class of the piece being hung.',
};

const INTEGER = new Set(['seats', 'seats_max', 'people', 'drawers', 'typical_sleepers']);
const isNumeric = (name) =>
  INTEGER.has(name) ||
  /(_in|_cm)$/.test(name) ||
  /(_value|_sq_in|_width|_height|_depth|_length)$/.test(name) ||
  /^dist_|^table_|^rug_|^room_|^aisle|^nightstand_|^art_|^standard_|^frame_|^screen_|^mattress_|^island_|^overhang|^seat_zone|^passage|^appliance_|^gap_|^pull_out|^per_seat|^walkway|^end_clear|^back_clear|^front_|^side_clearance|^clearance_|^reach_zone|^pair_width|^top_area/.test(name);

const typeOf = (name) => (INTEGER.has(name) ? 'integer' : isNumeric(name) ? 'number' : 'string');

const meta = JSON.parse(fs.readFileSync(META, 'utf8'));
delete meta.data;
// The metadata-update endpoint takes the display name for the licence and the lowercase
// enum for the update frequency; the create payload uses the slug form instead.
meta.licenses = [{ name: 'Attribution 4.0 International (CC BY 4.0)' }];
meta.expectedUpdateFrequency = 'monthly';

const files = fs.readdirSync(DATA).filter((f) => f.endsWith('.csv')).sort();
const missingDoc = [];

const resources = [
  {
    path: 'README.md',
    description:
      'Card for the whole collection: what each of the 16 tables answers, how rows are sourced and tagged, licence and citation, and where the same data lives on Zenodo (DOI), Hugging Face and GitHub.',
  },
];

for (const file of files) {
  const header = fs.readFileSync(path.join(DATA, file), 'utf8').split(/\r?\n/)[0].trim();
  const cols = header.split(',').map((c) => c.trim());
  const fields = cols.map((name) => {
    if (!COLUMN_DOC[name]) missingDoc.push(`${file}:${name}`);
    return { name, type: typeOf(name), description: COLUMN_DOC[name] || '' };
  });
  resources.push({
    path: file,
    description: FILE_DOC[file] || '',
    schema: { fields },
  });
}

meta.resources = resources;
// The metadata-update endpoint builds its file list from `data` when present; `resources`
// is the create-style form. Send both so either code path in the CLI picks the details up.
meta.data = resources.map((r) => ({
  name: r.path,
  description: r.description,
  ...(r.schema ? { columns: r.schema.fields } : {}),
}));
fs.writeFileSync(META, JSON.stringify(meta, null, 2), 'utf8');

const undocumentedFiles = files.filter((f) => !FILE_DOC[f]);
console.log(`resources: ${resources.length} (1 README + ${files.length} csv)`);
console.log(`columns documented: ${resources.reduce((n, r) => n + (r.schema?.fields.filter((f) => f.description).length || 0), 0)}`);
if (missingDoc.length) console.log(`undocumented columns (${missingDoc.length}): ${missingDoc.slice(0, 20).join(', ')}`);
if (undocumentedFiles.length) console.log(`undocumented files: ${undocumentedFiles.join(', ')}`);
