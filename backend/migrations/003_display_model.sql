-- M1 display model: a device selects a layout, a layout owns grid zones, and
-- each media zone owns an ordered playlist. The classic layout reproduces the
-- v1.4 three-panel screen so existing installations keep their visual.

CREATE TABLE IF NOT EXISTS layouts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  description TEXT,
  columns INTEGER NOT NULL CHECK (columns BETWEEN 1 AND 6),
  rows INTEGER NOT NULL CHECK (rows BETWEEN 1 AND 6),
  is_default INTEGER NOT NULL DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS zones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  layout_id INTEGER NOT NULL,
  zone_key TEXT NOT NULL,
  name TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'media' CHECK (kind IN ('media', 'service')),
  column_start INTEGER NOT NULL,
  column_end INTEGER NOT NULL,
  row_start INTEGER NOT NULL,
  row_end INTEGER NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0,
  FOREIGN KEY (layout_id) REFERENCES layouts(id) ON DELETE CASCADE,
  UNIQUE (layout_id, zone_key),
  CHECK (column_start >= 1 AND column_end > column_start),
  CHECK (row_start >= 1 AND row_end > row_start)
);

CREATE TABLE IF NOT EXISTS devices (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  device_key TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  location TEXT,
  layout_id INTEGER NOT NULL,
  active INTEGER NOT NULL DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (layout_id) REFERENCES layouts(id)
);

CREATE TABLE IF NOT EXISTS playlists (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zone_id INTEGER NOT NULL UNIQUE,
  name TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (zone_id) REFERENCES zones(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS playlist_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  playlist_id INTEGER NOT NULL,
  content_id INTEGER,
  ad_id INTEGER,
  duration_seconds INTEGER NOT NULL DEFAULT 6 CHECK (duration_seconds BETWEEN 3 AND 300),
  sort_order INTEGER NOT NULL DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (playlist_id) REFERENCES playlists(id) ON DELETE CASCADE,
  FOREIGN KEY (content_id) REFERENCES content(id) ON DELETE CASCADE,
  FOREIGN KEY (ad_id) REFERENCES ad(id) ON DELETE CASCADE,
  CHECK (
    (content_id IS NOT NULL AND ad_id IS NULL)
    OR (content_id IS NULL AND ad_id IS NOT NULL)
  )
);

CREATE INDEX IF NOT EXISTS idx_zones_layout ON zones(layout_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_playlist_items_playlist ON playlist_items(playlist_id, sort_order);

INSERT OR IGNORE INTO layouts (id, name, description, columns, rows, is_default) VALUES
  (1, 'classic', 'Classic lobby: culture wall, live services and ads', 3, 2, 1),
  (2, 'split-2', 'Two equal media panels side by side', 2, 1, 0),
  (3, 'grid-4', 'Four equal media panels in a 2 by 2 grid', 2, 2, 0),
  (4, 'triple-column', 'Three equal media columns', 3, 1, 0),
  (5, 'media-service', 'One media panel plus the live services panel', 2, 1, 0);

INSERT OR IGNORE INTO zones
  (id, layout_id, zone_key, name, kind, column_start, column_end, row_start, row_end, sort_order)
VALUES
  (1, 1, 'culture', 'Culture Wall', 'media', 1, 3, 1, 3, 0),
  (2, 1, 'service', 'Live Services', 'service', 3, 4, 1, 2, 1),
  (3, 1, 'ads', 'Advertisements', 'media', 3, 4, 2, 3, 2),
  (4, 2, 'left', 'Left Panel', 'media', 1, 2, 1, 2, 0),
  (5, 2, 'right', 'Right Panel', 'media', 2, 3, 1, 2, 1),
  (6, 3, 'top-left', 'Top Left', 'media', 1, 2, 1, 2, 0),
  (7, 3, 'top-right', 'Top Right', 'media', 2, 3, 1, 2, 1),
  (8, 3, 'bottom-left', 'Bottom Left', 'media', 1, 2, 2, 3, 2),
  (9, 3, 'bottom-right', 'Bottom Right', 'media', 2, 3, 2, 3, 3),
  (10, 4, 'column-1', 'Column 1', 'media', 1, 2, 1, 2, 0),
  (11, 4, 'column-2', 'Column 2', 'media', 2, 3, 1, 2, 1),
  (12, 4, 'column-3', 'Column 3', 'media', 3, 4, 1, 2, 2),
  (13, 5, 'feature', 'Feature Media', 'media', 1, 2, 1, 2, 0),
  (14, 5, 'service', 'Live Services', 'service', 2, 3, 1, 2, 1);

INSERT OR IGNORE INTO devices (device_key, name, location, layout_id, active)
VALUES ('lobby-main', 'Main Lobby', 'Reception', 1, 1);

INSERT OR IGNORE INTO playlists (zone_id, name)
SELECT id, name || ' playlist'
FROM zones
WHERE layout_id = 1 AND kind = 'media';

-- Preserve the v1.4 screen for existing installations: every culture item and
-- ad that was visible before is copied into the matching classic zone playlist.
INSERT INTO playlist_items (playlist_id, content_id, duration_seconds, sort_order)
SELECT p.id, c.id, 6, c.sort_order
FROM playlists p
JOIN zones z ON z.id = p.zone_id
JOIN content c ON c.screen_type = 'culture'
WHERE z.zone_key = 'culture'
  AND NOT EXISTS (SELECT 1 FROM playlist_items pi WHERE pi.playlist_id = p.id);

INSERT INTO playlist_items (playlist_id, ad_id, duration_seconds, sort_order)
SELECT p.id, a.id, 8, a.sort_order
FROM playlists p
JOIN zones z ON z.id = p.zone_id
CROSS JOIN ad a
WHERE z.zone_key = 'ads'
  AND NOT EXISTS (SELECT 1 FROM playlist_items pi WHERE pi.playlist_id = p.id);
