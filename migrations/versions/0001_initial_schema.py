"""Initial Universal Bot data schema."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    asset_type = sa.Enum("PROFILE", "PAGE", name="assettype")
    job_status = sa.Enum("PENDING", "VALIDATING", "QUEUED", "RUNNING", "SUCCEEDED", "RETRY_WAIT", "FAILED", "BLOCKED", name="jobstatus")
    bind = op.get_bind()
    asset_type.create(bind, checkfirst=True)
    job_status.create(bind, checkfirst=True)
    op.create_table("assets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(128), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("asset_type", asset_type, nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("permission_snapshot", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_assets_external_id", "assets", ["external_id"], unique=True)
    op.create_table("sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("canonical_url", sa.Text()),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("publisher", sa.String(255), nullable=False),
        sa.Column("author", sa.String(255), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True)),
        sa.Column("accessed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verification", sa.JSON(), nullable=False))
    op.create_index("ix_sources_canonical_url", "sources", ["canonical_url"])
    op.create_table("content_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("source_ids", sa.JSON(), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_content_items_status", "content_items", ["status"])
    op.create_index("ix_content_items_content_hash", "content_items", ["content_hash"])
    op.create_table("media_rights",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("media_url", sa.Text(), nullable=False),
        sa.Column("creator", sa.String(255), nullable=False),
        sa.Column("rights_holder", sa.String(255), nullable=False),
        sa.Column("license_name", sa.String(255), nullable=False),
        sa.Column("license_url", sa.Text(), nullable=False),
        sa.Column("attribution_required", sa.Boolean(), nullable=False),
        sa.Column("permission_evidence", sa.Text(), nullable=False),
        sa.Column("approved_for_publication", sa.Boolean(), nullable=False),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_media_rights_approved_for_publication", "media_rights", ["approved_for_publication"])
    op.create_table("jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("job_type", sa.String(64), nullable=False),
        sa.Column("status", job_status, nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("last_error_code", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_jobs_job_type", "jobs", ["job_type"])
    op.create_index("ix_jobs_status", "jobs", ["status"])
    op.create_index("ix_jobs_type_status_created", "jobs", ["job_type", "status", "created_at"])
    op.create_table("audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actor", sa.String(128), nullable=False),
        sa.Column("action", sa.String(128), nullable=False),
        sa.Column("resource_type", sa.String(64), nullable=False),
        sa.Column("resource_id", sa.String(128), nullable=False),
        sa.Column("outcome", sa.String(32), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])

def downgrade():
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("ix_jobs_type_status_created", table_name="jobs")
    op.drop_index("ix_jobs_status", table_name="jobs")
    op.drop_index("ix_jobs_job_type", table_name="jobs")
    op.drop_table("jobs")
    op.drop_index("ix_media_rights_approved_for_publication", table_name="media_rights")
    op.drop_table("media_rights")
    op.drop_index("ix_content_items_content_hash", table_name="content_items")
    op.drop_index("ix_content_items_status", table_name="content_items")
    op.drop_table("content_items")
    op.drop_index("ix_sources_canonical_url", table_name="sources")
    op.drop_table("sources")
    op.drop_index("ix_assets_external_id", table_name="assets")
    op.drop_table("assets")
    sa.Enum(name="jobstatus").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="assettype").drop(op.get_bind(), checkfirst=True)
