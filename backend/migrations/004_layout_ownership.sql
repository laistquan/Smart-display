-- Add a system/custom distinction so built-in presets stay read-only.
ALTER TABLE layouts ADD COLUMN is_system INTEGER NOT NULL DEFAULT 0;

UPDATE layouts
SET is_system = 1
WHERE name IN ('classic', 'split-2', 'grid-4', 'triple-column', 'media-service');
