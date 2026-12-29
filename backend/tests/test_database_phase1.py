from sqlalchemy import text

from app.core.database import engine


EXPECTED_TABLES = {
    "alembic_version",
    "wards",
    "departments",
    "users",
    "issue_categories",
    "civic_reports",
    "report_attachments",
    "report_assignments",
    "report_status_history",
    "report_duplicates",
    "report_supports",
    "notifications",
    "audit_logs",
    "refresh_tokens",
    "hotspots",
    "report_feedback",
}


def test_database_has_phase_one_tables():
    with engine.connect() as connection:
        tables = {
            row[0]
            for row in connection.execute(text("SHOW TABLES"))
        }
    assert EXPECTED_TABLES.issubset(tables)


def test_mock_row_counts():
    with engine.connect() as connection:
        counts = {
            table: connection.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
            for table in ("wards", "departments", "issue_categories", "users", "civic_reports")
        }
    assert counts == {
        "wards": 15,
        "departments": 6,
        "issue_categories": 7,
        "users": 27,
        "civic_reports": 300,
    }
