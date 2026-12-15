// Publishes the repository to Zenodo and prints the DOI. Requires ZENODO_TOKEN.
//   node scripts/publish-zenodo.mjs              -> dry run, shows what would be uploaded
//   node scripts/publish-zenodo.mjs --publish    -> creates the deposition, uploads, publishes
//   add --sandbox to test against sandbox.zenodo.org first
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const DIST = path.join(ROOT, 'dist');
const args = process.argv.slice(2);
const PUBLISH = args.includes('--publish');
const SANDBOX = args.includes('--sandbox');
const TOKEN = process.env.ZENODO_TOKEN;
const BASE = SANDBOX ? 'https://sandbox.zenodo.org' : 'https://zenodo.org';
const VERSION = '2.0.0';

const metadata = JSON.parse(fs.readFileSync(path.join(DIST, 'zenodo-metadata.json'), 'utf8')).metadata;

// One archive keeps the deposition readable: data/, README, SOURCES, CITATION, LICENSE, datasets.json.
const zipPath = path.join(ROOT, `dist/reewii-open-data-v${VERSION}.zip`);
if (!fs.existsSync(zipPath)) {
  const stage = path.join(ROOT, 'dist', 'zenodo-stage');
  fs.rmSync(stage, { recursive: true, force: true });
  fs.mkdirSync(stage, { recursive: true });
  for (const f of ['README.md', 'SOURCES.md', 'CITATION.cff', 'LICENSE', 'datasets.json']) {
    if (fs.existsSync(path.join(ROOT, f))) fs.copyFileSync(path.join(ROOT, f), path.join(stage, f));
  }
  fs.cpSync(path.join(ROOT, 'data'), path.join(stage, 'data'), { recursive: true });
  execFileSync('powershell', ['-NoProfile', '-Command',
    `Compress-Archive -Path '${stage}\\*' -DestinationPath '${zipPath}' -Force`], { stdio: 'inherit' });
  fs.rmSync(stage, { recursive: true, force: true });
}
const zipSize = (fs.statSync(zipPath).size / 1024).toFixed(0);

console.log(`target      ${BASE}`);
console.log(`title       ${metadata.title}`);
console.log(`upload      ${path.basename(zipPath)} (${zipSize} KB)`);
console.log(`licence     ${metadata.license}`);
console.log(`creators    ${metadata.creators.map((c) => c.name).join(', ')}`);
console.log(`related     ${metadata.related_identifiers.length} identifiers`);

if (!PUBLISH) {
  console.log('\ndry run: pass --publish to create and publish the deposition');
  process.exit(0);
}
if (!TOKEN) {
  console.error('\nZENODO_TOKEN is not set. Create one at https://zenodo.org/account/settings/applications/tokens/new/');
  console.error('scopes needed: deposit:write, deposit:actions');
  process.exit(1);
}

const auth = { Authorization: `Bearer ${TOKEN}` };
const json = async (r) => {
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}: ${(await r.text()).slice(0, 400)}`);
  return r.json();
};

// 1. empty deposition
const dep = await fetch(`${BASE}/api/deposit/depositions`, {
  method: 'POST', headers: { ...auth, 'Content-Type': 'application/json' }, body: '{}',
}).then(json);
console.log(`deposition ${dep.id}`);

// 2. file upload straight to the bucket
const fileBuf = fs.readFileSync(zipPath);
await fetch(`${dep.links.bucket}/${encodeURIComponent(path.basename(zipPath))}`, {
  method: 'PUT', headers: auth, body: fileBuf,
}).then((r) => { if (!r.ok) throw new Error(`upload ${r.status}`); });
console.log('uploaded');

// 3. metadata
await fetch(`${BASE}/api/deposit/depositions/${dep.id}`, {
  method: 'PUT', headers: { ...auth, 'Content-Type': 'application/json' },
  body: JSON.stringify({ metadata }),
}).then(json);
console.log('metadata set');

// 4. publish
const done = await fetch(`${BASE}/api/deposit/depositions/${dep.id}/actions/publish`, { method: 'POST', headers: auth }).then(json);
console.log(`published  ${done.doi}  ${done.links.html}`);
fs.writeFileSync(path.join(ROOT, 'dist', 'zenodo-doi.txt'), `${done.doi}\n${done.links.html}\n`, 'utf8');
