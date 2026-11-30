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

function parseInteger(raw, fallback, { min, max, name }) {
  if (raw === undefined || raw === '') return fallback;
  const value = Number.parseInt(raw, 10);
  if (!Number.isInteger(value) || value < min || value > max) {
    throw new Error(`[config] ${name} must be an integer between ${min} and ${max}, received "${raw}".`);
  }
  return value;
}

function parseCoordinate(raw, fallback, { min, max, name }) {
  if (raw === undefined || raw === '') return fallback;
  const value = Number(raw);
  if (!Number.isFinite(value) || value < min || value > max) {
    throw new Error(`[config] ${name} must be a number between ${min} and ${max}, received "${raw}".`);
  }
  return value;
}

function parseChoice(raw, fallback, allowed, name) {
  const value = String(raw || fallback).trim().toLowerCase();
  if (!allowed.includes(value)) {
    throw new Error(`[config] ${name} must be one of ${allowed.join(', ')}, received "${raw}".`);
  }
  return value;
}

function parseList(raw) {
  return String(raw || '')
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean);
}

const WEATHER_PROVIDER = parseChoice(
  process.env.WEATHER_PROVIDER,
  'open-meteo',
  ['open-meteo', 'qweather', 'demo'],
  'WEATHER_PROVIDER'
);
const TRANSIT_PROVIDER = parseChoice(
  process.env.TRANSIT_PROVIDER,
  'prim',
  ['prim', 'demo'],
  'TRANSIT_PROVIDER'
);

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
  weatherProvider: WEATHER_PROVIDER,
  weatherLat: parseCoordinate(process.env.WEATHER_LAT, 48.8566, {
    min: -90,
    max: 90,
    name: 'WEATHER_LAT'
  }),
  weatherLon: parseCoordinate(process.env.WEATHER_LON, 2.3522, {
    min: -180,
    max: 180,
    name: 'WEATHER_LON'
  }),
  weatherLocation: (process.env.WEATHER_LOCATION || 'Paris, France').trim(),
  weatherCacheTtlMs: parseInteger(process.env.WEATHER_CACHE_TTL_MS, 10 * 60 * 1000, {
    min: 30 * 1000,
    max: 60 * 60 * 1000,
    name: 'WEATHER_CACHE_TTL_MS'
  }),
  transitProvider: TRANSIT_PROVIDER,
  primApiKey: (process.env.PRIM_API_KEY || process.env.IDFM_API_KEY || '').trim(),
  primBaseUrl: (process.env.PRIM_BASE_URL || 'https://prim.iledefrance-mobilites.fr/marketplace/v2/navitia').replace(/\/+$/, ''),
  transitStopArea: (process.env.TRANSIT_STOP_AREA || 'Gare de Lyon').trim(),
  transitStationName: (process.env.TRANSIT_STATION_NAME || '').trim(),
  transitLines: parseList(process.env.TRANSIT_LINES),
  transitMaxLines: parseInteger(process.env.TRANSIT_MAX_LINES, 3, {
    min: 1,
    max: 8,
    name: 'TRANSIT_MAX_LINES'
  }),
  transitCacheTtlMs: parseInteger(process.env.TRANSIT_CACHE_TTL_MS, 4 * 60 * 1000, {
    min: 30 * 1000,
    max: 60 * 60 * 1000,
    name: 'TRANSIT_CACHE_TTL_MS'
  }),
  corsOrigin: (process.env.CORS_ORIGIN || '*').trim(),
  uploadDir: process.env.UPLOAD_DIR || path.join(__dirname, 'uploads'),
  maxUploadBytes: 10 * 1024 * 1024,
  dbPath: process.env.DB_PATH || path.join(__dirname, 'database.sqlite')
};

module.exports = Object.freeze(config);
