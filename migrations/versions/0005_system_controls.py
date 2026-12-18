"""Persistent automation and emergency stop controls."""
from alembic import op
import sqlalchemy as sa

revision = "0005_system_controls"
down_revision = "0004_publications"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("system_controls",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("automation_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("publishing_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("interaction_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("emergency_stop", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.execute("INSERT INTO system_controls (id, automation_enabled, publishing_enabled, interaction_enabled, emergency_stop, updated_at) VALUES (1, false, false, false, true, CURRENT_TIMESTAMP)")

def downgrade():
    op.drop_table("system_controls")
