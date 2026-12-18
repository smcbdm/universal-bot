"""Store claim-to-source evidence mapping for AI drafts."""
from alembic import op
import sqlalchemy as sa

revision = "0006_content_evidence_map"
down_revision = "0005_system_controls"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("content_items", sa.Column("evidence_map", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

def downgrade():
    op.drop_column("content_items", "evidence_map")
