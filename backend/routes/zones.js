const express = require('express');
const db = require('../db');
const adminAuth = require('../middleware/auth');
const { HttpError } = require('../middleware/errors');
const { listPlaylistItems, replacePlaylistItems } = require('../lib/display');

const router = express.Router();
const MAX_ITEMS = 100;

function positiveId(value) {
  const id = Number.parseInt(value, 10);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function validateItems(rawItems) {
  if (!Array.isArray(rawItems)) {
    throw new HttpError(400, 'items must be an array.');
  }
  if (rawItems.length > MAX_ITEMS) {
    throw new HttpError(400, `A playlist can contain at most ${MAX_ITEMS} items.`);
  }

  const seen = new Set();
  return rawItems.map((raw, index) => {
    if (!raw || typeof raw !== 'object') {
      throw new HttpError(400, `Item ${index + 1} is invalid.`);
    }

    const contentId = positiveId(raw.contentId ?? raw.content_id);
    const adId = positiveId(raw.adId ?? raw.ad_id);
    if ((contentId === null) === (adId === null)) {
      throw new HttpError(400, `Item ${index + 1} must reference exactly one content or ad.`);
    }

    const sourceKey = contentId ? `content:${contentId}` : `ad:${adId}`;
    if (seen.has(sourceKey)) {
      throw new HttpError(400, `Item ${index + 1} duplicates an earlier media item.`);
    }
    seen.add(sourceKey);

    const exists = contentId
      ? db.prepare('SELECT id FROM content WHERE id = ?').get(contentId)
      : db.prepare('SELECT id FROM ad WHERE id = ?').get(adId);
    if (!exists) {
      throw new HttpError(400, `Item ${index + 1} references media that does not exist.`);
    }

    const duration = Number.parseInt(raw.durationSeconds ?? raw.duration_seconds, 10);
    const durationSeconds = Number.isInteger(duration) && duration >= 3 && duration <= 300
      ? duration
      : contentId
        ? 6
        : 8;

    return { contentId, adId, durationSeconds };
  });
}

router.put('/:id/playlist', adminAuth, (req, res, next) => {
  try {
    const zoneId = Number.parseInt(req.params.id, 10);
    if (!Number.isInteger(zoneId) || zoneId < 1) {
      throw new HttpError(400, 'Invalid zone id.');
    }

    const zone = db.prepare('SELECT id, kind FROM zones WHERE id = ?').get(zoneId);
    if (!zone) {
      throw new HttpError(404, 'Zone not found.');
    }
    if (zone.kind !== 'media') {
      throw new HttpError(400, 'Service zones do not accept a playlist.');
    }

    const items = validateItems(req.body.items);
    replacePlaylistItems(zoneId, items);

    res.json({ zoneId, ...listPlaylistItems(zoneId) });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
