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

  // generated_at 取 CSV 里最大的 last_verified，而不是跑脚本的当天：
  // 否则每天重建都会改动 16 个 JSON，CI 的"产物必须与源一致"检查必然报红。
  // 没有 last_verified 列时退回 SOURCE_DATE_EPOCH，再退回当天。
  const verifiedDates = data
    .map((r) => r.last_verified)
    .filter((v) => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v))
    .sort();
  const epoch = process.env.SOURCE_DATE_EPOCH
    ? new Date(Number(process.env.SOURCE_DATE_EPOCH) * 1000).toISOString().slice(0, 10)
    : null;
  const generatedAt = verifiedDates.length
    ? verifiedDates[verifiedDates.length - 1]
    : (epoch || new Date().toISOString().slice(0, 10));

  const out = {
    name: ds.name,
    version: ds.version,
    license: LICENSE,
    publisher: PUBLISHER,
    homepage: ds.homepage,
    repository: REPOSITORY,
    generated_at: generatedAt,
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
