"""Append-only authorization source reassessments and reviewer decisions."""
from alembic import op
import sqlalchemy as sa

revision = "0012_source_reassessment"
down_revision = "0011_camera_registry"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("source_reassessments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sighting_id", sa.Integer(), sa.ForeignKey("government_sightings.id"), nullable=False),
        sa.Column("vehicle_id", sa.Integer(), sa.ForeignKey("vehicles.id"), nullable=False),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id")),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("vims_sources.id"), nullable=False),
        sa.Column("basis_digest", sa.String(64), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.UniqueConstraint("sighting_id", "basis_digest"))
    op.create_table("source_reassessment_reviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reassessment_id", sa.Integer(), sa.ForeignKey("source_reassessments.id"), nullable=False, unique=True),
        sa.Column("vehicle_id", sa.Integer(), sa.ForeignKey("vehicles.id"), nullable=False),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id")),
        sa.Column("actor", sa.String(254), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decision", sa.String(40), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False))


def downgrade():
    op.drop_table("source_reassessment_reviews")
    op.drop_table("source_reassessments")
