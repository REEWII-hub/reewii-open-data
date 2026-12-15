// Publishes the staged dataset card to Hugging Face. Requires HF_TOKEN (write scope).
//   node scripts/publish-hf.mjs             -> dry run
//   node scripts/publish-hf.mjs --push      -> creates REEWII/reewii-open-data and uploads dist/huggingface
//   --repo=<owner/name> overrides the repo id
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const SRC = path.join(ROOT, 'dist', 'huggingface');
const arg = process.argv.slice(2);
const PUSH = arg.includes('--push');
const repoArg = arg.find((a) => a.startsWith('--repo='));
const REPO = repoArg ? repoArg.split('=')[1] : 'REEWII/reewii-open-data';
const TOKEN = process.env.HF_TOKEN || process.env.HUGGINGFACE_TOKEN;

const files = fs.readdirSync(path.join(SRC, 'data'));
console.log(`repo        ${REPO} (dataset)`);
console.log(`card        README.md ${(fs.statSync(path.join(SRC, 'README.md')).size / 1024).toFixed(1)} KB`);
console.log(`data files  ${files.length} csv + CITATION.cff`);

if (!PUSH) { console.log('\ndry run: pass --push with HF_TOKEN set'); process.exit(0); }
if (!TOKEN) { console.error('\nHF_TOKEN is not set. Create one at https://huggingface.co/settings/tokens (write).'); process.exit(1); }

const auth = { Authorization: `Bearer ${TOKEN}` };
const check = async (r) => { if (!r.ok) throw new Error(`${r.status} ${r.statusText}: ${(await r.text()).slice(0, 300)}`); return r; };

// 1. create the dataset repo (no-op if it already exists)
await fetch('https://huggingface.co/api/repos/create', {
  method: 'POST',
  headers: { ...auth, 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: REPO.split('/')[1], organization: REPO.split('/')[0] === 'REEWII' ? 'REEWII' : undefined, type: 'dataset', private: false }),
}).then(async (r) => {
  const t = await r.text();
  console.log(r.ok ? 'repo created' : `repo create: ${r.status} ${t.slice(0, 120)}`);
});

// 2. one commit with every file, base64 in a newline-delimited JSON body
const lines = [];
const add = (p, content, isBinary) => lines.push(JSON.stringify({
  key: p,
  value: isBinary ? content : fs.readFileSync(content, 'utf8'),
  encoding: isBinary ? 'base64' : undefined,
}));

const walk = (dir, prefix = '') => {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) walk(full, `${prefix}${e.name}/`);
    else if (e.name.endsWith('.csv')) add(`${prefix}${e.name}`, fs.readFileSync(full).toString('base64'), true);
    else add(`${prefix}${e.name}`, full, false);
  }
};
walk(SRC);

const r = await fetch(`https://huggingface.co/api/datasets/${REPO}/commit/main`, {
  method: 'POST',
  headers: { ...auth, 'Content-Type': 'application/x-ndjson' },
  body: lines.join('\n'),
});
await check(r);
console.log(`uploaded    https://huggingface.co/datasets/${REPO}`);
