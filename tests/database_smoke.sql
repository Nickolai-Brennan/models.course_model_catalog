-- Run after initial migration on a disposable database.
DO $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname='postgis') THEN
   RAISE EXCEPTION 'PostGIS missing';
 END IF;
 IF to_regclass('course_models.result') IS NULL OR to_regclass('registry.source_input') IS NULL THEN
   RAISE EXCEPTION 'Required tables missing';
 END IF;
END $$;
