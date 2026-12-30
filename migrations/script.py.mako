"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""
from collections.abc import Sequence

import pgvector.sqlalchemy  # noqa: F401  - Day 12: lets a migration use the vector type
import sqlalchemy as sa
from alembic import op
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision: str = ${repr(up_revision)}
down_revision: str | None = ${repr(down_revision)}
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    """Apply this change to the database (alembic upgrade)."""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Undo this change (alembic downgrade -1)."""
    ${downgrades if downgrades else "pass"}
