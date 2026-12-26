"""Adds the supervisor_notification table.

Revision ID: c1a2b3d4e5f6
Revises: a5e7481b18f3
Create Date: 2026-12-14 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = 'c1a2b3d4e5f6'
down_revision = 'a5e7481b18f3'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'supervisor_notification',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('breakdown_id', sa.String(length=36), nullable=False),
        sa.Column('work_order_id', sa.String(length=36), nullable=False),
        sa.Column('notification_type', sa.String(length=50), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.UniqueConstraint('breakdown_id', 'notification_type', name='uq_supervisor_notification_breakdown_type')
    )


def downgrade():
    op.drop_table('supervisor_notification')
