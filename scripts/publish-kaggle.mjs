// Publishes the staged files to Kaggle through the official CLI. Requires ~/.kaggle/kaggle.json.
//   node scripts/publish-kaggle.mjs            -> dry run, checks credentials and payload
//   node scripts/publish-kaggle.mjs --push     -> kaggle datasets create, or version when it exists
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const SRC = path.join(ROOT, 'dist', 'kaggle');
const PUSH = process.argv.slice(2).includes('--push');
const meta = JSON.parse(fs.readFileSync(path.join(SRC, 'dataset-metadata.json'), 'utf8'));

const cred = path.join(os.homedir(), '.kaggle', 'kaggle.json');
const hasCred = fs.existsSync(cred);
const envCred = process.env.KAGGLE_USERNAME && process.env.KAGGLE_KEY;

console.log(`dataset     ${meta.id}`);
console.log(`title       ${meta.title}`);
console.log(`licence     ${meta.licenses.map((l) => l.name).join(', ')}`);
console.log(`files       ${fs.readdirSync(SRC).filter((f) => f.endsWith('.csv')).length} csv + metadata`);
console.log(`credentials ${hasCred ? cred : envCred ? 'env KAGGLE_USERNAME/KAGGLE_KEY' : 'MISSING'}`);

if (!PUSH) { console.log('\ndry run: pass --push once ~/.kaggle/kaggle.json exists'); process.exit(0); }
if (!hasCred && !envCred) {
  console.error('\nNo Kaggle credentials. https://www.kaggle.com/settings -> API -> Create New Token, save to %USERPROFILE%\\.kaggle\\kaggle.json');
  process.exit(1);
}

const py = path.join(ROOT, '.venv-pub', 'Scripts', 'python.exe');
const cli = path.join(ROOT, '.venv-pub', 'Scripts', 'kaggle.exe');
const kaggle = fs.existsSync(cli) ? [cli, []] : ['kaggle', []];
const run = (sub) => {
  console.log(`kaggle ${sub.join(' ')}`);
  return execFileSync(kaggle[0], [...kaggle[1], ...sub], { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
};

try {
  const out = run(['datasets', 'create', '-p', 'dist/kaggle', '--dir-mode', 'zip']);
  console.log(out.trim());
} catch (err) {
  const msg = `${err.stdout || ''}${err.stderr || ''}`;
  if (!/already exists|409/.test(msg)) { console.error(msg.slice(0, 800)); process.exit(1); }
  const notesFile = path.join(SRC, 'version-notes.md');
  fs.writeFileSync(notesFile, 'Adds eight layout datasets: kitchen island aisle, desk clearance, bookshelf depth, curtain rods, dresser clearance, nightstand height, sideboard depth and wall art height. Sixteen datasets, 170 rows.', 'utf8');
  const out = run(['datasets', 'version', '-p', 'dist/kaggle', '-m', 'v2.0.0: eight new datasets, 170 rows', '--dir-mode', 'zip']);
  console.log(out.trim());
}
console.log(`https://www.kaggle.com/datasets/${meta.id}`);
