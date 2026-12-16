// Repoints every Kaggle reference from the retired `reewii` account to `reewiishop`.
// Skips the venv, node_modules, release zips and the staging script that intentionally
// holds both the old and the new slug.
import fs from 'node:fs';
import path from 'node:path';

const ROOTS = [
  'C:/Users/Administrator/Doubao/chats/2026-12-15/new-chat/reewii-open-data',
  'C:/Users/Administrator/Doubao/chats/2026-12-15/new-chat/reewii-seo',
];
const OLD = 'kaggle.com/datasets/reewiishop/reewii-open-data';
const NEW = 'kaggle.com/datasets/reewiishop/reewii-open-data';
const SKIP_DIRS = new Set(['.venv-pub', 'node_modules', '.git', 'kaggle-meta-check', 'kaggle-reewiishop', '.venv']);
const SKIP_FILES = new Set(['stage-kaggle-reewiishop.mjs', 'fix-kaggle-mojibake.mjs']);
const EXT = new Set(['.mjs', '.js', '.html', '.json', '.md', '.ps1', '.ipynb', '.cff', '.txt', '.liquid', '.csv', '.toml']);

const changed = [];
const walk = (dir) => {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (SKIP_DIRS.has(entry.name)) continue;
      walk(path.join(dir, entry.name));
      continue;
    }
    if (!EXT.has(path.extname(entry.name))) continue;
    if (SKIP_FILES.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    const text = fs.readFileSync(full, 'utf8');
    if (!text.includes(OLD)) continue;
    const hits = text.split(OLD).length - 1;
    fs.writeFileSync(full, text.split(OLD).join(NEW), 'utf8');
    changed.push(`${path.relative('C:/Users/Administrator/Doubao/chats/2026-12-15/new-chat', full)} (${hits})`);
  }
};

for (const root of ROOTS) walk(root);
console.log(`updated ${changed.length} files`);
changed.forEach((c) => console.log(' ', c));
