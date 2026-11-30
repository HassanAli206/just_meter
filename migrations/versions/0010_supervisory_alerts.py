"""Durable, department-scoped supervisory alert outbox."""
from alembic import op
import sqlalchemy as sa

revision = "0010_supervisory_alerts"
down_revision = "0009_vehicle_verification"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("supervisory_alerts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("risk_tasks.id"), nullable=False, unique=True),
        sa.Column("sighting_id", sa.Integer(), sa.ForeignKey("government_sightings.id"), nullable=False),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id"), nullable=False),
        sa.Column("recipient_user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("recipient_email", sa.String(254)),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("lease_until", sa.DateTime(timezone=True)),
        sa.Column("claim_token", sa.String(64)),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.Column("acknowledged_by", sa.String(254)),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True)),
        sa.Column("superseded_at", sa.DateTime(timezone=True)),
        sa.Column("last_error", sa.Text(), nullable=False),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.CheckConstraint("attempts >= 0", name="alert_attempts_nonnegative"),
    )
    for name in ("sighting_id", "department_id", "status"):
        op.create_index(f"ix_supervisory_alerts_{name}", "supervisory_alerts", [name])


def downgrade():
    op.drop_table("supervisory_alerts")
