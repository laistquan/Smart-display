const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const tempRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'smart-screen-test-'));
process.env.DB_PATH = path.join(tempRoot, 'test.sqlite');
process.env.UPLOAD_DIR = path.join(tempRoot, 'uploads');
process.env.ADMIN_USERNAME = 'admin';
process.env.ADMIN_PASSWORD = 'test-password';
process.env.QWEATHER_KEY = '';

const { app } = require('../app');
const db = require('../db');

const auth = `Basic ${Buffer.from('admin:test-password').toString('base64')}`;
const PNG_1X1 = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII=',
  'base64'
);

let server;
let baseUrl;

before(async () => {
  await new Promise((resolve) => {
    server = app.listen(0, '127.0.0.1', resolve);
  });
  baseUrl = `http://127.0.0.1:${server.address().port}`;
});

after(async () => {
  await new Promise((resolve) => server.close(resolve));
  db.close();
  fs.rmSync(tempRoot, { recursive: true, force: true });
});

async function upload(endpoint, buffer, filename, mimeType, fields = {}) {
  const form = new FormData();
  for (const [key, value] of Object.entries(fields)) form.append(key, value);
  form.append('file', new Blob([buffer], { type: mimeType }), filename);
  return fetch(`${baseUrl}${endpoint}`, {
    method: 'POST',
    headers: { Authorization: auth },
    body: form
  });
}

test('health reports the database and version', async () => {
  const response = await fetch(`${baseUrl}/api/health`);
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.status, 'ok');
  assert.equal(body.db, 'ok');
  assert.ok(body.version);
});

test('unknown API routes return JSON 404', async () => {
  const response = await fetch(`${baseUrl}/api/does-not-exist`);
  assert.equal(response.status, 404);
  assert.deepEqual(await response.json(), {
    error: 'Not found',
    path: '/api/does-not-exist'
  });
});

test('admin endpoints reject missing credentials', async () => {
  const response = await fetch(`${baseUrl}/api/auth-check`);
  assert.equal(response.status, 401);
  assert.deepEqual(await response.json(), { error: 'Unauthorized access.' });
});

test('valid credentials pass', async () => {
  const response = await fetch(`${baseUrl}/api/auth-check`, {
    headers: { Authorization: auth }
  });
  assert.equal(response.status, 200);
});

test('executable upload is rejected with 415', async () => {
  const response = await upload('/api/content', Buffer.from('MZ fake exe'), 'malware.exe', 'application/octet-stream');
  assert.equal(response.status, 415);
});

test('fake image content is rejected by the signature check', async () => {
  const response = await upload('/api/content', Buffer.from('not really a jpeg'), 'fake.jpg', 'image/jpeg');
  assert.equal(response.status, 415);
  const files = fs.readdirSync(process.env.UPLOAD_DIR);
  assert.equal(files.length, 0, 'rejected upload should not leave a file behind');
});

test('Chinese filename is stored readably and cleaned up on delete', async () => {
  const response = await upload('/api/content', PNG_1X1, '企业文化_01.png', 'image/png', {
    title: '企业文化'
  });
  assert.equal(response.status, 201);
  const body = await response.json();
  assert.equal(body.original_name, '企业文化_01.png');
  assert.equal(body.type, 'image');
  assert.match(body.file_path, /^\/uploads\/[0-9a-f-]{36}\.png$/);

  const uploaded = path.join(process.env.UPLOAD_DIR, path.basename(body.file_path));
  assert.ok(fs.existsSync(uploaded));

  const deleted = await fetch(`${baseUrl}/api/content/${body.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(deleted.status, 200);
  assert.equal(fs.existsSync(uploaded), false);
});

test('video ads are rejected even with a valid mp4 signature', async () => {
  const mp4Header = Buffer.concat([
    Buffer.from([0x00, 0x00, 0x00, 0x18]),
    Buffer.from('ftypmp42', 'ascii'),
    Buffer.alloc(16)
  ]);
  const response = await upload('/api/ad', mp4Header, 'promo.mp4', 'video/mp4');
  assert.equal(response.status, 415);
});

test('weather and metro expose explicit demo flags', async () => {
  const weather = await (await fetch(`${baseUrl}/api/data/weather`)).json();
  assert.equal(weather.demo, true);
  assert.equal(weather.source, 'demo');

  const metro = await (await fetch(`${baseUrl}/api/data/metro`)).json();
  assert.equal(metro.demo, true);
  assert.ok(Array.isArray(metro.lines));
});
