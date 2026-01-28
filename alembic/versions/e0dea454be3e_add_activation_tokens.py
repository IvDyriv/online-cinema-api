from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = 'e0dea454be3e'
down_revision: Union[str, Sequence[str], None] = '7b144c0a7dd6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "activation_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("token", sa.String(length=255), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_activation_tokens_token", "activation_tokens", ["token"], unique=True)
    op.create_index("ix_activation_tokens_user_id", "activation_tokens", ["user_id"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_activation_tokens_user_id", table_name="activation_tokens")
    op.drop_index("ix_activation_tokens_token", table_name="activation_tokens")
    op.drop_table("activation_tokens")
