"""add action_taken to work_order

Revision ID: a1b2c3d4e5f6
Revises: 6d4d6b33dbac
Create Date: 2026-12-24 08:58:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f6'
down_revision = '6d4d6b33dbac'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('work_order', sa.Column('action_taken', sa.Text(), nullable=True))


def downgrade():
    op.drop_column('work_order', 'action_taken')
