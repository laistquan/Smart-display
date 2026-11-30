const express = require('express');
const db = require('../db');
const adminAuth = require('../middleware/auth');
const { listZones, listPlaylistItems } = require('../lib/display');

const router = express.Router();

router.get('/', adminAuth, (req, res) => {
  const layouts = db
    .prepare('SELECT * FROM layouts ORDER BY is_default DESC, id')
    .all();

  res.json(
    layouts.map((layout) => ({
      id: layout.id,
      name: layout.name,
      description: layout.description,
      columns: layout.columns,
      rows: layout.rows,
      isDefault: Boolean(layout.is_default),
      zones: listZones(layout.id).map((zone) => ({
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
      }))
    }))
  );
});

module.exports = router;
