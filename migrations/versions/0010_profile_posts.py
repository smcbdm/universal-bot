"""Store Profile posts discovered through authorized User Webhooks."""
from alembic import op
import sqlalchemy as sa

revision = "0010_profile_posts"
down_revision = "0009_job_schedule"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("profile_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_external_id", sa.String(128), nullable=False),
        sa.Column("platform_post_id", sa.String(128), nullable=False, unique=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("permalink_url", sa.Text(), nullable=False),
        sa.Column("platform_created_at", sa.DateTime(timezone=True)),
        sa.Column("source_event_id", sa.Integer(), sa.ForeignKey("webhook_events.id"), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_profile_posts_profile_external_id", "profile_posts", ["profile_external_id"])
    op.create_index("ix_profile_posts_platform_post_id", "profile_posts", ["platform_post_id"], unique=True)
    op.create_index("ix_profile_posts_source_event_id", "profile_posts", ["source_event_id"])
    op.create_index("ix_profile_posts_status", "profile_posts", ["status"])

def downgrade():
    op.drop_index("ix_profile_posts_status", table_name="profile_posts")
    op.drop_index("ix_profile_posts_source_event_id", table_name="profile_posts")
    op.drop_index("ix_profile_posts_platform_post_id", table_name="profile_posts")
    op.drop_index("ix_profile_posts_profile_external_id", table_name="profile_posts")
    op.drop_table("profile_posts")
