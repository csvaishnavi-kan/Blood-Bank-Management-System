
"""Add hospital name and medical reason

Revision ID: 15e1acc1d14e
Revises: 173861402bad
"""

from alembic import op
import sqlalchemy as sa


revision = '15e1acc1d14e'
down_revision = '173861402bad'
branch_labels = None
depends_on = None


def upgrade():

    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.add_column(
            sa.Column(
                'hospital_name',
                sa.String(length=150),
                nullable=False,
                server_default='Not provided'
            )
        )

        batch_op.add_column(
            sa.Column(
                'medical_reason',
                sa.Text(),
                nullable=False,
                server_default='Not provided'
            )
        )

    # Remove temporary database defaults.
    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.alter_column(
            'hospital_name',
            existing_type=sa.String(length=150),
            server_default=None
        )

        batch_op.alter_column(
            'medical_reason',
            existing_type=sa.Text(),
            server_default=None
        )


def downgrade():

    with op.batch_alter_table('blood_requests') as batch_op:

        batch_op.drop_column('medical_reason')
        batch_op.drop_column('hospital_name')
