// CSV -> JSON 构建（零依赖）。CSV 是唯一事实源，JSON 是给机器读的镜像。
// 用法: node scripts/build.mjs
import { readFileSync, writeFileSync } from 'node:fs';

const CSV = 'data/furniture-clearances.csv';
const OUT = 'data/furniture-clearances.json';
const VERSION = '1.0.0';

const raw = readFileSync(CSV, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n').trim();

// 支持双引号包裹、内含逗号的字段
function parseCsv(text) {
  const rows = [];
  let row = [], field = '', inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') inQuotes = false;
      else field += c;
    } else if (c === '"') inQuotes = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else field += c;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  return rows;
}

const rows = parseCsv(raw);
const header = rows[0];
const records = rows.slice(1).map((r) => Object.fromEntries(header.map((h, i) => [h, (r[i] ?? '').trim()])));

const num = (v) => (v === '' ? null : Number(v));
const data = records.map((r) => ({
  id: r.id,
  item: r.item,
  dimension_type: r.dimension_type,
  min_value: num(r.min_value),
  recommended_value: num(r.recommended_value),
  max_value: num(r.max_value),
  unit: r.unit,
  constraint_condition: r.constraint_condition,
  source_type: r.source_type,
  source_ref: r.source_ref,
  source_url: r.source_url || null,
  last_verified: r.last_verified,
}));

const out = {
  name: 'ReeWii Furniture Clearance & Dimension Dataset',
  version: VERSION,
  license: 'CC-BY-4.0',
  publisher: { name: 'ReeWii', url: 'https://reewii.com' },
  homepage: 'https://reewii.com/pages/furniture-clearance-dimensions',
  repository: 'https://github.com/REEWII-hub/reewii-open-data',
  generated_at: new Date().toISOString().slice(0, 10),
  row_count: data.length,
  fields: header,
  source_types: {
    code: 'US accessibility code, quoted with section number',
    standard_body: 'US federal regulation, quoted with CFR part',
    reewii_standard: 'ReeWii editorial standard, our own measurement-based rule. Not a code requirement.',
  },
  data,
};

writeFileSync(OUT, JSON.stringify(out, null, 2) + '\n', 'utf8');
console.log(`built ${OUT}: ${data.length} rows, version ${VERSION}`);
