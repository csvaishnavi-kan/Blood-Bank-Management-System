"""Add stock transactions table

Revision ID: 714137f701e1
Revises: 15e1acc1d14e
Create Date: 2026-12-03 10:13:41.175950
"""

from alembic import op
import sqlalchemy as sa


revision = '714137f701e1'
down_revision = '15e1acc1d14e'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'stock_transactions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column(
            'blood_bag_id',
            sa.Integer(),
            sa.ForeignKey('blood_bags.id'),
            nullable=False
        ),
        sa.Column('barcode', sa.String(length=100), nullable=False),
        sa.Column('blood_group', sa.String(length=5), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('transaction_type', sa.String(length=30), nullable=False),
        sa.Column('reason', sa.String(length=255), nullable=False),
        sa.Column('recipient_name', sa.String(length=150), nullable=True),
        sa.Column('health_condition', sa.String(length=255), nullable=True),
        sa.Column('performed_by', sa.String(length=150), nullable=False),
        sa.Column(
            'transaction_date',
            sa.DateTime(),
            nullable=False
        )
    )


def downgrade():
    op.drop_table('stock_transactions')