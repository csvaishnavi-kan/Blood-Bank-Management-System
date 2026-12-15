
"""Add rejection reason to donations

Revision ID: ea8dc56dd2f8
Revises: 714137f701e1
"""

from alembic import op
import sqlalchemy as sa


revision = 'ea8dc56dd2f8'
down_revision = '714137f701e1'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('donations', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('rejection_reason', sa.Text(), nullable=True)
        )


def downgrade():
    with op.batch_alter_table('donations', schema=None) as batch_op:
        batch_op.drop_column('rejection_reason')
