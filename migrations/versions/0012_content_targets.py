"""Associate generated content with its intended Page."""
from alembic import op
import sqlalchemy as sa

revision = "0012_content_targets"
down_revision = "0011_page_strategies"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("content_items", sa.Column("target_asset_ids", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

def downgrade():
    op.drop_column("content_items", "target_asset_ids")
