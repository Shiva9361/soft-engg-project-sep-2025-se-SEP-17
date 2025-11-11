"""Initial database schema

Revision ID: 009ae44d15db
Revises: 
Create Date: 2025-11-09 13:31:06.823059

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '009ae44d15db'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: create core users table and index."""
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
        sa.Column('username', sa.VARCHAR(), nullable=False),
        sa.Column('email', sa.VARCHAR(), nullable=False),
        sa.Column('hashed_password', sa.VARCHAR(), nullable=False),
        sa.Column('role', postgresql.ENUM('CUSTOMER', 'EMPLOYEE', 'BRANCH_OFFICER', 'ADMIN', name='userrole'), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(), nullable=False),
        sa.Column('last_login', postgresql.TIMESTAMP(), nullable=True),
        sa.PrimaryKeyConstraint('id', name=op.f('users_pkey')),
        sa.UniqueConstraint('email', name=op.f('users_email_key'))
    )
    # Unique index on username
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)


def downgrade() -> None:
    """Downgrade schema: drop index and users table."""
    # Drop index if it exists (PostgreSQL supports IF EXISTS)
    op.execute("DROP INDEX IF EXISTS ix_users_username")
    op.drop_table('users')
