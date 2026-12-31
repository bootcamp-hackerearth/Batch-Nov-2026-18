"""Add asset class and spare stock

Revision ID: 41e6ea004b92
Revises: a928ffe755a3
Create Date: 2026-12-31 11:27:02.650103

"""

from alembic import op
import sqlalchemy as sa


revision = '41e6ea004b92'
down_revision = 'a928ffe755a3'
branch_labels = None
depends_on = None

def upgrade():
    op.alter_column(
        'part_issue',
        'part_no',
        existing_type=sa.Text(),
        type_=sa.String(50),
        existing_nullable=False
    )

    op.create_foreign_key(
        'fk_part_issue_spare_stock',
        'part_issue',
        'spare_stock',
        ['part_no'],
        ['part_no']
    )


def downgrade():
    op.drop_constraint(
        'fk_part_issue_spare_stock',
        'part_issue',
        type_='foreignkey'
    )

    op.alter_column(
        'part_issue',
        'part_no',
        existing_type=sa.String(50),
        type_=sa.Text(),
        existing_nullable=False
    )