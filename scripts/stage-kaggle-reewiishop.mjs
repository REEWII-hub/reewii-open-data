// Stages the same 16 CSV + README payload under the reewiishop Kaggle account.
// Copies dist/kaggle as-is, then rewrites id / Kaggle mirror URL / licence form / privacy.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const SRC = path.join(ROOT, 'dist', 'kaggle');
const OUT = path.join(ROOT, 'dist', 'kaggle-reewiishop');

fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const copy = (f) => fs.copyFileSync(path.join(SRC, f), path.join(OUT, f));
for (const f of fs.readdirSync(SRC)) if (f !== 'dataset-metadata.json') copy(f);

const meta = JSON.parse(fs.readFileSync(path.join(SRC, 'dataset-metadata.json'), 'utf8'));
const OLD = 'https://www.kaggle.com/datasets/reewii/reewii-open-data';
const NEW = 'https://www.kaggle.com/datasets/reewiishop/reewii-open-data';

meta.id = 'reewiishop/reewii-open-data';
meta.isPrivate = false;
meta.licenses = [{ name: 'CC-BY-4.0' }];
meta.expectedUpdateFrequency = 'monthly';
if (typeof meta.description === 'string') meta.description = meta.description.split(OLD).join(NEW);
if (Array.isArray(meta.resources)) {
  for (const r of meta.resources) {
    if (typeof r.description === 'string' && r.description.includes('Kaggle')) {
      r.description = r.description.split(OLD).join(NEW);
    }
  }
} else {
  // create-style payload carries file + column details under resources
  meta.resources = (meta.data || []).map((d) => ({
    path: d.name,
    description: d.description,
    ...(d.columns ? { schema: { fields: d.columns } } : {}),
  }));
}
if (Array.isArray(meta.data)) {
  meta.data = meta.data.map((d) => ({
    ...d,
    description: typeof d.description === 'string' ? d.description.split(OLD).join(NEW) : d.description,
  }));
}

fs.writeFileSync(path.join(OUT, 'dataset-metadata.json'), JSON.stringify(meta, null, 2) + '\n', 'utf8');

const files = fs.readdirSync(OUT).filter((f) => f !== 'dataset-metadata.json');
console.log(`staged ${files.length} files -> ${OUT}`);
console.log(`id ${meta.id}`);
console.log(`licence ${JSON.stringify(meta.licenses)}`);
console.log(`resources ${Array.isArray(meta.resources) ? meta.resources.length : 0}, data ${Array.isArray(meta.data) ? meta.data.length : 0}`);
console.log(`description ${meta.description.length} chars, kaggle mirror -> ${meta.description.includes(NEW) ? 'reewiishop' : 'MISSING'}`);
