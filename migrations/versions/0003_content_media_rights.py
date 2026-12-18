"""Persist media-rights references on content."""
from alembic import op
import sqlalchemy as sa

revision = "0003_content_media_rights"
down_revision = "0002_meta_oauth"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("content_items", sa.Column("media_right_ids", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

def downgrade():
    op.drop_column("content_items", "media_right_ids")
