
"""Add urgency and created_at to blood requests

Revision ID: 173861402bad
Revises:
Create Date: 2026-11-27 01:57:53.648871
"""

from alembic import op
import sqlalchemy as sa


revision = '173861402bad'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.add_column(
            sa.Column(
                'urgency',
                sa.String(length=20),
                nullable=False,
                server_default='Normal'
            )
        )

        batch_op.add_column(
            sa.Column(
                'created_at',
                sa.DateTime(),
                nullable=False,
                server_default=sa.text('CURRENT_TIMESTAMP')
            )
        )

    # Remove database-level defaults after existing rows are populated.
    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.alter_column(
            'urgency',
            existing_type=sa.String(length=20),
            server_default=None
        )

        batch_op.alter_column(
            'created_at',
            existing_type=sa.DateTime(),
            server_default=None
        )


def downgrade():

    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.drop_column('created_at')
        batch_op.drop_column('urgency')
