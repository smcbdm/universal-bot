"""Add scheduled execution time to jobs."""
from alembic import op
import sqlalchemy as sa

revision = "0009_job_schedule"
down_revision = "0008_interaction_actions"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("jobs", sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_jobs_scheduled_for", "jobs", ["scheduled_for"])

def downgrade():
    op.drop_index("ix_jobs_scheduled_for", table_name="jobs")
    op.drop_column("jobs", "scheduled_for")
