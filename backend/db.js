const fs = require('node:fs');
const path = require('node:path');
const Database = require('better-sqlite3');
const config = require('./config');

const db = new Database(config.dbPath);

db.pragma('journal_mode = WAL');
db.pragma('busy_timeout = 5000');
db.pragma('foreign_keys = ON');

/**
 * Apply every `migrations/NNN_name.sql` file whose number is greater than
 * `PRAGMA user_version`. Version numbers are part of the filename so the
 * ordering is stable and visible in code review.
 */
function runMigrations() {
  const migrationsDir = path.join(__dirname, 'migrations');
  const files = fs
    .readdirSync(migrationsDir)
    .filter((name) => /^\d{3}_.+\.sql$/.test(name))
    .sort();

  let currentVersion = db.pragma('user_version', { simple: true });

  for (const file of files) {
    const version = Number.parseInt(file.slice(0, 3), 10);
    if (!Number.isInteger(version) || version <= currentVersion) continue;

    const sql = fs.readFileSync(path.join(migrationsDir, file), 'utf8');
    const apply = db.transaction(() => {
      db.exec(sql);
      db.exec(`PRAGMA user_version = ${version}`);
    });

    apply();
    currentVersion = version;
    console.log(`[db] applied migration ${file}`);
  }
}

runMigrations();

module.exports = db;
