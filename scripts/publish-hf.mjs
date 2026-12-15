// Publishes the staged dataset card to Hugging Face.
//   node scripts/publish-hf.mjs                 -> dry run
//   node scripts/publish-hf.mjs --push          -> creates reewii/reewii-open-data and uploads dist/huggingface
//   node scripts/publish-hf.mjs --push --repo=<owner/name>
//
// Requires HF_TOKEN (write scope). The upload itself goes through huggingface_hub
// (scripts/_hf_upload.py) because Hub's raw /commit NDJSON payload changed shape and
// the library tracks it; the hand-rolled fetch version now 400s.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const SRC = path.join(ROOT, 'dist', 'huggingface');
const arg = process.argv.slice(2);
const PUSH = arg.includes('--push');
const repoArg = arg.find((a) => a.startsWith('--repo='));
const REPO = repoArg ? repoArg.split('=')[1] : 'reewii/reewii-open-data';
const TOKEN = process.env.HF_TOKEN || process.env.HUGGINGFACE_TOKEN;

const files = fs.readdirSync(path.join(SRC, 'data'));
const card = path.join(SRC, 'README.md');
console.log(`repo        ${REPO} (dataset)`);
console.log(`card        README.md ${(fs.statSync(card).size / 1024).toFixed(1)} KB`);
console.log(`data files  ${files.length} csv + CITATION.cff`);
console.log(`page        https://huggingface.co/datasets/${REPO}`);

if (!PUSH) { console.log('\ndry run: pass --push with HF_TOKEN set'); process.exit(0); }
if (!TOKEN) {
  console.error('\nHF_TOKEN is not set. Create one at https://huggingface.co/settings/tokens (write).');
  process.exit(1);
}

const py = path.join(ROOT, '.venv-pub', 'Scripts', 'python.exe');
const runner = fs.existsSync(py) ? py : 'python';
try {
  const out = execFileSync(runner, [path.join(ROOT, 'scripts', '_hf_upload.py'), REPO], {
    cwd: ROOT,
    encoding: 'utf8',
    env: { ...process.env, HF_TOKEN: TOKEN },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  console.log(out.trim());
} catch (err) {
  console.error(`${err.stdout || ''}${err.stderr || ''}`.slice(0, 1200));
  console.error('\nIf huggingface_hub is missing: python -m pip install huggingface_hub');
  process.exit(1);
}
