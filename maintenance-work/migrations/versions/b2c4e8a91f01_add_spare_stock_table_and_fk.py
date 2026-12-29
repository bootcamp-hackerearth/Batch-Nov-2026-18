"""add spare_stock table and part_issue foreign key

Revision ID: b2c4e8a91f01
Revises: 076d3a73cc0e
Create Date: 2026-12-29 10:20:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b2c4e8a91f01'
down_revision = '076d3a73cc0e'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'spare_stock',
        sa.Column('part_no', sa.String(length=50), nullable=False),
        sa.Column('stock_qty', sa.Integer(), nullable=False),
        sa.Column('unit_cost', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.CheckConstraint('stock_qty >= 0', name='chk_spare_stock_qty'),
        sa.CheckConstraint('unit_cost >= 0', name='chk_spare_stock_cost'),
        sa.PrimaryKeyConstraint('part_no'),
        sa.UniqueConstraint('part_no', 'unit_cost', name='uq_spare_stock_part_cost'),
    )
    with op.batch_alter_table('part_issue', schema=None) as batch_op:
        batch_op.alter_column(
            'part_no',
            existing_type=sa.String(length=64),
            type_=sa.String(length=50),
            existing_nullable=False,
        )
        batch_op.create_index(batch_op.f('ix_part_issue_part_no'), ['part_no'], unique=False)
        batch_op.create_foreign_key(
            'fk_part_stock',
            'spare_stock',
            ['part_no'],
            ['part_no'],
            ondelete='RESTRICT',
        )
        batch_op.create_foreign_key(
            'fk_part_stock_cost',
            'spare_stock',
            ['part_no', 'unit_cost'],
            ['part_no', 'unit_cost'],
            ondelete='RESTRICT',
        )


def downgrade():
    with op.batch_alter_table('part_issue', schema=None) as batch_op:
        batch_op.drop_constraint('fk_part_stock_cost', type_='foreignkey')
        batch_op.drop_constraint('fk_part_stock', type_='foreignkey')
        batch_op.drop_index(batch_op.f('ix_part_issue_part_no'))
        batch_op.alter_column(
            'part_no',
            existing_type=sa.String(length=50),
            type_=sa.String(length=64),
            existing_nullable=False,
        )
    op.drop_table('spare_stock')
