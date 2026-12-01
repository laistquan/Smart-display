const db = require('../db');
const config = require('../config');
const { parseTransitLines } = require('./device-settings');
const { listActiveAnnouncements } = require('./announcements');

const DEFAULT_DEVICE_KEY = 'lobby-main';

function getDevice(deviceKey) {
  return db
    .prepare(
      `SELECT d.*,
              l.name AS layout_name, l.columns, l.rows, l.is_default
       FROM devices d
       JOIN layouts l ON l.id = d.layout_id
       WHERE d.device_key = ? AND d.active = 1`
    )
    .get(deviceKey);
}

function listZones(layoutId) {
  return db
    .prepare('SELECT * FROM zones WHERE layout_id = ? ORDER BY sort_order, id')
    .all(layoutId);
}

function listPlaylistItems(zoneId) {
  const rows = db
    .prepare(
      `SELECT p.id AS playlist_id, p.name AS playlist_name,
              pi.id AS item_id, pi.duration_seconds, pi.sort_order,
              c.id AS content_id, c.title AS content_title, c.file_path AS content_path,
              c.type AS content_type, c.original_name AS content_original_name,
              a.id AS ad_id, a.title AS ad_title, a.file_path AS ad_path,
              a.original_name AS ad_original_name
       FROM playlists p
       LEFT JOIN playlist_items pi ON pi.playlist_id = p.id
       LEFT JOIN content c ON c.id = pi.content_id
       LEFT JOIN ad a ON a.id = pi.ad_id
       WHERE p.zone_id = ?
       ORDER BY pi.sort_order, pi.id`
    )
    .all(zoneId);

  if (!rows.length) {
    const playlist = db.prepare('SELECT id, name FROM playlists WHERE zone_id = ?').get(zoneId);
    return { id: playlist?.id || null, name: playlist?.name || null, items: [] };
  }

  return {
    id: rows[0].playlist_id,
    name: rows[0].playlist_name,
    items: rows
      .filter((row) => row.item_id !== null)
      .map((row) => ({
        id: row.item_id,
        source: row.content_id !== null ? 'content' : 'ad',
        contentId: row.content_id,
        adId: row.ad_id,
        type: row.content_type === 'video' ? 'video' : 'image',
        url: row.content_path || row.ad_path,
        title: row.content_title || row.ad_title || '',
        originalName: row.content_original_name || row.ad_original_name || '',
        durationSeconds: row.duration_seconds
      }))
  };
}

function buildDisplayConfig(deviceKey) {
  const device = getDevice(deviceKey);
  if (!device) return null;

  const zones = listZones(device.layout_id).map((zone) => ({
    id: zone.id,
    key: zone.zone_key,
    name: zone.name,
    kind: zone.kind,
    grid: {
      columnStart: zone.column_start,
      columnEnd: zone.column_end,
      rowStart: zone.row_start,
      rowEnd: zone.row_end
    },
    playlist: zone.kind === 'media' ? listPlaylistItems(zone.id) : null
  }));

  return {
    device: {
      id: device.id,
      key: device.device_key,
      name: device.name,
      location: device.location
    },
    layout: {
      id: device.layout_id,
      name: device.layout_name,
      columns: device.columns,
      rows: device.rows,
      isDefault: Boolean(device.is_default),
      zones
    },
    service: {
      weather: {
        lat: device.weather_lat ?? config.weatherLat,
        lon: device.weather_lon ?? config.weatherLon,
        location: device.weather_location || config.weatherLocation
      },
      transit: {
        station: device.transit_station || config.transitStopArea,
        stationName: device.transit_station_name || config.transitStationName || '',
        lines: parseTransitLines(device.transit_lines)
      },
      timezone: device.timezone || 'Europe/Paris',
      locale: device.locale || 'en-GB'
    },
    messages: listActiveAnnouncements(),
    serverTime: new Date().toISOString()
  };
}

const replacePlaylistItems = db.transaction((zoneId, items) => {
  const playlist = db.prepare('SELECT id FROM playlists WHERE zone_id = ?').get(zoneId);
  let playlistId = playlist?.id;

  if (!playlistId) {
    const info = db
      .prepare('INSERT INTO playlists (zone_id, name) VALUES (?, ?)')
      .run(zoneId, 'Zone playlist');
    playlistId = info.lastInsertRowid;
  }

  db.prepare('DELETE FROM playlist_items WHERE playlist_id = ?').run(playlistId);

  const insert = db.prepare(
    `INSERT INTO playlist_items
       (playlist_id, content_id, ad_id, duration_seconds, sort_order)
     VALUES (?, ?, ?, ?, ?)`
  );

  items.forEach((item, index) => {
    insert.run(playlistId, item.contentId || null, item.adId || null, item.durationSeconds, index);
  });

  return playlistId;
});

module.exports = {
  DEFAULT_DEVICE_KEY,
  getDevice,
  listZones,
  listPlaylistItems,
  buildDisplayConfig,
  replacePlaylistItems
};
