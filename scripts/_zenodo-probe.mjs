// Probes Zenodo's API surface with the token to find which endpoint accepts a new deposition.
const TOKEN = process.env.ZENODO_TOKEN;
const BASE = 'https://zenodo.org';
const auth = { Authorization: `Bearer ${TOKEN}` };

const show = async (label, res) => {
  const body = (await res.text()).slice(0, 300).replace(/\s+/g, ' ');
  console.log(`${label}: ${res.status} ${body}`);
};

await show('GET /api/deposit/depositions?size=1', await fetch(`${BASE}/api/deposit/depositions?size=1`, { headers: auth }));
await show('GET /api/records?size=1', await fetch(`${BASE}/api/records?size=1`, { headers: auth }));
await show('POST /api/deposit/depositions', await fetch(`${BASE}/api/deposit/depositions`, {
  method: 'POST', headers: { ...auth, 'Content-Type': 'application/json' }, body: '{}',
}));
await show('POST /api/records (draft)', await fetch(`${BASE}/api/records`, {
  method: 'POST', headers: { ...auth, 'Content-Type': 'application/json' }, body: '{}',
}));
await show('POST /api/records/ (trailing slash)', await fetch(`${BASE}/api/records/`, {
  method: 'POST', headers: { ...auth, 'Content-Type': 'application/json' }, body: '{}',
}));
