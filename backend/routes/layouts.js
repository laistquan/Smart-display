const express = require('express');
const db = require('../db');
const adminAuth = require('../middleware/auth');
const { HttpError } = require('../middleware/errors');
const { listZones, listPlaylistItems } = require('../lib/display');
const {
  KEY_PATTERN,
  MAX_ZONES,
  normalizeName,
  normalizeDescription,
  validateDimensions,
  parseGrid,
  assertInsideLayout,
  assertNoOverlap,
  getLayout,
  assertCustomLayout
} = require('../lib/layouts');

const router = express.Router();

function serializeZone(zone) {
  return {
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
  };
}

function serializeLayout(layout) {
  return {
    id: layout.id,
    name: layout.name,
    description: layout.description,
    columns: layout.columns,
    rows: layout.rows,
    isDefault: Boolean(layout.is_default),
    isSystem: Boolean(layout.is_system),
    zones: listZones(layout.id).map(serializeZone)
  };
}

router.get('/', adminAuth, (req, res) => {
  const layouts = db
    .prepare('SELECT * FROM layouts ORDER BY is_default DESC, is_system DESC, id')
    .all();
  res.json(layouts.map(serializeLayout));
});

router.post('/', adminAuth, (req, res, next) => {
  try {
    const name = normalizeName(req.body.name);
    const description = normalizeDescription(req.body.description);
    const { columns, rows } = validateDimensions(req.body.columns, req.body.rows);

    let info;
    try {
      info = db
        .prepare(
          `INSERT INTO layouts (name, description, columns, rows, is_default, is_system)
           VALUES (?, ?, ?, ?, 0, 0)`
        )
        .run(name, description, columns, rows);
    } catch (error) {
      if (String(error.code).includes('SQLITE_CONSTRAINT')) {
        throw new HttpError(409, `A layout named "${name}" already exists.`);
      }
      throw error;
    }

    res.status(201).json(serializeLayout(getLayout(info.lastInsertRowid)));
  } catch (error) {
    next(error);
  }
});

router.put('/:id', adminAuth, (req, res, next) => {
  try {
    const layout = getLayout(req.params.id);
    assertCustomLayout(layout);

    const name = req.body.name === undefined ? layout.name : normalizeName(req.body.name);
    const description =
      req.body.description === undefined
        ? layout.description
        : normalizeDescription(req.body.description);

    let { columns, rows } = layout;
    if (req.body.columns !== undefined || req.body.rows !== undefined) {
      ({ columns, rows } = validateDimensions(
        req.body.columns ?? layout.columns,
        req.body.rows ?? layout.rows
      ));
      const outside = listZones(layout.id).find(
        (zone) => zone.column_end > columns + 1 || zone.row_end > rows + 1
      );
      if (outside) {
        throw new HttpError(
          400,
          `Zone "${outside.zone_key}" would fall outside the new ${columns}×${rows} grid.`
        );
      }
    }

    try {
      db.prepare(
        'UPDATE layouts SET name = ?, description = ?, columns = ?, rows = ? WHERE id = ?'
      ).run(name, description, columns, rows, layout.id);
    } catch (error) {
      if (String(error.code).includes('SQLITE_CONSTRAINT')) {
        throw new HttpError(409, `A layout named "${name}" already exists.`);
      }
      throw error;
    }

    res.json(serializeLayout(getLayout(layout.id)));
  } catch (error) {
    next(error);
  }
});

router.delete('/:id', adminAuth, (req, res, next) => {
  try {
    const layout = getLayout(req.params.id);
    assertCustomLayout(layout);

    const usage = db.prepare('SELECT COUNT(*) AS count FROM devices WHERE layout_id = ?').get(layout.id);
    if (usage.count > 0) {
      throw new HttpError(
        409,
        `Layout "${layout.name}" is used by ${usage.count} display(s). Reassign them first.`
      );
    }

    db.prepare('DELETE FROM layouts WHERE id = ?').run(layout.id);
    res.json({ success: true, message: 'Layout deleted.' });
  } catch (error) {
    next(error);
  }
});

router.post('/:id/zones', adminAuth, (req, res, next) => {
  try {
    const layout = getLayout(req.params.id);
    assertCustomLayout(layout);

    const zones = listZones(layout.id);
    if (zones.length >= MAX_ZONES) {
      throw new HttpError(400, `A layout can contain at most ${MAX_ZONES} zones.`);
    }

    const key = String(req.body.key ?? '').trim().toLowerCase();
    const name = String(req.body.name ?? '').trim().slice(0, 80);
    if (req.body.kind !== undefined && !['media', 'service'].includes(req.body.kind)) {
      throw new HttpError(400, 'Zone kind must be "media" or "service".');
    }
    const kind = req.body.kind === 'service' ? 'service' : 'media';
    if (!KEY_PATTERN.test(key)) {
      throw new HttpError(400, 'Zone key must be 2-32 lowercase letters, digits or hyphens.');
    }
    if (!name) throw new HttpError(400, 'Zone name is required.');

    const grid = parseGrid(req.body);
    assertInsideLayout(layout, grid);
    assertNoOverlap(zones, { key, grid });

    const insert = db.transaction(() => {
      const sortOrder = zones.length ? Math.max(...zones.map((zone) => zone.sort_order)) + 1 : 1;
      const info = db
        .prepare(
          `INSERT INTO zones
             (layout_id, zone_key, name, kind, column_start, column_end, row_start, row_end, sort_order)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`
        )
        .run(
          layout.id,
          key,
          name,
          kind,
          grid.columnStart,
          grid.columnEnd,
          grid.rowStart,
          grid.rowEnd,
          sortOrder
        );
      if (kind === 'media') {
        db.prepare('INSERT INTO playlists (zone_id, name) VALUES (?, ?)').run(
          info.lastInsertRowid,
          `${name} playlist`
        );
      }
      return info.lastInsertRowid;
    });

    let zoneId;
    try {
      zoneId = insert();
    } catch (error) {
      if (String(error.code).includes('SQLITE_CONSTRAINT')) {
        throw new HttpError(409, `A zone with key "${key}" already exists in this layout.`);
      }
      throw error;
    }

    const zone = db.prepare('SELECT * FROM zones WHERE id = ?').get(zoneId);
    res.status(201).json(serializeZone(zone));
  } catch (error) {
    next(error);
  }
});

module.exports = router;
