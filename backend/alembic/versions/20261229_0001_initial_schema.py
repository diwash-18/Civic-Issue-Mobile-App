"""initial civic issue database schema

Revision ID: 20261229_0001
Revises:
Create Date: 2026-12-29
"""

from alembic import op
import sqlalchemy as sa


revision = "20261229_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "wards",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("municipality", sa.String(100), nullable=False),
        sa.Column("ward_no", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.UniqueConstraint("municipality", "ward_no", name="uq_ward_municipality_no"),
    )
    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("contact", sa.String(100)),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(120), nullable=False, unique=True),
        sa.Column("phone", sa.String(20), unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.Enum("CITIZEN", "OFFICER", "STAFF", "ADMIN", name="user_role"), nullable=False),
        sa.Column("ward_id", sa.Integer(), sa.ForeignKey("wards.id")),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_table(
        "issue_categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("severity", sa.Integer(), nullable=False),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id")),
        sa.Column("sla_hours", sa.Integer()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.CheckConstraint("severity BETWEEN 1 AND 3", name="ck_category_severity"),
    )
    op.create_table(
        "civic_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ref_code", sa.String(20), nullable=False, unique=True),
        sa.Column("citizen_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("issue_categories.id"), nullable=False),
        sa.Column("ward_id", sa.Integer(), sa.ForeignKey("wards.id"), nullable=False),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("latitude", sa.DECIMAL(9, 6), nullable=False),
        sa.Column("longitude", sa.DECIMAL(9, 6), nullable=False),
        sa.Column("address", sa.String(255)),
        sa.Column("status", sa.Enum("SUBMITTED", "UNDER_REVIEW", "NEEDS_INFORMATION", "ASSIGNED", "IN_PROGRESS", "ON_HOLD", "RESOLVED", "CLOSED", "REJECTED", "REOPENED", name="report_status"), nullable=False, server_default="SUBMITTED"),
        sa.Column("priority", sa.Enum("LOW", "MEDIUM", "HIGH", name="priority_level")),
        sa.Column("suggested_priority", sa.Enum("LOW", "MEDIUM", "HIGH", name="suggested_priority_level")),
        sa.Column("near_sensitive", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("due_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), server_onupdate=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
    )
    op.create_index("idx_queue", "civic_reports", ["ward_id", "status", "priority"])
    op.create_index("idx_dup", "civic_reports", ["category_id", "created_at"])
    op.create_table("report_attachments", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("uploaded_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("file_path", sa.String(255), nullable=False), sa.Column("mime_type", sa.String(100), nullable=False), sa.Column("size_bytes", sa.Integer(), nullable=False), sa.Column("kind", sa.Enum("BEFORE", "AFTER", name="attachment_kind"), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("report_assignments", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id"), nullable=False), sa.Column("staff_id", sa.Integer(), sa.ForeignKey("users.id")), sa.Column("assigned_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("note", sa.Text()), sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")), sa.Column("ended_at", sa.DateTime(timezone=True)))
    op.create_table("report_status_history", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("old_status", sa.String(30), nullable=False), sa.Column("new_status", sa.String(30), nullable=False), sa.Column("changed_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("remark", sa.Text()), sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("report_duplicates", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("matched_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("similarity", sa.DECIMAL(5, 4)), sa.Column("distance_m", sa.DECIMAL(9, 2)), sa.Column("decision", sa.Enum("PENDING", "CONFIRMED", "DISMISSED", name="duplicate_decision")), sa.Column("decided_by", sa.Integer(), sa.ForeignKey("users.id")), sa.UniqueConstraint("report_id", "matched_id", name="uq_report_duplicate_pair"))
    op.create_table("report_supports", sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), primary_key=True), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("notifications", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id")), sa.Column("message", sa.String(255), nullable=False), sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.text("false")), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("audit_logs", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")), sa.Column("action", sa.String(100), nullable=False), sa.Column("entity", sa.String(100), nullable=False), sa.Column("entity_id", sa.Integer()), sa.Column("details", sa.Text()), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("refresh_tokens", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("token_hash", sa.String(255), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("revoked_at", sa.DateTime(timezone=True)))
    op.create_table("hotspots", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("center_lat", sa.DECIMAL(9, 6), nullable=False), sa.Column("center_lon", sa.DECIMAL(9, 6), nullable=False), sa.Column("report_count", sa.Integer(), nullable=False), sa.Column("top_category_id", sa.Integer(), sa.ForeignKey("issue_categories.id")), sa.Column("period_from", sa.DateTime(timezone=True), nullable=False), sa.Column("period_to", sa.DateTime(timezone=True), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")))
    op.create_table("report_feedback", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("report_id", sa.Integer(), sa.ForeignKey("civic_reports.id"), nullable=False), sa.Column("citizen_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("rating", sa.Integer(), nullable=False), sa.Column("comment", sa.Text()), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")), sa.UniqueConstraint("report_id", "citizen_id", name="uq_report_feedback"), sa.CheckConstraint("rating BETWEEN 1 AND 5", name="ck_feedback_rating"))


def downgrade() -> None:
    for table in ("report_feedback", "hotspots", "refresh_tokens", "audit_logs", "notifications", "report_supports", "report_duplicates", "report_status_history", "report_assignments", "report_attachments", "civic_reports", "issue_categories", "users", "departments", "wards"):
        op.drop_table(table)
