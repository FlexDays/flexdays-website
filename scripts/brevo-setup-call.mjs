// One-off: creates the Brevo list "Setup call requests" and the contact attributes the setup call form fills.
// Safe to run again: existing attributes and an existing list with the same name are kept.
//
//   BREVO_API_KEY=xkeysib-... node scripts/brevo-setup-call.mjs
//
// Then put the printed list id in wrangler.jsonc (vars.BREVO_SETUP_LIST_ID).

const KEY = process.env.BREVO_API_KEY;
if (!KEY) {
  console.error('Set BREVO_API_KEY first.');
  process.exit(1);
}

const LIST_NAME = 'Setup call requests';
const ATTRIBUTES = ['COMPANY', 'TEAM_SIZE', 'PHONE_WHATSAPP', 'PREFERRED_LANGUAGE', 'HAS_ACCOUNT', 'SETUP_NOTES'];

async function api(method, path, body) {
  const res = await fetch(`https://api.brevo.com/v3${path}`, {
    method,
    headers: { 'api-key': KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  return { ok: res.ok, status: res.status, data: text ? JSON.parse(text) : null };
}

for (const name of ATTRIBUTES) {
  const res = await api('POST', `/contacts/attributes/normal/${name}`, { type: 'text' });
  if (res.ok) console.log(`Attribute ${name}: created`);
  else if (res.status === 400 && /exist/i.test(JSON.stringify(res.data))) console.log(`Attribute ${name}: already there`);
  else console.log(`Attribute ${name}: failed (${res.status})`, res.data);
}

const lists = await api('GET', '/contacts/lists?limit=50');
const existing = lists.data?.lists?.find((l) => l.name === LIST_NAME);
if (existing) {
  console.log(`\nList "${LIST_NAME}" already exists. BREVO_SETUP_LIST_ID = ${existing.id}`);
  process.exit(0);
}

const folders = await api('GET', '/contacts/folders?limit=10');
const folderId = folders.data?.folders?.[0]?.id;
if (!folderId) {
  console.error('No contact folder found in Brevo. Create one under Contacts > Lists, then run this again.');
  process.exit(1);
}
const created = await api('POST', '/contacts/lists', { name: LIST_NAME, folderId });
if (!created.ok) {
  console.error('Could not create the list:', created.status, created.data);
  process.exit(1);
}
console.log(`\nList "${LIST_NAME}" created. BREVO_SETUP_LIST_ID = ${created.data.id}`);
