"""Add auditable incident grouping for reviewed sightings."""
from alembic import op
import sqlalchemy as sa

revision = "0013_review_incidents"
down_revision = "0012_source_reassessment"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("review_incidents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reference", sa.String(80), nullable=False, unique=True),
        sa.Column("vehicle_id", sa.Integer(), sa.ForeignKey("vehicles.id"), nullable=False),
        sa.Column("department_id", sa.Integer(), sa.ForeignKey("departments.id")),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(254), nullable=False),
        sa.Column("decision_at", sa.DateTime(timezone=True)),
        sa.Column("decided_by", sa.String(254)),
        sa.Column("reason", sa.Text()),
        sa.Column("basis", sa.JSON(), nullable=False))
    op.create_index("ix_review_incidents_vehicle_id", "review_incidents", ["vehicle_id"])
    op.create_index("ix_review_incidents_department_id", "review_incidents", ["department_id"])
    op.create_index("ix_review_incidents_status", "review_incidents", ["status"])
    op.create_table("review_incident_sightings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("incident_id", sa.Integer(), sa.ForeignKey("review_incidents.id"), nullable=False),
        sa.Column("sighting_id", sa.Integer(), sa.ForeignKey("government_sightings.id"), nullable=False),
        sa.UniqueConstraint("incident_id", "sighting_id"),
        sa.UniqueConstraint("sighting_id"))
    op.create_index("ix_review_incident_sightings_incident_id", "review_incident_sightings", ["incident_id"])
    op.create_index("ix_review_incident_sightings_sighting_id", "review_incident_sightings", ["sighting_id"])
    op.create_table("review_incident_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("incident_id", sa.Integer(), sa.ForeignKey("review_incidents.id"), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actor", sa.String(254), nullable=False),
        sa.Column("action", sa.String(40), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False))
    op.create_index("ix_review_incident_events_incident_id", "review_incident_events", ["incident_id"])


def downgrade():
    op.drop_table("review_incident_events")
    op.drop_table("review_incident_sightings")
    op.drop_table("review_incidents")
