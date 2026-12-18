"""Track cross-Page interaction attempts."""
from alembic import op
import sqlalchemy as sa

revision = "0008_interaction_actions"
down_revision = "0007_webhook_events"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("interaction_actions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("source_asset_id", sa.String(128), nullable=False),
        sa.Column("target_asset_id", sa.String(128), nullable=False),
        sa.Column("target_post_id", sa.String(128), nullable=False),
        sa.Column("action_type", sa.String(32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("platform_action_id", sa.String(128), nullable=False),
        sa.Column("error_code", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_interaction_actions_idempotency_key", "interaction_actions", ["idempotency_key"], unique=True)
    op.create_index("ix_interaction_actions_source_asset_id", "interaction_actions", ["source_asset_id"])
    op.create_index("ix_interaction_actions_target_asset_id", "interaction_actions", ["target_asset_id"])
    op.create_index("ix_interaction_actions_target_post_id", "interaction_actions", ["target_post_id"])
    op.create_index("ix_interaction_actions_status", "interaction_actions", ["status"])

def downgrade():
    op.drop_index("ix_interaction_actions_status", table_name="interaction_actions")
    op.drop_index("ix_interaction_actions_target_post_id", table_name="interaction_actions")
    op.drop_index("ix_interaction_actions_target_asset_id", table_name="interaction_actions")
    op.drop_index("ix_interaction_actions_source_asset_id", table_name="interaction_actions")
    op.drop_index("ix_interaction_actions_idempotency_key", table_name="interaction_actions")
    op.drop_table("interaction_actions")
