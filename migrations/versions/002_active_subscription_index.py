"""Запрещает более одной активной подписки у пользователя."""

from alembic import op
import sqlalchemy as sa

revision = "002_active_subscription_index"
down_revision = "001_add_cancel_reason"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index(
        "uq_subscriptions_one_active_per_user",
        "subscriptions",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("sub_state = 'active'"),
    )


def downgrade():
    op.drop_index(
        "uq_subscriptions_one_active_per_user",
        table_name="subscriptions",
    )
