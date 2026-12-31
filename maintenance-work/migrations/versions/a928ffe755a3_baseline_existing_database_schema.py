"""Baseline existing database schema

Revision ID: a928ffe755a3
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = 'a928ffe755a3'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        'asset',
        sa.Column('asset_id', sa.String(50), primary_key=True),
        sa.Column('zone', sa.String(50), nullable=False),
        sa.Column('criticality', sa.String(1), nullable=False),
        sa.Column('energy_types', sa.JSON(), nullable=False),
        sa.Column('cause_codes', sa.JSON(), nullable=False),
        sa.CheckConstraint(
            "criticality IN ('A','B','C')",
            name='check_asset_criticality'
        )
    )

    op.create_table(
        'technician',
        sa.Column('tech_id', sa.String(50), primary_key=True),
        sa.Column('skills', sa.JSON(), nullable=False),
        sa.Column('zone', sa.String(50), nullable=False),
        sa.Column('shift', sa.String(1), nullable=False),
        sa.Column('on_call', sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "shift IN ('A','B','C')",
            name='check_technician_shift'
        )
    )

    op.create_table(
        'breakdown_request',
        sa.Column('request_id', sa.String(36), primary_key=True),
        sa.Column(
            'asset_id',
            sa.String(50),
            sa.ForeignKey('asset.asset_id'),
            nullable=False
        ),
        sa.Column('reported_by', sa.String(100), nullable=False),
        sa.Column('symptom', sa.String(500), nullable=False),
        sa.Column('safety_impact', sa.String(20), nullable=False),
        sa.Column('production_impact', sa.String(20), nullable=False),
        sa.Column('priority', sa.String(2), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),

        sa.CheckConstraint(
            "safety_impact IN ('none','minor','major')",
            name='check_safety_impact'
        ),
        sa.CheckConstraint(
            "production_impact IN ('none','partial','line_down')",
            name='check_production_impact'
        ),
        sa.CheckConstraint(
            "priority IN ('P1','P2','P3','P4')",
            name='check_breakdown_priority'
        )
    )

    op.create_table(
        'work_order',
        sa.Column('wo_id', sa.String(36), primary_key=True),
        sa.Column(
            'request_id',
            sa.String(36),
            sa.ForeignKey('breakdown_request.request_id'),
            nullable=False
        ),
        sa.Column(
            'asset_id',
            sa.String(50),
            sa.ForeignKey('asset.asset_id'),
            nullable=False
        ),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('skill_required', sa.String(100), nullable=False),
        sa.Column('technician_id', sa.String(50), nullable=True),
        sa.Column('lock_out_confirmed', sa.Boolean(), nullable=False),
        sa.Column('lock_number', sa.String(50), nullable=True),
        sa.Column('action_taken', sa.Text(), nullable=True),
        sa.Column('due_by', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('closed_at', sa.DateTime(timezone=True), nullable=True),

        sa.CheckConstraint(
            "status IN ('new','assigned','in_progress',"
            "'waiting_parts','completed','closed')",
            name='check_work_order_status'
        )
    )

    op.create_table(
        'repair_record',
        sa.Column(
            'wo_id',
            sa.String(36),
            sa.ForeignKey('work_order.wo_id'),
            primary_key=True
        ),
        sa.Column('cause_code', sa.String(100), nullable=False),
        sa.Column('action_taken', sa.Text(), nullable=False),
        sa.Column('downtime_min', sa.Integer(), nullable=False),
        sa.Column('root_cause_text', sa.Text(), nullable=True),
        sa.Column('closed_by', sa.String(100), nullable=False),

        sa.CheckConstraint(
            'downtime_min >= 0',
            name='check_repair_downtime'
        )
    )

    op.create_table(
        'part_issue',
        sa.Column(
            'id',
            sa.BigInteger(),
            primary_key=True,
            autoincrement=True
        ),
        sa.Column(
            'wo_id',
            sa.String(36),
            sa.ForeignKey('work_order.wo_id'),
            nullable=False
        ),
        sa.Column('part_no', sa.Text(), nullable=False),
        sa.Column('qty', sa.Integer(), nullable=False),
        sa.Column('unit_cost', sa.Numeric(12, 2), nullable=False)
    )


def downgrade():
    op.drop_table('part_issue')
    op.drop_table('repair_record')
    op.drop_table('work_order')
    op.drop_table('breakdown_request')
    op.drop_table('technician')
    op.drop_table('asset')