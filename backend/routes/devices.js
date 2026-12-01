const express = require('express');
const db = require('../db');
const adminAuth = require('../middleware/auth');
const { HttpError } = require('../middleware/errors');
const { DEFAULT_DEVICE_KEY } = require('../lib/display');
const { parseTransitLines, parseDeviceServiceSettings } = require('../lib/device-settings');

const router = express.Router();
const KEY_PATTERN = /^[a-z0-9][a-z0-9-]{1,63}$/;

function text(value, fallback = '') {
  return String(value ?? fallback).trim();
}

function normalizeKey(value) {
  return text(value).toLowerCase();
}

function parseLayoutId(value) {
  const id = Number.parseInt(value, 10);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function layoutExists(layoutId) {
  return Boolean(db.prepare('SELECT id FROM layouts WHERE id = ?').get(layoutId));
}

function serializeDevice(row) {
  return {
    id: row.id,
    key: row.device_key,
    name: row.name,
    location: row.location,
    layoutId: row.layout_id,
    layoutName: row.layout_name,
    active: Boolean(row.active),
    service: {
      weather: {
        lat: row.weather_lat ?? null,
        lon: row.weather_lon ?? null,
        location: row.weather_location || ''
      },
      transit: {
        station: row.transit_station || '',
        stationName: row.transit_station_name || '',
        lines: parseTransitLines(row.transit_lines)
      },
      timezone: row.timezone || 'Europe/Paris',
      locale: row.locale || 'en-GB'
    },
    createdAt: row.created_at,
    updatedAt: row.updated_at
  };
}

function findDevice(id) {
  return db
    .prepare(
      `SELECT d.*, l.name AS layout_name
       FROM devices d JOIN layouts l ON l.id = d.layout_id
       WHERE d.id = ?`
    )
    .get(id);
}

router.get('/', adminAuth, (req, res) => {
  const rows = db
    .prepare(
      `SELECT d.*, l.name AS layout_name
       FROM devices d JOIN layouts l ON l.id = d.layout_id
       ORDER BY d.id`
    )
    .all();
  res.json(rows.map(serializeDevice));
});

router.post('/', adminAuth, (req, res, next) => {
  try {
    const key = normalizeKey(req.body.key ?? req.body.device_key);
    const name = text(req.body.name).slice(0, 100);
    const location = text(req.body.location).slice(0, 120);
    const layoutId = parseLayoutId(req.body.layoutId ?? req.body.layout_id);

    if (!KEY_PATTERN.test(key)) {
      throw new HttpError(400, 'Device key must be 2-64 lowercase letters, digits or hyphens.');
    }
    if (!name) {
      throw new HttpError(400, 'Device name is required.');
    }
    if (!layoutId || !layoutExists(layoutId)) {
      throw new HttpError(400, 'A valid layout is required.');
    }

    const settings = parseDeviceServiceSettings(req.body);

    let info;
    try {
      info = db
        .prepare(
          `INSERT INTO devices
             (device_key, name, location, layout_id, active,
              weather_lat, weather_lon, weather_location,
              transit_station, transit_station_name, transit_lines, timezone, locale)
           VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?)`
        )
        .run(
          key,
          name,
          location,
          layoutId,
          settings.weather_lat,
          settings.weather_lon,
          settings.weather_location,
          settings.transit_station,
          settings.transit_station_name,
          settings.transit_lines,
          settings.timezone,
          settings.locale
        );
    } catch (error) {
      if (String(error.code).includes('SQLITE_CONSTRAINT')) {
        throw new HttpError(409, `A device with key "${key}" already exists.`);
      }
      throw error;
    }

    res.status(201).json(serializeDevice(findDevice(info.lastInsertRowid)));
  } catch (error) {
    next(error);
  }
});

router.put('/:id', adminAuth, (req, res, next) => {
  try {
    const id = Number.parseInt(req.params.id, 10);
    const existing = Number.isInteger(id) ? findDevice(id) : null;
    if (!existing) {
      throw new HttpError(404, 'Device not found.');
    }

    const key = req.body.key === undefined ? existing.device_key : normalizeKey(req.body.key);
    const name = req.body.name === undefined ? existing.name : text(req.body.name).slice(0, 100);
    const location =
      req.body.location === undefined ? existing.location : text(req.body.location).slice(0, 120);
    const layoutId =
      req.body.layoutId === undefined && req.body.layout_id === undefined
        ? existing.layout_id
        : parseLayoutId(req.body.layoutId ?? req.body.layout_id);
    const active =
      req.body.active === undefined ? Boolean(existing.active) : Boolean(req.body.active);

    if (!KEY_PATTERN.test(key)) {
      throw new HttpError(400, 'Device key must be 2-64 lowercase letters, digits or hyphens.');
    }
    if (existing.device_key === DEFAULT_DEVICE_KEY && key !== DEFAULT_DEVICE_KEY) {
      throw new HttpError(400, 'The default display device key cannot be changed.');
    }
    if (existing.device_key === DEFAULT_DEVICE_KEY && !active) {
      throw new HttpError(400, 'The default display device cannot be deactivated.');
    }
    if (!name) {
      throw new HttpError(400, 'Device name is required.');
    }
    if (!layoutId || !layoutExists(layoutId)) {
      throw new HttpError(400, 'A valid layout is required.');
    }

    const settings = parseDeviceServiceSettings(req.body, existing);

    try {
      db.prepare(
        `UPDATE devices
         SET device_key = ?, name = ?, location = ?, layout_id = ?, active = ?,
             weather_lat = ?, weather_lon = ?, weather_location = ?,
             transit_station = ?, transit_station_name = ?, transit_lines = ?,
             timezone = ?, locale = ?, updated_at = CURRENT_TIMESTAMP
         WHERE id = ?`
      ).run(
        key,
        name,
        location,
        layoutId,
        active ? 1 : 0,
        settings.weather_lat,
        settings.weather_lon,
        settings.weather_location,
        settings.transit_station,
        settings.transit_station_name,
        settings.transit_lines,
        settings.timezone,
        settings.locale,
        id
      );
    } catch (error) {
      if (String(error.code).includes('SQLITE_CONSTRAINT')) {
        throw new HttpError(409, `A device with key "${key}" already exists.`);
      }
      throw error;
    }

    res.json(serializeDevice(findDevice(id)));
  } catch (error) {
    next(error);
  }
});

router.delete('/:id', adminAuth, (req, res, next) => {
  try {
    const id = Number.parseInt(req.params.id, 10);
    const existing = Number.isInteger(id) ? findDevice(id) : null;
    if (!existing) {
      throw new HttpError(404, 'Device not found.');
    }
    if (existing.device_key === DEFAULT_DEVICE_KEY) {
      throw new HttpError(400, 'The default display device cannot be deleted.');
    }

    db.prepare('DELETE FROM devices WHERE id = ?').run(id);
    res.json({ success: true, message: 'Device deleted.' });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
