// CSV -> JSON 构建（零依赖）。每个数据集一份 CSV，JSON 是给机器读的镜像。
// 数据集清单在 datasets.json；本脚本不写死任何字段名或文件名。
// 用法: node scripts/build.mjs
import { readFileSync, writeFileSync } from 'node:fs';

const CONFIG = JSON.parse(readFileSync('datasets.json', 'utf8'));
const LICENSE = 'CC-BY-4.0';
const PUBLISHER = { name: 'ReeWii', url: 'https://reewii.com' };
const REPOSITORY = 'https://github.com/REEWII-hub/reewii-open-data';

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

let built = 0;
for (const ds of CONFIG.datasets) {
  const csvPath = `data/${ds.key}.csv`;
  const outPath = `data/${ds.key}.json`;
  const raw = readFileSync(csvPath, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n').trim();
  const rows = parseCsv(raw);
  const header = rows[0].map((h) => h.trim());
  const numeric = new Set(ds.numeric || []);
  const num = (v) => (v === '' ? null : Number(v));

  // 键序与表头一致：CSV 一眼能对上 JSON，人读两份文件不用来回对照
  // URL 列为空时输出 null（空串会被下游当成"有链接但指错"）
  const data = rows.slice(1)
    .filter((r) => r.some((v) => v.trim() !== ''))
    .map((r) => Object.fromEntries(header.map((h, i) => {
      const v = (r[i] ?? '').trim();
      if (numeric.has(h)) return [h, num(v)];
      if (v === '' && h.endsWith('_url')) return [h, null];
      return [h, v];
    })));

  const out = {
    name: ds.name,
    version: ds.version,
    license: LICENSE,
    publisher: PUBLISHER,
    homepage: ds.homepage,
    repository: REPOSITORY,
    generated_at: new Date().toISOString().slice(0, 10),
    row_count: data.length,
    fields: header,
    source_types: ds.source_types,
    data,
  };

  writeFileSync(outPath, JSON.stringify(out, null, 2) + '\n', 'utf8');
  console.log(`built ${outPath}: ${data.length} rows, version ${ds.version}`);
  built++;
}
console.log(`datasets: ${built}`);
