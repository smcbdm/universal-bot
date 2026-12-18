"""Track Page publication attempts and prevent duplicate submissions."""
from alembic import op
import sqlalchemy as sa

revision = "0004_publications"
down_revision = "0003_content_media_rights"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("publications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("content_id", sa.Integer(), sa.ForeignKey("content_items.id"), nullable=False),
        sa.Column("asset_external_id", sa.String(128), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("platform_post_id", sa.String(128), nullable=False),
        sa.Column("error_code", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_publications_idempotency_key", "publications", ["idempotency_key"], unique=True)
    op.create_index("ix_publications_content_id", "publications", ["content_id"])
    op.create_index("ix_publications_asset_external_id", "publications", ["asset_external_id"])
    op.create_index("ix_publications_status", "publications", ["status"])

def downgrade():
    op.drop_index("ix_publications_status", table_name="publications")
    op.drop_index("ix_publications_asset_external_id", table_name="publications")
    op.drop_index("ix_publications_content_id", table_name="publications")
    op.drop_index("ix_publications_idempotency_key", table_name="publications")
    op.drop_table("publications")
