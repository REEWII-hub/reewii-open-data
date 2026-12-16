// Repairs the double-encoded dash sequences left in the Kaggle metadata description and
// file blurbs (they render as "闁?" / "鈥?" on the public page) and reports whatever remains.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const file = path.join(ROOT, 'dist', 'kaggle-reewiishop', 'dataset-metadata.json');
const meta = JSON.parse(fs.readFileSync(file, 'utf8'));

const BAD = /[\u9000-\u9fff\ufffd]{1,3}\?/g;
const hits = [];
const fix = (s, where) => {
  if (typeof s !== 'string') return s;
  const matches = s.match(BAD);
  if (matches) hits.push(`${where}: ${[...new Set(matches)].join(' ')}`);
  return s.replace(BAD, '—');
};

meta.description = fix(meta.description, 'description');
meta.subtitle = fix(meta.subtitle, 'subtitle');
for (const r of meta.resources || []) r.description = fix(r.description, `resource:${r.path}`);
for (const d of meta.data || []) d.description = fix(d.description, `data:${d.name}`);

fs.writeFileSync(file, JSON.stringify(meta, null, 2) + '\n', 'utf8');
console.log('repaired locations:', hits.length);
hits.slice(0, 12).forEach((h) => console.log(' ', h));
const text = JSON.stringify(meta);
console.log('remaining replacement chars:', (text.match(/\ufffd/g) || []).length);
console.log('em dashes now:', (text.match(/—/g) || []).length);
