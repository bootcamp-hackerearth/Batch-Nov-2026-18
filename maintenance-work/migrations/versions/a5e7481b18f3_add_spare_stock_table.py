"""Adds the spare_stock table.

Creates the table used to track available spare parts
and their quantities.

Revision ID: a5e7481b18f3
Revises: 5c36debb1cec
Create Date: 2026-12-13 16:30:26.768668

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'a5e7481b18f3'
down_revision = '5c36debb1cec'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'spare_stock',
        sa.Column('part_no', sa.String(length=50), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.CheckConstraint('quantity >= 0'),
        sa.PrimaryKeyConstraint('part_no')
    )

    # ### end Alembic commands ###


def downgrade():
    op.drop_table('spare_stock')
    # ### end Alembic commands ###
