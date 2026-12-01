const express = require('express');
const config = require('../config');
const { HttpError } = require('../middleware/errors');
const { getWeather } = require('../lib/weather');
const { getTransit } = require('../lib/transit');

const router = express.Router();

function parseNumber(value, name) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) {
    throw new HttpError(400, `${name} must be a number.`);
  }
  return parsed;
}

function weatherCoordinates(query) {
  let latitude = config.weatherLat;
  let longitude = config.weatherLon;
  let location = String(query.location || '').slice(0, 80).trim() || config.weatherLocation;

  const hasLat = query.lat !== undefined;
  const hasLon = query.lon !== undefined;
  if (hasLat !== hasLon) {
    throw new HttpError(400, 'lat and lon must be provided together.');
  }
  if (hasLat) {
    latitude = parseNumber(query.lat, 'lat');
    longitude = parseNumber(query.lon, 'lon');
  } else {
    // Backward compatibility: the old API accepted "longitude,latitude" as location.
    const legacy = /^(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)$/.exec(location);
    if (legacy) {
      longitude = Number(legacy[1]);
      latitude = Number(legacy[2]);
    }
  }

  if (latitude < -90 || latitude > 90) {
    throw new HttpError(400, 'lat must be between -90 and 90.');
  }
  if (longitude < -180 || longitude > 180) {
    throw new HttpError(400, 'lon must be between -180 and 180.');
  }

  return { latitude, longitude, location };
}

function parseLines(value) {
  const seen = new Set();
  const lines = [];
  for (const item of String(value || '').split(',')) {
    const line = item.trim();
    if (!line || line.length > 24) continue;
    const key = line.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    lines.push(line);
    if (lines.length >= 12) break;
  }
  return lines;
}

function stationQuery(value) {
  return String(value || '').slice(0, 80).trim() || config.transitStopArea;
}

router.get('/weather', async (req, res, next) => {
  try {
    const { latitude, longitude, location } = weatherCoordinates(req.query);
    const payload = await getWeather({ latitude, longitude, location });
    res.json(payload);
  } catch (error) {
    next(error);
  }
});

router.get('/metro/lines', async (req, res, next) => {
  try {
    const payload = await getTransit({
      stationQuery: stationQuery(req.query.station),
      provider: config.transitProvider,
      filters: [],
      maxLines: 20
    });

    const seen = new Set();
    const lines = [];
    for (const line of payload.lines || []) {
      const value = String(line.code || line.line || '').trim();
      if (!value || seen.has(value.toLowerCase())) continue;
      seen.add(value.toLowerCase());
      lines.push({ value, label: line.line || value, mode: line.mode || '' });
    }

    res.json({
      station: payload.station,
      source: payload.source,
      demo: payload.demo,
      lines
    });
  } catch (error) {
    next(error);
  }
});

router.get('/metro', async (req, res, next) => {
  try {
    const lines = parseLines(req.query.lines);
    const payload = await getTransit({
      stationQuery: stationQuery(req.query.station),
      provider: config.transitProvider,
      filters: lines,
      maxLines: lines.length
        ? Math.min(12, Math.max(config.transitMaxLines, lines.length))
        : config.transitMaxLines
    });
    res.json(payload);
  } catch (error) {
    next(error);
  }
});

module.exports = router;
