"""Add per-Page editorial strategy configuration."""
from alembic import op
import sqlalchemy as sa

revision = "0011_page_strategies"
down_revision = "0010_profile_posts"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("page_strategies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("asset_external_id", sa.String(128), nullable=False, unique=True),
        sa.Column("editorial_role", sa.Text(), nullable=False),
        sa.Column("audience", sa.Text(), nullable=False),
        sa.Column("topics", sa.JSON(), nullable=False),
        sa.Column("keywords", sa.JSON(), nullable=False),
        sa.Column("tone", sa.String(128), nullable=False),
        sa.Column("prohibited_topics", sa.JSON(), nullable=False),
        sa.Column("research_interval_hours", sa.Integer(), nullable=False),
        sa.Column("post_interval_hours", sa.Integer(), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False),
        sa.Column("auto_publish", sa.Boolean(), nullable=False),
        sa.Column("require_human_approval", sa.Boolean(), nullable=False),
        sa.Column("next_research_at", sa.DateTime(timezone=True)),
        sa.Column("next_publish_at", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_page_strategies_asset_external_id", "page_strategies", ["asset_external_id"], unique=True)

def downgrade():
    op.drop_index("ix_page_strategies_asset_external_id", table_name="page_strategies")
    op.drop_table("page_strategies")
