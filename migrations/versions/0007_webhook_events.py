"""Persist verified Meta Webhook events."""
from alembic import op
import sqlalchemy as sa

revision = "0007_webhook_events"
down_revision = "0006_content_evidence_map"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("webhook_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("object_id", sa.String(128), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True)))
    op.create_index("ix_webhook_events_event_hash", "webhook_events", ["event_hash"], unique=True)
    op.create_index("ix_webhook_events_event_type", "webhook_events", ["event_type"])
    op.create_index("ix_webhook_events_status", "webhook_events", ["status"])

def downgrade():
    op.drop_index("ix_webhook_events_status", table_name="webhook_events")
    op.drop_index("ix_webhook_events_event_type", table_name="webhook_events")
    op.drop_index("ix_webhook_events_event_hash", table_name="webhook_events")
    op.drop_table("webhook_events")
