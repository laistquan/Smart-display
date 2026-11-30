-- Keep the human-readable upload name next to the UUID filename on disk.
ALTER TABLE content ADD COLUMN original_name TEXT;
ALTER TABLE ad ADD COLUMN original_name TEXT;
