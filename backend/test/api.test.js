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
process.env.WEATHER_PROVIDER = 'demo';
process.env.TRANSIT_PROVIDER = 'demo';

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
  assert.equal(weather.location, 'Paris, France');

  const metro = await (await fetch(`${baseUrl}/api/data/metro`)).json();
  assert.equal(metro.demo, true);
  assert.equal(metro.station, 'Gare de Lyon');
  assert.ok(Array.isArray(metro.lines));
});

test('weather coordinates are validated', async () => {
  const missingLon = await fetch(`${baseUrl}/api/data/weather?lat=48.85`);
  assert.equal(missingLon.status, 400);
  assert.deepEqual(await missingLon.json(), { error: 'lat and lon must be provided together.' });

  const badLat = await fetch(`${baseUrl}/api/data/weather?lat=abc&lon=2.35`);
  assert.equal(badLat.status, 400);
  assert.deepEqual(await badLat.json(), { error: 'lat must be a number.' });

  const outOfRange = await fetch(`${baseUrl}/api/data/weather?lat=91&lon=2.35`);
  assert.equal(outOfRange.status, 400);
  assert.deepEqual(await outOfRange.json(), { error: 'lat must be between -90 and 90.' });
});

test('default display resolves the classic three-zone layout', async () => {
  const response = await fetch(`${baseUrl}/api/display`);
  assert.equal(response.status, 200);
  const body = await response.json();

  assert.equal(body.device.key, 'lobby-main');
  assert.equal(body.layout.name, 'classic');
  assert.equal(body.layout.columns, 3);
  assert.equal(body.layout.rows, 2);
  assert.equal(body.layout.zones.length, 3);

  const service = body.layout.zones.find((zone) => zone.kind === 'service');
  assert.ok(service);
  assert.equal(service.playlist, null);

  const culture = body.layout.zones.find((zone) => zone.key === 'culture');
  assert.ok(culture);
  assert.ok(Array.isArray(culture.playlist.items));
});

test('metro line discovery and filtering support the admin line picker', async () => {
  const discovery = await fetch(`${baseUrl}/api/data/metro/lines`);
  assert.equal(discovery.status, 200);
  const body = await discovery.json();
  assert.equal(body.demo, true);
  assert.equal(body.station, 'Gare de Lyon');
  assert.ok(Array.isArray(body.lines));
  assert.deepEqual(
    body.lines.map((line) => line.value),
    ['1', '14', 'A']
  );
  assert.ok(body.lines.every((line) => line.label && line.mode));

  const filtered = await (await fetch(`${baseUrl}/api/data/metro?lines=1`)).json();
  assert.equal(filtered.demo, true);
  assert.ok(filtered.lines.length >= 1);
  assert.ok(filtered.lines.every((line) => line.code === '1'));
});

test('device service settings are stored and published in the display config', async () => {
  const response = await fetch(`${baseUrl}/api/devices/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      weatherLocation: 'Lyon, France',
      weatherLat: 45.764,
      weatherLon: 4.8357,
      transitStation: 'Gare Part-Dieu',
      transitStationName: 'Part-Dieu',
      transitLines: ['1', '14'],
      timezone: 'Europe/Paris',
      locale: 'fr-FR'
    })
  });
  assert.equal(response.status, 200);
  const device = await response.json();
  assert.equal(device.service.weather.location, 'Lyon, France');
  assert.equal(device.service.weather.lat, 45.764);
  assert.deepEqual(device.service.transit.lines, ['1', '14']);
  assert.equal(device.service.locale, 'fr-FR');

  const config = await (await fetch(`${baseUrl}/api/display`)).json();
  assert.equal(config.service.weather.location, 'Lyon, France');
  assert.equal(config.service.transit.stationName, 'Part-Dieu');
  assert.deepEqual(config.service.transit.lines, ['1', '14']);
  assert.equal(config.service.timezone, 'Europe/Paris');

  const halfCoordinates = await fetch(`${baseUrl}/api/devices/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ weatherLat: 48.85, weatherLon: null })
  });
  assert.equal(halfCoordinates.status, 400);
  assert.match((await halfCoordinates.json()).error, /together/i);

  const badTimezone = await fetch(`${baseUrl}/api/devices/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ timezone: 'Not/AZone' })
  });
  assert.equal(badTimezone.status, 400);

  await fetch(`${baseUrl}/api/devices/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      weatherLocation: '',
      weatherLat: null,
      weatherLon: null,
      transitStation: '',
      transitStationName: '',
      transitLines: [],
      timezone: 'Europe/Paris',
      locale: 'en-GB'
    })
  });
});

test('a device can use a different layout and an ordered mixed playlist', async () => {
  const contentResponse = await upload('/api/content', PNG_1X1, 'branch-wall.png', 'image/png', {
    title: 'Branch wall'
  });
  assert.equal(contentResponse.status, 201);
  const content = await contentResponse.json();

  const adResponse = await upload('/api/ad', PNG_1X1, 'branch-ad.png', 'image/png', {
    title: 'Branch ad'
  });
  assert.equal(adResponse.status, 201);
  const ad = await adResponse.json();

  const createResponse = await fetch(`${baseUrl}/api/devices`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'branch-paris',
      name: 'Paris Branch',
      location: 'Level 2',
      layoutId: 2
    })
  });
  assert.equal(createResponse.status, 201);
  const device = await createResponse.json();
  assert.equal(device.layoutName, 'split-2');

  const playlistResponse = await fetch(`${baseUrl}/api/zones/4/playlist`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      items: [
        { contentId: content.id, durationSeconds: 7 },
        { adId: ad.id, durationSeconds: 9 }
      ]
    })
  });
  assert.equal(playlistResponse.status, 200);
  const playlist = await playlistResponse.json();
  assert.equal(playlist.items.length, 2);
  assert.equal(playlist.items[0].title, 'Branch wall');
  assert.equal(playlist.items[1].source, 'ad');

  const config = await (await fetch(`${baseUrl}/api/display/branch-paris`)).json();
  assert.equal(config.layout.zones.length, 2);
  assert.equal(config.layout.zones[0].playlist.items.length, 2);
  assert.equal(config.layout.zones[0].playlist.items[1].durationSeconds, 9);

  const updateResponse = await fetch(`${baseUrl}/api/devices/${device.id}`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ layoutId: 3, name: 'Paris Branch Screen' })
  });
  assert.equal(updateResponse.status, 200);
  const updated = await updateResponse.json();
  assert.equal(updated.layoutName, 'grid-4');

  const defaultDelete = await fetch(`${baseUrl}/api/devices/1`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(defaultDelete.status, 400);

  const deleteResponse = await fetch(`${baseUrl}/api/devices/${device.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(deleteResponse.status, 200);

  const missing = await fetch(`${baseUrl}/api/display/branch-paris`);
  assert.equal(missing.status, 404);
});

test('service zones and invalid media references are rejected', async () => {
  const serviceZone = await fetch(`${baseUrl}/api/zones/2/playlist`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ items: [] })
  });
  assert.equal(serviceZone.status, 400);

  const bothRefs = await fetch(`${baseUrl}/api/zones/4/playlist`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ items: [{ contentId: 1, adId: 1 }] })
  });
  assert.equal(bothRefs.status, 400);

  const missingMedia = await fetch(`${baseUrl}/api/zones/4/playlist`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ items: [{ contentId: 999999 }] })
  });
  assert.equal(missingMedia.status, 400);
});

test('custom layouts, zones and device assignment can be managed', async () => {
  const createLayout = await fetch(`${baseUrl}/api/layouts`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name: 'custom-wall',
      description: 'Three columns with an info strip',
      columns: 3,
      rows: 2
    })
  });
  assert.equal(createLayout.status, 201);
  const layout = await createLayout.json();
  assert.equal(layout.isSystem, false);
  assert.equal(layout.columns, 3);
  assert.equal(layout.zones.length, 0);

  const mediaResponse = await fetch(`${baseUrl}/api/layouts/${layout.id}/zones`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'main',
      name: 'Main wall',
      kind: 'media',
      columnStart: 1,
      columnEnd: 3,
      rowStart: 1,
      rowEnd: 2
    })
  });
  assert.equal(mediaResponse.status, 201);
  const mediaZone = await mediaResponse.json();
  assert.equal(mediaZone.kind, 'media');
  assert.ok(mediaZone.playlist.id);

  const serviceResponse = await fetch(`${baseUrl}/api/layouts/${layout.id}/zones`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'info',
      name: 'Info strip',
      kind: 'service',
      columnStart: 3,
      columnEnd: 4,
      rowStart: 1,
      rowEnd: 2
    })
  });
  assert.equal(serviceResponse.status, 201);
  const serviceZone = await serviceResponse.json();
  assert.equal(serviceZone.playlist, null);

  const overlap = await fetch(`${baseUrl}/api/layouts/${layout.id}/zones`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'overlap',
      name: 'Overlap',
      kind: 'media',
      columnStart: 1,
      columnEnd: 2,
      rowStart: 1,
      rowEnd: 2
    })
  });
  assert.equal(overlap.status, 400);

  const outside = await fetch(`${baseUrl}/api/layouts/${layout.id}/zones`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'outside',
      name: 'Outside',
      kind: 'media',
      columnStart: 1,
      columnEnd: 5,
      rowStart: 1,
      rowEnd: 2
    })
  });
  assert.equal(outside.status, 400);

  const rename = await fetch(`${baseUrl}/api/layouts/${layout.id}`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: 'custom-wall-renamed' })
  });
  assert.equal(rename.status, 200);
  assert.equal((await rename.json()).name, 'custom-wall-renamed');

  const moveZone = await fetch(`${baseUrl}/api/zones/${mediaZone.id}`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: 'Main wall 2', columnStart: 1, columnEnd: 3 })
  });
  assert.equal(moveZone.status, 200);
  assert.equal((await moveZone.json()).grid.columnEnd, 3);

  const deviceResponse = await fetch(`${baseUrl}/api/devices`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'custom-screen',
      name: 'Custom screen',
      layoutId: layout.id
    })
  });
  assert.equal(deviceResponse.status, 201);
  const device = await deviceResponse.json();

  const blockedDelete = await fetch(`${baseUrl}/api/layouts/${layout.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(blockedDelete.status, 409);

  await fetch(`${baseUrl}/api/devices/${device.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  const deleteZone = await fetch(`${baseUrl}/api/zones/${serviceZone.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(deleteZone.status, 200);

  const deleteLayout = await fetch(`${baseUrl}/api/layouts/${layout.id}`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(deleteLayout.status, 200);

  const layouts = await (await fetch(`${baseUrl}/api/layouts`, { headers: { Authorization: auth } })).json();
  assert.equal(layouts.some((item) => item.id === layout.id), false);
});

test('built-in layouts are read-only', async () => {
  const rename = await fetch(`${baseUrl}/api/layouts/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: 'not-allowed' })
  });
  assert.equal(rename.status, 400);

  const remove = await fetch(`${baseUrl}/api/layouts/1`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(remove.status, 400);

  const addZone = await fetch(`${baseUrl}/api/layouts/1/zones`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      key: 'extra',
      name: 'Extra',
      kind: 'media',
      columnStart: 1,
      columnEnd: 2,
      rowStart: 1,
      rowEnd: 2
    })
  });
  assert.equal(addZone.status, 400);

  const moveZone = await fetch(`${baseUrl}/api/zones/1`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: 'Not allowed' })
  });
  assert.equal(moveZone.status, 400);

  const deleteZone = await fetch(`${baseUrl}/api/zones/1`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(deleteZone.status, 400);
});

test('announcements are scheduled, filtered and published to displays', async () => {
  const createdResponse = await fetch(`${baseUrl}/api/announcements`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: 'Lunch menu update',
      body: 'Vegetarian option available today.',
      kind: 'event',
      priority: 3,
      active: true
    })
  });
  assert.equal(createdResponse.status, 201);
  const created = await createdResponse.json();
  assert.equal(created.title, 'Lunch menu update');
  assert.equal(created.kind, 'event');
  assert.equal(created.priority, 3);
  assert.equal(created.startsAt, null);
  assert.equal(created.endsAt, null);

  const active = await (await fetch(`${baseUrl}/api/announcements/active`)).json();
  assert.ok(active.some((item) => item.id === created.id));

  const display = await (await fetch(`${baseUrl}/api/display`)).json();
  assert.ok(display.messages.some((item) => item.id === created.id));

  const futureStart = new Date(Date.now() + 60 * 60 * 1000).toISOString();
  const futureEnd = new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString();
  const scheduledResponse = await fetch(`${baseUrl}/api/announcements`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: 'Tomorrow event',
      kind: 'event',
      startsAt: futureStart,
      endsAt: futureEnd
    })
  });
  assert.equal(scheduledResponse.status, 201);
  const scheduled = await scheduledResponse.json();
  const activeAfterSchedule = await (await fetch(`${baseUrl}/api/announcements/active`)).json();
  assert.equal(activeAfterSchedule.some((item) => item.id === scheduled.id), false);

  const disabledResponse = await fetch(`${baseUrl}/api/announcements/${created.id}`, {
    method: 'PUT',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: false })
  });
  assert.equal(disabledResponse.status, 200);
  assert.equal((await disabledResponse.json()).active, false);

  const missingTitle = await fetch(`${baseUrl}/api/announcements`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({ body: 'No title' })
  });
  assert.equal(missingTitle.status, 400);

  const badWindow = await fetch(`${baseUrl}/api/announcements`, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: 'Bad window',
      startsAt: futureEnd,
      endsAt: futureStart
    })
  });
  assert.equal(badWindow.status, 400);

  const invalidId = await fetch(`${baseUrl}/api/announcements/not-a-number`, {
    method: 'DELETE',
    headers: { Authorization: auth }
  });
  assert.equal(invalidId.status, 400);

  for (const item of [created, scheduled]) {
    const deleted = await fetch(`${baseUrl}/api/announcements/${item.id}`, {
      method: 'DELETE',
      headers: { Authorization: auth }
    });
    assert.equal(deleted.status, 200);
  }
});
