"""Add asset class for MTTR filtering.

Revision ID: b7c4a2d91e10
Revises: a5e7481b18f3
"""
from alembic import op
import sqlalchemy as sa

revision = "b7c4a2d91e10"
down_revision = "a5e7481b18f3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "asset",
        sa.Column("asset_class", sa.String(length=50), nullable=False, server_default="General"),
    )


def downgrade():
    op.drop_column("asset", "asset_class")
