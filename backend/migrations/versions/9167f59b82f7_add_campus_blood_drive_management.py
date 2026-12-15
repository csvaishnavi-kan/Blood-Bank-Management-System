
"""Add campus blood drive management

Revision ID: 9167f59b82f7
Revises: ea8dc56dd2f8
"""

from alembic import op
import sqlalchemy as sa


revision = '9167f59b82f7'
down_revision = 'ea8dc56dd2f8'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('donations', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('blood_drive_id', sa.Integer(), nullable=True)
        )

        batch_op.create_foreign_key(
            'fk_donations_blood_drive_id_blood_drives',
            'blood_drives',
            ['blood_drive_id'],
            ['id']
        )


def downgrade():
    with op.batch_alter_table('donations', schema=None) as batch_op:
        batch_op.drop_constraint(
            'fk_donations_blood_drive_id_blood_drives',
            type_='foreignkey'
        )

        batch_op.drop_column('blood_drive_id')
