"""add pdf_path to report_runs

Revision ID: 37d8f4d8293c
Revises: efe1c018c73e
Create Date: 2026-12-10 14:30:58.606287

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '37d8f4d8293c'
down_revision: Union[str, Sequence[str], None] = 'efe1c018c73e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('report_runs', sa.Column('pdf_path', sa.String(length=300), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('report_runs', 'pdf_path')
