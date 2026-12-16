// One-off: publish a NEW VERSION of the existing Zenodo record (keeps the concept DOI).
//   node scripts/_zenodo-newversion.mjs                      -> dry run
//   node scripts/_zenodo-newversion.mjs --publish            -> create draft version, upload, publish
// Requires ZENODO_TOKEN with deposit:write + deposit:actions.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const DIST = path.join(ROOT, 'dist');
const args = process.argv.slice(2);
const PUBLISH = args.includes('--publish');
const TOKEN = process.env.ZENODO_TOKEN;
const BASE = 'https://zenodo.org';
const RECORD_ID = process.env.ZENODO_RECORD_ID || '25243604';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

const VERSION = fs.readFileSync(path.join(DIST, 'zenodo-version.txt'), 'utf8').trim();
const metadata = JSON.parse(fs.readFileSync(path.join(DIST, 'zenodo-metadata.json'), 'utf8')).metadata;

const zipName = `reewii-open-data-v${VERSION}.zip`;
const zipPath = path.join(DIST, zipName);
{
  const stage = path.join(DIST, 'zenodo-stage');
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

console.log(`record      ${BASE}/records/${RECORD_ID}`);
console.log(`version     ${VERSION}`);
console.log(`title       ${metadata.title}`);
console.log(`upload      ${zipName} (${(fs.statSync(zipPath).size / 1024).toFixed(0)} KB)`);
console.log(`datasets    ${(metadata.description.match(/(\d+) interoperating tables/) || [])[1] || '?'} tables`);

if (!PUBLISH) {
  console.log('\ndry run: pass --publish to create the new version and publish it');
  process.exit(0);
}
if (!TOKEN) {
  console.error('\nZENODO_TOKEN is not set.');
  process.exit(1);
}

const auth = { Authorization: `Bearer ${TOKEN}`, 'User-Agent': UA, Accept: 'application/json' };
const json = async (r) => {
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}: ${(await r.text()).slice(0, 400)}`);
  return r.json();
};

// 1. open a new version of the published record
const draft = await fetch(`${BASE}/api/deposit/depositions/${RECORD_ID}/actions/newversion`, {
  method: 'POST', headers: auth,
}).then(json);
const draftId = draft.id;
const draftUrl = draft.links.latest_draft || `${BASE}/api/deposit/depositions/${draftId}`;
console.log(`draft       ${draftId}`);

const cur = await fetch(draftUrl, { headers: auth }).then(json);

// 2. drop the files carried over from v2.0.0
for (const f of cur.files || []) {
  await fetch(`${BASE}/api/deposit/depositions/${draftId}/files/${f.id}`, { method: 'DELETE', headers: auth })
    .then((r) => { if (!r.ok && r.status !== 404) throw new Error(`delete ${f.id} ${r.status}`); });
}
console.log(`cleared     ${(cur.files || []).length} old file(s)`);

// 3. upload the new archive
const buf = fs.readFileSync(zipPath);
await fetch(`${cur.links.bucket}/${encodeURIComponent(zipName)}`, {
  method: 'PUT', headers: auth, body: buf,
}).then((r) => { if (!r.ok) throw new Error(`upload ${r.status}`); });
console.log('uploaded');

// 4. metadata for the new version
await fetch(draftUrl, {
  method: 'PUT', headers: { ...auth, 'Content-Type': 'application/json' },
  body: JSON.stringify({ metadata }),
}).then(json);
console.log('metadata set');

// 5. publish
const done = await fetch(`${BASE}/api/deposit/depositions/${draftId}/actions/publish`, { method: 'POST', headers: auth }).then(json);
console.log(`published   ${done.doi}  ${done.links && done.links.html ? done.links.html : ''}`);
fs.writeFileSync(path.join(DIST, 'zenodo-doi.txt'), `${done.doi}\n${done.links && done.links.html ? done.links.html : ''}\n`, 'utf8');
