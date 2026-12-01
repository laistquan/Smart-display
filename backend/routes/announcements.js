const express = require('express');
const db = require('../db');
const adminAuth = require('../middleware/auth');
const { HttpError } = require('../middleware/errors');
const {
  listAnnouncements,
  listActiveAnnouncements,
  getAnnouncement,
  serialize,
  validateAnnouncement
} = require('../lib/announcements');

const router = express.Router();

function parseId(value) {
  if (!/^\d+$/.test(String(value))) {
    throw new HttpError(400, 'Invalid announcement id.');
  }
  const id = Number(value);
  if (!Number.isInteger(id) || id < 1) {
    throw new HttpError(400, 'Invalid announcement id.');
  }
  return id;
}

router.get('/', adminAuth, (req, res) => {
  res.json(listAnnouncements());
});

router.get('/active', (req, res) => {
  res.json(listActiveAnnouncements());
});

router.post('/', adminAuth, (req, res, next) => {
  try {
    const values = validateAnnouncement(req.body);
    const info = db
      .prepare(
        `INSERT INTO announcements
           (title, body, kind, priority, active, starts_at, ends_at, updated_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)`
      )
      .run(
        values.title,
        values.body,
        values.kind,
        values.priority,
        values.active,
        values.starts_at,
        values.ends_at
      );
    res.status(201).json(serialize(getAnnouncement(info.lastInsertRowid)));
  } catch (error) {
    next(error);
  }
});

router.put('/:id', adminAuth, (req, res, next) => {
  try {
    const id = parseId(req.params.id);
    const existing = getAnnouncement(id);
    if (!existing) throw new HttpError(404, 'Announcement not found.');

    const values = validateAnnouncement(req.body, existing);
    db.prepare(
      `UPDATE announcements
       SET title = ?, body = ?, kind = ?, priority = ?, active = ?,
           starts_at = ?, ends_at = ?, updated_at = CURRENT_TIMESTAMP
       WHERE id = ?`
    ).run(
      values.title,
      values.body,
      values.kind,
      values.priority,
      values.active,
      values.starts_at,
      values.ends_at,
      id
    );
    res.json(serialize(getAnnouncement(id)));
  } catch (error) {
    next(error);
  }
});

router.delete('/:id', adminAuth, (req, res, next) => {
  try {
    const id = parseId(req.params.id);
    const existing = getAnnouncement(id);
    if (!existing) throw new HttpError(404, 'Announcement not found.');
    db.prepare('DELETE FROM announcements WHERE id = ?').run(id);
    res.json({ success: true, message: 'Announcement deleted successfully.' });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
