"""Добавляет причину отмены подписки, сохраняя существующие строки."""

from alembic import op
import sqlalchemy as sa

revision = "001_add_cancel_reason"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "subscriptions",
        sa.Column("cancel_reason", sa.String(length=200), nullable=True),
    )
    op.execute(
        """
        UPDATE subscriptions
        SET cancel_reason = 'Причина не указана'
        WHERE sub_state = 'cancelled'
        """
    )
    op.create_check_constraint(
        "chk_cancel_reason_state",
        "subscriptions",
        "((sub_state = 'cancelled' AND length(btrim(cancel_reason)) > 0) "
        "OR (sub_state <> 'cancelled' AND cancel_reason IS NULL))",
    )


def downgrade():
    op.drop_constraint(
        "chk_cancel_reason_state",
        "subscriptions",
        type_="check",
    )
    op.drop_column("subscriptions", "cancel_reason")
