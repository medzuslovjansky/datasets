// Copies every tab of the dictionary sheet into data/<tab>.tsv, as Google exports it (CRLF -> LF, a final newline).
// The tab list comes from the Sheets API (service account, read-only); the content from the TSV export,
// which needs no credentials, so the sheet must stay readable by anyone with the link.
// env: GOOGLE_SA_KEY (the key's JSON) or GOOGLE_APPLICATION_CREDENTIALS (path to it); SHEET_ID (another copy of the sheet).
import { createSign } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const SHEET = process.env.SHEET_ID || '1N79e_yVHDo-d026HljueuKJlAAdeELAiPzdFzdBuKbY';

const keyJson = process.env.GOOGLE_SA_KEY || (process.env.GOOGLE_APPLICATION_CREDENTIALS && readFileSync(process.env.GOOGLE_APPLICATION_CREDENTIALS, 'utf8'));
if (!keyJson) throw new Error('set GOOGLE_SA_KEY or GOOGLE_APPLICATION_CREDENTIALS');
const key = JSON.parse(keyJson);
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const now = Math.floor(Date.now() / 1000);
const claim = b64({ alg: 'RS256', typ: 'JWT' }) + '.' + b64({ iss: key.client_email, scope: 'https://www.googleapis.com/auth/spreadsheets.readonly', aud: 'https://oauth2.googleapis.com/token', iat: now, exp: now + 3600 });
const assertion = claim + '.' + createSign('RSA-SHA256').update(claim).sign(key.private_key, 'base64url');

async function retry(what, fn) {
  for (let attempt = 1; ; attempt++) {
    try { return await fn(); } catch (error) {
      if (attempt === 3) throw new Error(`${what}: ${error.message}`);
      await new Promise((r) => setTimeout(r, 2000 * attempt));
    }
  }
}
const json = async (response) => { if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); };

const { access_token } = await retry('token', async () => json(await fetch('https://oauth2.googleapis.com/token', {
  method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
  body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion }),
})));
const api = (path, params) => retry(path, async () => json(await fetch(`https://sheets.googleapis.com/v4/spreadsheets/${SHEET}${path}?${new URLSearchParams(params)}`, { headers: { authorization: `Bearer ${access_token}` } })));

const { sheets } = await api('', { fields: 'sheets.properties(sheetId,title)' });
const tabs = sheets.map((s) => s.properties); // every tab, new ones included
const quote = (title) => `'${title.replace(/'/g, "''")}'!1:1`;
const first = await api('/values:batchGet', tabs.map((t) => ['ranges', quote(t.title)]));

mkdirSync('data', { recursive: true });
const files = new Set();
const rows = [];
for (const [i, tab] of tabs.entries()) {
  let file = tab.title.toLowerCase().replace(/[^a-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '') || 'sheet';
  if (files.has(file)) file += `-${tab.sheetId}`;
  files.add(file);

  const text = (await retry(tab.title, async () => {
    const response = await fetch(`https://docs.google.com/spreadsheets/d/${SHEET}/export?format=tsv&gid=${tab.sheetId}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.text();
  })).replace(/\r$/gm, '');
  // Google answers some failures with an HTML page and status 200
  if (/^\s*<(!doctype|html)/i.test(text)) throw new Error(`${tab.title}: the download is not a sheet`);

  // the header must be the one the API reports for row 1
  const header = (first.valueRanges[i].values?.[0] ?? []).map(String);
  const line = text.split('\n', 1)[0].split('\t');
  while (line.length && line.at(-1) === '') line.pop();
  if (header.length && header.join('\t') !== line.join('\t')) throw new Error(`${tab.title}: header differs from the API's`);

  writeFileSync(`data/${file}.tsv`, text.endsWith('\n') ? text : text + '\n'); // Google ends the file without one
  rows.push([tab.sheetId, tab.title, `${file}.tsv`].join('\t'));
  console.log(`${file}.tsv\t${text.split('\n').length} lines`);
}
writeFileSync('data/SHEETS.tsv', ['gid\ttitle\tfile', ...rows].join('\n') + '\n');
writeFileSync('data/SOURCES.tsv', `https://docs.google.com/spreadsheets/d/${SHEET}/edit\t${new Date().toISOString().replace(/\.\d+Z$/, 'Z')}\n`);

// The viewer on Hugging Face shows only the files the card lists: keep its `configs:` in step with the tabs,
// the sheet's first tab being the one it opens on.
const card = new URL('./README.md', import.meta.url);
const configs = 'configs:\n' + rows.map((r) => r.split('\t')[2].replace(/\.tsv$/, '')).map((n, i) => `  - config_name: ${n}\n    data_files: data/${n}.tsv\n    sep: "\\t"\n${i === 0 ? '    default: true\n' : ''}`).join('');
const text = readFileSync(card, 'utf8');
const updated = text.replace(/^configs:\n(?:  .*\n)+/m, configs);
if (updated !== text) writeFileSync(card, updated);
