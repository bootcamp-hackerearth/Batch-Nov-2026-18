"""Add part issue check constraints

Revision ID: 3e618c3cec2a
Revises: dbe65575c14a
Create Date: 2026-12-31 11:38:14.829432

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3e618c3cec2a'
down_revision = 'dbe65575c14a'
branch_labels = None
depends_on = None

def upgrade():
    op.create_check_constraint(
        'check_part_qty',
        'part_issue',
        'qty >= 1'
    )

    op.create_check_constraint(
        'check_part_unit_cost',
        'part_issue',
        'unit_cost >= 0'
    )


def downgrade():
    op.drop_constraint(
        'check_part_unit_cost',
        'part_issue',
        type_='check'
    )

    op.drop_constraint(
        'check_part_qty',
        'part_issue',
        type_='check'
    )