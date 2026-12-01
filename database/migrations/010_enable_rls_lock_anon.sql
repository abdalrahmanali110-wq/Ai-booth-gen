-- Lock PostgREST against the published anon key.
--
-- GET /auth/config intentionally exposes supabase_url + supabase_anon_key for
-- browser Google OAuth. The FastAPI backend is the only app data plane and uses
-- the service-role key (BYPASSRLS). Without RLS, anon/authenticated JWTs can
-- read and write every public table via /rest/v1, bypassing FastAPI authz.
--
-- Enable RLS with no policies => default deny for anon and authenticated.
-- Service role continues to work unchanged.
--
-- Apply after migrations 001–009 (and schema.sql baseline tables).

DO $$
DECLARE
  tbl text;
BEGIN
  FOREACH tbl IN ARRAY ARRAY[
    'users',
    'booth_requests',
    'generated_images',
    'supplier_recommendations',
    'chat_sessions',
    'chat_messages',
    'booth_requirements',
    'project_proposals',
    'booth_designs',
    'anonymous_visitors',
    'generation_attempts',
    'model_3d_jobs',
    'leads'
  ]
  LOOP
    IF to_regclass('public.' || tbl) IS NOT NULL THEN
      EXECUTE format(
        'ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY',
        tbl
      );
    END IF;
  END LOOP;
END $$;
