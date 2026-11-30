const express = require('express');
const path = require('node:path');
const fs = require('node:fs');
const db = require('../db');
const config = require('../config');
const adminAuth = require('../middleware/auth');
const { HttpError } = require('../middleware/errors');
const {
  createUploader,
  assertSignature,
  removeUploadedFile,
  normalizeOriginalName,
  mediaTypeFor
} = require('../lib/uploads');

const router = express.Router();
const upload = createUploader('content');

function normalizeTitle(value) {
  const title = String(value ?? '').trim().slice(0, 200);
  return title || 'Untitled';
}

function parseSortOrder(value) {
  const parsed = Number.parseInt(value, 10);
  return Number.isInteger(parsed) && parsed >= 0 ? parsed : 0;
}

router.get('/', (req, res) => {
  const rows = db.prepare('SELECT * FROM content ORDER BY sort_order, id').all();
  res.json(rows);
});

router.get('/screen/:type', (req, res, next) => {
  const { type } = req.params;
  if (!['culture', 'service'].includes(type)) {
    return next(new HttpError(400, 'Unknown screen type. Expected "culture" or "service".'));
  }
  const rows = db
    .prepare('SELECT * FROM content WHERE screen_type = ? ORDER BY sort_order, id')
    .all(type);
  res.json(rows);
});

router.post('/', adminAuth, upload.single('file'), (req, res, next) => {
  try {
    if (!req.file) {
      throw new HttpError(400, 'A media file is required.');
    }

    assertSignature(req.file);

    const screenType = String(req.body.screen_type || 'culture').trim();
    if (screenType !== 'culture') {
      throw new HttpError(
        400,
        'Only the culture screen accepts content in the current version. Per-zone assignment ships with split-screen.'
      );
    }

    const info = db
      .prepare(
        `INSERT INTO content (title, type, file_path, screen_type, sort_order, original_name)
         VALUES (?, ?, ?, ?, ?, ?)`
      )
      .run(
        normalizeTitle(req.body.title),
        mediaTypeFor(req.file.originalname),
        `/uploads/${req.file.filename}`,
        screenType,
        parseSortOrder(req.body.sort_order),
        normalizeOriginalName(req.file.originalname)
      );

    res.status(201).json({
      id: info.lastInsertRowid,
      title: normalizeTitle(req.body.title),
      type: mediaTypeFor(req.file.originalname),
      screen_type: screenType,
      file_path: `/uploads/${req.file.filename}`,
      original_name: normalizeOriginalName(req.file.originalname)
    });
  } catch (error) {
    if (req.file) removeUploadedFile(req.file);
    next(error);
  }
});

router.delete('/:id', adminAuth, (req, res, next) => {
  try {
    const id = Number.parseInt(req.params.id, 10);
    if (!Number.isInteger(id) || id < 1) {
      throw new HttpError(400, 'Invalid content id.');
    }

    const row = db.prepare('SELECT file_path FROM content WHERE id = ?').get(id);
    if (!row) {
      throw new HttpError(404, 'Content not found.');
    }

    db.prepare('DELETE FROM content WHERE id = ?').run(id);

    if (row.file_path) {
      const fullPath = path.join(config.uploadDir, path.basename(row.file_path));
      if (fs.existsSync(fullPath)) fs.unlinkSync(fullPath);
    }

    res.json({ success: true, message: 'Content deleted successfully.' });
  } catch (error) {
    if (error.code === 'ENOENT') {
      return res.json({ success: true, message: 'Content deleted; file was already missing.' });
    }
    next(error);
  }
});

module.exports = router;
