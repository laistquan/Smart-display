const db = require('../db');
const { HttpError } = require('../middleware/errors');

const KINDS = ['notice', 'birthday', 'event', 'welcome'];
const MAX_ACTIVE = 20;

function serialize(row) {
  return {
    id: row.id,
    title: row.title,
    body: row.body,
    kind: row.kind,
    priority: row.priority,
    active: Boolean(row.active),
    startsAt: row.starts_at === null ? null : new Date(row.starts_at).toISOString(),
    endsAt: row.ends_at === null ? null : new Date(row.ends_at).toISOString(),
    createdAt: row.created_at,
    updatedAt: row.updated_at
  };
}

function parseOptionalDate(value, name) {
  if (value === null || value === undefined || String(value).trim() === '') return null;
  const parsed = Date.parse(value);
  if (!Number.isFinite(parsed)) {
    throw new HttpError(400, `${name} must be a valid date.`);
  }
  return parsed;
}

function validateAnnouncement(body, existing = {}) {
  const title = String(body.title ?? existing.title ?? '').trim();
  if (!title) throw new HttpError(400, 'title is required.');
  if (title.length > 120) throw new HttpError(400, 'title must be 120 characters or fewer.');

  const text = String(body.body ?? existing.body ?? '').trim();
  if (text.length > 500) throw new HttpError(400, 'body must be 500 characters or fewer.');

  const kind = String(body.kind ?? existing.kind ?? 'notice').trim() || 'notice';
  if (!KINDS.includes(kind)) {
    throw new HttpError(400, `kind must be one of: ${KINDS.join(', ')}.`);
  }

  const priority = Number(body.priority ?? existing.priority ?? 0);
  if (!Number.isInteger(priority) || priority < -10 || priority > 10) {
    throw new HttpError(400, 'priority must be an integer between -10 and 10.');
  }

  const active =
    body.active === undefined ? (existing.active === undefined ? true : Boolean(existing.active)) : Boolean(body.active);
  const existingStarts =
    existing.starts_at === null || existing.starts_at === undefined
      ? null
      : new Date(existing.starts_at).toISOString();
  const existingEnds =
    existing.ends_at === null || existing.ends_at === undefined
      ? null
      : new Date(existing.ends_at).toISOString();
  const startsAt = parseOptionalDate(
    body.startsAt !== undefined ? body.startsAt : existingStarts,
    'startsAt'
  );
  const endsAt = parseOptionalDate(body.endsAt !== undefined ? body.endsAt : existingEnds, 'endsAt');

  if (startsAt !== null && endsAt !== null && endsAt <= startsAt) {
    throw new HttpError(400, 'endsAt must be after startsAt.');
  }

  return {
    title,
    body: text,
    kind,
    priority,
    active: active ? 1 : 0,
    starts_at: startsAt,
    ends_at: endsAt
  };
}

function listAnnouncements() {
  return db
    .prepare('SELECT * FROM announcements ORDER BY priority DESC, id DESC')
    .all()
    .map(serialize);
}

function listActiveAnnouncements(now = Date.now()) {
  return db
    .prepare(
      `SELECT * FROM announcements
       WHERE active = 1
         AND (starts_at IS NULL OR starts_at <= ?)
         AND (ends_at IS NULL OR ends_at >= ?)
       ORDER BY priority DESC, id DESC
       LIMIT ?`
    )
    .all(now, now, MAX_ACTIVE)
    .map(serialize);
}

function getAnnouncement(id) {
  return db.prepare('SELECT * FROM announcements WHERE id = ?').get(id) || null;
}

module.exports = {
  KINDS,
  MAX_ACTIVE,
  serialize,
  validateAnnouncement,
  listAnnouncements,
  listActiveAnnouncements,
  getAnnouncement
};
