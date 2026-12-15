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

// Kaggle creates CLI uploads as private unless the metadata says otherwise, and a private
// dataset is invisible to search, to notebooks and to the API, so pin it here every run.
meta.isPrivate = false;
fs.writeFileSync(path.join(SRC, 'dataset-metadata.json'), JSON.stringify(meta, null, 2) + '\n', 'utf8');
// The CLI writes per-file upload state into $TEMP/.kaggle-uploads and does not create the folder
// on Windows; without it every file fails with ENOENT.
fs.mkdirSync(path.join(os.tmpdir(), '.kaggle-uploads'), { recursive: true });

try {
  const out = run(['datasets', 'create', '-p', 'dist/kaggle', '--dir-mode', 'zip']);
  console.log(out.trim());
} catch (err) {
  const msg = `${err.stdout || ''}${err.stderr || ''}`;
  // Kaggle words this differently depending on the endpoint: "already exists", "409", or
  // "requested slug ... is already in use". All three mean: push a version instead.
  if (!/already exists|already in use|409/i.test(msg)) { console.error(msg.slice(0, 800)); process.exit(1); }
  const notesFile = path.join(SRC, 'version-notes.md');
  fs.writeFileSync(notesFile, 'Adds eight layout datasets: kitchen island aisle, desk clearance, bookshelf depth, curtain rods, dresser clearance, nightstand height, sideboard depth and wall art height. Sixteen datasets, 170 rows.', 'utf8');
  const out = run(['datasets', 'version', '-p', 'dist/kaggle', '-m', 'v2.0.0: eight new datasets, 170 rows', '--dir-mode', 'zip']);
  console.log(out.trim());
}
console.log(`https://www.kaggle.com/datasets/${meta.id}`);
