"""Synchronize the current and legacy user-name columns.

Revision ID: 0002_user_name_compat
Revises: 0001_initial
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_user_name_compat"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _columns() -> dict[str, dict]:
    return {
        column["name"]: column
        for column in sa.inspect(op.get_bind()).get_columns("users")
    }


def upgrade() -> None:
    columns = _columns()
    for column_name in ("name", "full_name"):
        if column_name not in columns:
            op.add_column(
                "users",
                sa.Column(column_name, sa.String(length=150), nullable=True),
            )

    op.execute(
        sa.text(
            "UPDATE users "
            "SET name = COALESCE(NULLIF(name, ''), full_name), "
            "full_name = COALESCE(NULLIF(full_name, ''), name)"
        )
    )

    for column_name in ("name", "full_name"):
        column = _columns()[column_name]
        if column["nullable"]:
            op.alter_column(
                "users",
                column_name,
                existing_type=column["type"],
                nullable=False,
            )


def downgrade() -> None:
    for column_name in ("name", "full_name"):
        column = _columns()[column_name]
        if not column["nullable"]:
            op.alter_column(
                "users",
                column_name,
                existing_type=column["type"],
                nullable=True,
            )
