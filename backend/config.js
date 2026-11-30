const path = require('node:path');
const dotenv = require('dotenv');

dotenv.config({ path: path.join(__dirname, '.env') });

const NODE_ENV = process.env.NODE_ENV || 'development';
const PLACEHOLDER_PASSWORDS = new Set([
  '',
  'CHANGE_ME',
  'CHANGE_ME_BEFORE_DEPLOY',
  'YOUR_PASSWORD',
  'changeme',
  'password'
]);

function parsePort(raw) {
  const port = Number.parseInt(raw ?? '3000', 10);
  if (!Number.isInteger(port) || port < 1 || port > 65535) {
    throw new Error(`[config] PORT must be an integer between 1 and 65535, received "${raw}".`);
  }
  return port;
}

const adminUsername = (process.env.ADMIN_USERNAME || 'admin').trim();
const adminPassword = process.env.ADMIN_PASSWORD || '';

if (!adminUsername) {
  throw new Error('[config] ADMIN_USERNAME must not be empty.');
}
if (PLACEHOLDER_PASSWORDS.has(adminPassword)) {
  throw new Error(
    '[config] ADMIN_PASSWORD is missing or still a placeholder. ' +
    'Create backend/.env from backend/.env.example and set a real password before starting the server.'
  );
}
if (adminPassword.includes(':')) {
  throw new Error('[config] ADMIN_PASSWORD must not contain ":" because HTTP Basic Auth uses it as a separator.');
}

const config = {
  env: NODE_ENV,
  isProduction: NODE_ENV === 'production',
  port: parsePort(process.env.PORT),
  adminUsername,
  adminPassword,
  qweatherKey: (process.env.QWEATHER_KEY || '').trim(),
  corsOrigin: (process.env.CORS_ORIGIN || '*').trim(),
  uploadDir: process.env.UPLOAD_DIR || path.join(__dirname, 'uploads'),
  maxUploadBytes: 10 * 1024 * 1024,
  dbPath: process.env.DB_PATH || path.join(__dirname, 'database.sqlite')
};

module.exports = Object.freeze(config);
