/**
 * Optional demo seed. It only inserts when a table is empty, so it is safe to
 * run against an existing installation (it will not duplicate rows).
 *
 *   npm run seed
 */
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const db = require('../db');
const config = require('../config');

const seedDir = path.join(__dirname, '..', 'seed');

const cultureDemos = [
  { file: 'culture-1.svg', title: 'Excellence in Every Detail' },
  { file: 'culture-2.svg', title: 'One Team. One Vision.' }
];

const adDemos = [{ file: 'ad-1.svg', title: 'Partner Spotlight' }];

function copyDemo(file) {
  const source = path.join(seedDir, file);
  if (!fs.existsSync(source)) {
    throw new Error(`Demo asset is missing: ${source}`);
  }
  fs.mkdirSync(config.uploadDir, { recursive: true });
  const filename = `${crypto.randomUUID()}${path.extname(file)}`;
  const target = path.join(config.uploadDir, filename);
  fs.copyFileSync(source, target);
  return { filename, target };
}

function seedCulture() {
  const count = db.prepare('SELECT COUNT(*) AS count FROM content').get().count;
  if (count > 0) {
    console.log(`[seed] content already has ${count} row(s); skipped.`);
    return;
  }

  const insert = db.prepare(
    `INSERT INTO content (title, type, file_path, screen_type, sort_order, original_name)
     VALUES (?, 'image', ?, 'culture', ?, ?)`
  );

  cultureDemos.forEach((demo, index) => {
    const { filename } = copyDemo(demo.file);
    try {
      insert.run(demo.title, `/uploads/${filename}`, index, demo.file);
    } catch (error) {
      fs.rmSync(path.join(config.uploadDir, filename), { force: true });
      throw error;
    }
  });

  console.log(`[seed] inserted ${cultureDemos.length} culture demo item(s).`);
}

function seedAds() {
  const count = db.prepare('SELECT COUNT(*) AS count FROM ad').get().count;
  if (count > 0) {
    console.log(`[seed] ad already has ${count} row(s); skipped.`);
    return;
  }

  const insert = db.prepare(
    'INSERT INTO ad (title, file_path, sort_order, original_name) VALUES (?, ?, ?, ?)'
  );

  adDemos.forEach((demo, index) => {
    const { filename } = copyDemo(demo.file);
    try {
      insert.run(demo.title, `/uploads/${filename}`, index, demo.file);
    } catch (error) {
      fs.rmSync(path.join(config.uploadDir, filename), { force: true });
      throw error;
    }
  });

  console.log(`[seed] inserted ${adDemos.length} ad demo item(s).`);
}

function seedClassicPlaylists() {
  const culturePlaylist = db
    .prepare(
      `SELECT p.id FROM playlists p JOIN zones z ON z.id = p.zone_id
       WHERE z.zone_key = 'culture'`
    )
    .get();
  const adPlaylist = db
    .prepare(
      `SELECT p.id FROM playlists p JOIN zones z ON z.id = p.zone_id
       WHERE z.zone_key = 'ads'`
    )
    .get();

  if (culturePlaylist) {
    const count = db
      .prepare('SELECT COUNT(*) AS count FROM playlist_items WHERE playlist_id = ?')
      .get(culturePlaylist.id).count;
    if (count === 0) {
      db.prepare(
        `INSERT INTO playlist_items (playlist_id, content_id, duration_seconds, sort_order)
         SELECT ?, id, 6, sort_order FROM content WHERE screen_type = 'culture' ORDER BY sort_order, id`
      ).run(culturePlaylist.id);
    }
  }

  if (adPlaylist) {
    const count = db
      .prepare('SELECT COUNT(*) AS count FROM playlist_items WHERE playlist_id = ?')
      .get(adPlaylist.id).count;
    if (count === 0) {
      db.prepare(
        `INSERT INTO playlist_items (playlist_id, ad_id, duration_seconds, sort_order)
         SELECT ?, id, 8, sort_order FROM ad ORDER BY sort_order, id`
      ).run(adPlaylist.id);
    }
  }
}

try {
  seedCulture();
  seedAds();
  seedClassicPlaylists();
  console.log('[seed] done.');
} finally {
  db.close();
}
