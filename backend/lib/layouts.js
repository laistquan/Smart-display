const db = require('../db');
const { HttpError } = require('../middleware/errors');

const KEY_PATTERN = /^[a-z0-9][a-z0-9-]{1,31}$/;
const MAX_GRID = 6;
const MAX_ZONES = 12;

function text(value, fallback = '') {
  return String(value ?? fallback).trim();
}

function positiveId(value) {
  const id = Number.parseInt(value, 10);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function readInt(value, fallback) {
  if (value === undefined || value === null || value === '') return fallback;
  const parsed = Number(value);
  return Number.isInteger(parsed) ? parsed : null;
}

function normalizeName(value) {
  const name = text(value).slice(0, 80);
  if (!name) throw new HttpError(400, 'Layout name is required.');
  return name;
}

function normalizeDescription(value) {
  return text(value).slice(0, 300);
}

function validateDimensions(columns, rows) {
  const parsedColumns = readInt(columns, null);
  const parsedRows = readInt(rows, null);
  if (
    !parsedColumns ||
    !parsedRows ||
    parsedColumns < 1 ||
    parsedRows < 1 ||
    parsedColumns > MAX_GRID ||
    parsedRows > MAX_GRID
  ) {
    throw new HttpError(400, `Grid must be between 1 and ${MAX_GRID} columns and rows.`);
  }
  return { columns: parsedColumns, rows: parsedRows };
}

function parseGrid(body, current = null) {
  const grid = {
    columnStart: readInt(
      body.columnStart ?? body.column_start,
      current ? current.column_start : null
    ),
    columnEnd: readInt(body.columnEnd ?? body.column_end, current ? current.column_end : null),
    rowStart: readInt(body.rowStart ?? body.row_start, current ? current.row_start : null),
    rowEnd: readInt(body.rowEnd ?? body.row_end, current ? current.row_end : null)
  };

  if (Object.values(grid).some((value) => value === null)) {
    throw new HttpError(400, 'Zone grid coordinates must be integers.');
  }
  if (grid.columnStart >= grid.columnEnd || grid.rowStart >= grid.rowEnd) {
    throw new HttpError(400, 'A zone must span at least one column and one row.');
  }
  return grid;
}

function assertInsideLayout(layout, grid) {
  if (
    grid.columnStart < 1 ||
    grid.rowStart < 1 ||
    grid.columnEnd > layout.columns + 1 ||
    grid.rowEnd > layout.rows + 1
  ) {
    throw new HttpError(
      400,
      `Zone is outside the ${layout.columns}×${layout.rows} layout grid.`
    );
  }
}

function overlaps(a, b) {
  return (
    a.columnStart < b.columnEnd &&
    b.columnStart < a.columnEnd &&
    a.rowStart < b.rowEnd &&
    b.rowStart < a.rowEnd
  );
}

function assertNoOverlap(zones, candidate) {
  const conflict = zones.find(
    (zone) =>
      zone.id !== candidate.id &&
      overlaps(
        {
          columnStart: zone.column_start,
          columnEnd: zone.column_end,
          rowStart: zone.row_start,
          rowEnd: zone.row_end
        },
        candidate.grid
      )
  );
  if (conflict) {
    throw new HttpError(400, `Zone overlaps existing zone "${conflict.zone_key}".`);
  }
}

function getLayout(id) {
  const layoutId = positiveId(id);
  if (!layoutId) throw new HttpError(400, 'Invalid layout id.');
  const layout = db.prepare('SELECT * FROM layouts WHERE id = ?').get(layoutId);
  if (!layout) throw new HttpError(404, 'Layout not found.');
  return layout;
}

function getZoneWithLayout(id) {
  const zoneId = positiveId(id);
  if (!zoneId) throw new HttpError(400, 'Invalid zone id.');
  const zone = db
    .prepare(
      `SELECT z.*, l.columns, l.rows, l.is_system, l.name AS layout_name
       FROM zones z JOIN layouts l ON l.id = z.layout_id
       WHERE z.id = ?`
    )
    .get(zoneId);
  if (!zone) throw new HttpError(404, 'Zone not found.');
  return zone;
}

function assertCustomLayout(layout) {
  if (layout.is_system) {
    throw new HttpError(400, 'Built-in layouts are read-only. Duplicate it to make changes.');
  }
}

module.exports = {
  KEY_PATTERN,
  MAX_GRID,
  MAX_ZONES,
  positiveId,
  normalizeName,
  normalizeDescription,
  validateDimensions,
  parseGrid,
  assertInsideLayout,
  assertNoOverlap,
  getLayout,
  getZoneWithLayout,
  assertCustomLayout
};
