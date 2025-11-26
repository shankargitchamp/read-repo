"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2025-11-17 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'approvals',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('pr_number', sa.Integer, nullable=False),
        sa.Column('decision', sa.String(20), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now())
    )


def downgrade():
    op.drop_table('approvals')
