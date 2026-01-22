"""create user_groups table

Revision ID: aecbda28803a
Revises: 
Create Date: 2026-01-21 20:57:53.930258

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aecbda28803a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_groups",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "name",
            sa.Enum(
                "user",
                "moderator",
                "admin",
                name="user_group_enum",
            ),
            nullable=False,
            unique=True,
        ),
    )

    op.execute(
        """
        INSERT INTO user_groups (name)
        VALUES
            ('user'),
            ('moderator'),
            ('admin')
        """
    )



def downgrade() -> None:
    op.drop_table("user_groups")
    op.execute("DROP TYPE IF EXISTS user_group_enum")
