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
  normalizeOriginalName
} = require('../lib/uploads');

const router = express.Router();
const upload = createUploader('ad');

function normalizeTitle(value) {
  const title = String(value ?? '').trim().slice(0, 200);
  return title || 'Untitled Ad';
}

function parseSortOrder(value) {
  const parsed = Number.parseInt(value, 10);
  return Number.isInteger(parsed) && parsed >= 0 ? parsed : 0;
}

router.get('/', (req, res) => {
  const rows = db.prepare('SELECT * FROM ad ORDER BY sort_order, id').all();
  res.json(rows);
});

router.post('/', adminAuth, upload.single('file'), (req, res, next) => {
  try {
    if (!req.file) {
      throw new HttpError(400, 'An ad image is required.');
    }

    assertSignature(req.file);

    const info = db
      .prepare('INSERT INTO ad (title, file_path, sort_order, original_name) VALUES (?, ?, ?, ?)')
      .run(
        normalizeTitle(req.body.title),
        `/uploads/${req.file.filename}`,
        parseSortOrder(req.body.sort_order),
        normalizeOriginalName(req.file.originalname)
      );

    res.status(201).json({
      id: info.lastInsertRowid,
      title: normalizeTitle(req.body.title),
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
      throw new HttpError(400, 'Invalid ad id.');
    }

    const row = db.prepare('SELECT file_path FROM ad WHERE id = ?').get(id);
    if (!row) {
      throw new HttpError(404, 'Ad not found.');
    }

    db.prepare('DELETE FROM ad WHERE id = ?').run(id);

    if (row.file_path) {
      const fullPath = path.join(config.uploadDir, path.basename(row.file_path));
      if (fs.existsSync(fullPath)) fs.unlinkSync(fullPath);
    }

    res.json({ success: true, message: 'Ad deleted successfully.' });
  } catch (error) {
    if (error.code === 'ENOENT') {
      return res.json({ success: true, message: 'Ad deleted; file was already missing.' });
    }
    next(error);
  }
});

module.exports = router;
