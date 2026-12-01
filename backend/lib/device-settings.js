const { HttpError } = require('../middleware/errors');

const MAX_TRANSIT_LINES = 12;
const LINE_PATTERN = /^[A-Za-z0-9][A-Za-z0-9 .-]{0,23}$/;

function parseTransitLines(value) {
  let raw = value;
  if (typeof raw === 'string' && raw.trim().startsWith('[')) {
    try {
      raw = JSON.parse(raw);
    } catch {
      raw = value;
    }
  }

  const list = Array.isArray(raw) ? raw : String(raw ?? '').split(',');
  const seen = new Set();
  const lines = [];

  for (const item of list) {
    const line = String(item ?? '').trim();
    if (!line || !LINE_PATTERN.test(line)) continue;
    const key = line.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    lines.push(line);
    if (lines.length >= MAX_TRANSIT_LINES) break;
  }

  return lines;
}

function optionalCoordinate(value, name, min, max) {
  if (value === null || value === undefined || String(value).trim() === '') return null;
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) {
    throw new HttpError(400, `${name} must be a number.`);
  }
  if (parsed < min || parsed > max) {
    throw new HttpError(400, `${name} must be between ${min} and ${max}.`);
  }
  return parsed;
}

function validTimeZone(value) {
  const timezone = String(value || '').trim() || 'Europe/Paris';
  try {
    new Intl.DateTimeFormat('en-GB', { timeZone: timezone }).format(new Date());
  } catch {
    throw new HttpError(400, `"${timezone}" is not a valid IANA time zone.`);
  }
  return timezone;
}

function validLocale(value) {
  const locale = String(value || '').trim() || 'en-GB';
  try {
    new Intl.DateTimeFormat(locale).format(new Date());
  } catch {
    throw new HttpError(400, `"${locale}" is not a valid locale.`);
  }
  return locale;
}

function optionalText(value, maxLength) {
  const text = String(value ?? '').trim();
  return text ? text.slice(0, maxLength) : null;
}

function pick(body, camel, snake, fallback) {
  if (body[camel] !== undefined) return body[camel];
  if (body[snake] !== undefined) return body[snake];
  return fallback;
}

// Converts the request body plus the current row into the database column shape.
// An explicit null clears a setting; an omitted key keeps the current value.
function parseDeviceServiceSettings(body, existing = {}) {
  let latitude = optionalCoordinate(
    pick(body, 'weatherLat', 'weather_lat', existing.weather_lat ?? null),
    'weatherLat',
    -90,
    90
  );
  let longitude = optionalCoordinate(
    pick(body, 'weatherLon', 'weather_lon', existing.weather_lon ?? null),
    'weatherLon',
    -180,
    180
  );

  if ((latitude === null) !== (longitude === null)) {
    throw new HttpError(400, 'weatherLat and weatherLon must be provided together.');
  }

  return {
    weather_lat: latitude,
    weather_lon: longitude,
    weather_location: optionalText(
      pick(body, 'weatherLocation', 'weather_location', existing.weather_location),
      120
    ),
    transit_station: optionalText(
      pick(body, 'transitStation', 'transit_station', existing.transit_station),
      120
    ),
    transit_station_name: optionalText(
      pick(body, 'transitStationName', 'transit_station_name', existing.transit_station_name),
      120
    ),
    transit_lines: parseTransitLines(
      pick(body, 'transitLines', 'transit_lines', existing.transit_lines)
    ).join(','),
    timezone: validTimeZone(
      pick(body, 'timezone', 'timezone', existing.timezone || 'Europe/Paris')
    ),
    locale: validLocale(pick(body, 'locale', 'locale', existing.locale || 'en-GB'))
  };
}

module.exports = {
  MAX_TRANSIT_LINES,
  parseTransitLines,
  parseDeviceServiceSettings,
  validTimeZone,
  validLocale
};
