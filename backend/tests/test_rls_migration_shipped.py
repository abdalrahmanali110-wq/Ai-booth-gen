"""Guard: shipped SQL must enable RLS so the public anon key cannot hit PostgREST."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MIGRATION = ROOT / "database" / "migrations" / "010_enable_rls_lock_anon.sql"
SCHEMA = ROOT / "database" / "schema.sql"

REQUIRED_TABLES = (
    "users",
    "booth_requests",
    "generated_images",
    "supplier_recommendations",
    "chat_sessions",
    "chat_messages",
    "booth_requirements",
    "project_proposals",
    "booth_designs",
    "anonymous_visitors",
    "generation_attempts",
    "model_3d_jobs",
    "leads",
)


def test_rls_migration_enables_security_on_app_tables():
    sql = MIGRATION.read_text(encoding="utf-8")
    assert "ENABLE ROW LEVEL SECURITY" in sql
    for table in REQUIRED_TABLES:
        assert table in sql, f"migration must cover {table}"


def test_schema_sql_enables_rls_on_baseline_tables():
    sql = SCHEMA.read_text(encoding="utf-8")
    assert "ENABLE ROW LEVEL SECURITY" in sql
    for table in (
        "users",
        "booth_requests",
        "chat_sessions",
        "chat_messages",
        "booth_requirements",
        "booth_designs",
    ):
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY" in sql


def test_frontend_does_not_query_tables_with_anon_client():
    """Anon key is Auth-only; data must stay on the FastAPI path."""
    frontend = ROOT / "frontend" / "src"
    offenders = []
    for path in list(frontend.rglob("*.js")) + list(frontend.rglob("*.jsx")):
        for line in path.read_text(encoding="utf-8").splitlines():
            lowered = line.lower()
            if "supabase" in lowered and ".from(" in lowered:
                offenders.append(f"{path.relative_to(ROOT)}: {line.strip()}")
    assert offenders == []
