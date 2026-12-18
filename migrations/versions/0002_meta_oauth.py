"""Meta OAuth state and encrypted token vault."""
from alembic import op
import sqlalchemy as sa

revision = "0002_meta_oauth"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("oauth_states",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("state_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_oauth_states_state_hash", "oauth_states", ["state_hash"], unique=True)
    op.create_table("meta_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("asset_external_id", sa.String(128), nullable=False, unique=True),
        sa.Column("token_ciphertext", sa.Text(), nullable=False),
        sa.Column("token_type", sa.String(32), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("granted_scopes", sa.JSON(), nullable=False),
        sa.Column("page_tasks", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_meta_tokens_asset_external_id", "meta_tokens", ["asset_external_id"], unique=True)

def downgrade():
    op.drop_index("ix_meta_tokens_asset_external_id", table_name="meta_tokens")
    op.drop_table("meta_tokens")
    op.drop_index("ix_oauth_states_state_hash", table_name="oauth_states")
    op.drop_table("oauth_states")
