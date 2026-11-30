"""Registered camera admission and restart-safe video imports."""
from alembic import op
import sqlalchemy as sa

revision = "0011_camera_registry"
down_revision = "0010_supervisory_alerts"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("camera_registrations",
        sa.Column("camera_id", sa.String(100), primary_key=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("config", sa.JSON(), nullable=False))
    op.create_table("video_imports",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("contract", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("token", sa.String(64), nullable=False),
        sa.Column("lease_until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frames", sa.JSON(), nullable=False),
        sa.Column("result", sa.JSON(), nullable=False))


def downgrade():
    op.drop_table("video_imports")
    op.drop_table("camera_registrations")
