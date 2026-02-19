"""Migration inicial — cria todas as tabelas do AdsPilot.

Revision ID: 001_initial
Revises:
Create Date: 2026-02-19
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# Identificadores da revision
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Cria todas as tabelas."""

    # Tabela users
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False, default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # Tabela ad_accounts
    op.create_table(
        "ad_accounts",
        sa.Column("id", sa.UUID(), nullable=False, default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("platform", sa.String(20), nullable=False, server_default=sa.text("'meta'")),
        sa.Column("platform_account_id", sa.String(100), nullable=False),
        sa.Column("account_name", sa.String(255), nullable=False),
        sa.Column("access_token_encrypted", sa.Text(), nullable=False),
        sa.Column("page_id", sa.String(100), nullable=True),
        sa.Column("page_access_token_encrypted", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "platform", "platform_account_id", name="uq_user_platform_account"),
    )

    # Tabela campaigns
    op.create_table(
        "campaigns",
        sa.Column("id", sa.UUID(), nullable=False, default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("ad_account_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("objective", sa.String(50), nullable=False),
        sa.Column("status", sa.String(30), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("daily_budget", sa.Numeric(12, 2), nullable=False),
        sa.Column("lifetime_budget", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(3), nullable=False, server_default=sa.text("'BRL'")),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("targeting", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("platform_campaign_id", sa.String(100), nullable=True),
        sa.Column("platform_adset_id", sa.String(100), nullable=True),
        sa.Column("request_payload", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("response_payload", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("ai_suggestions", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["ad_account_id"], ["ad_accounts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    # Tabela ad_creatives
    op.create_table(
        "ad_creatives",
        sa.Column("id", sa.UUID(), nullable=False, default=sa.text("gen_random_uuid()")),
        sa.Column("campaign_id", sa.UUID(), nullable=False),
        sa.Column("headline", sa.String(255), nullable=False),
        sa.Column("primary_text", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("call_to_action", sa.String(50), nullable=False, server_default=sa.text("'LEARN_MORE'")),
        sa.Column("destination_url", sa.String(2048), nullable=False),
        sa.Column("image_url", sa.String(2048), nullable=True),
        sa.Column("image_hash", sa.String(100), nullable=True),
        sa.Column("variant_label", sa.String(50), nullable=False, server_default=sa.text("'original'")),
        sa.Column("ai_rationale", sa.Text(), nullable=True),
        sa.Column("platform_ad_id", sa.String(100), nullable=True),
        sa.Column("platform_creative_id", sa.String(100), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaigns.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    # Tabela campaign_metrics
    op.create_table(
        "campaign_metrics",
        sa.Column("id", sa.BigInteger(), nullable=False, autoincrement=True),
        sa.Column("campaign_id", sa.UUID(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("impressions", sa.BigInteger(), nullable=False, server_default=sa.text("0")),
        sa.Column("clicks", sa.BigInteger(), nullable=False, server_default=sa.text("0")),
        sa.Column("spend", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("conversions", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("ctr", sa.Numeric(8, 4), nullable=True),
        sa.Column("cpc", sa.Numeric(8, 2), nullable=True),
        sa.Column("cpa", sa.Numeric(8, 2), nullable=True),
        sa.Column("roas", sa.Numeric(8, 2), nullable=True),
        sa.Column("raw_data", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("synced_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaigns.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "date", name="uq_campaign_date"),
    )


def downgrade() -> None:
    """Remove todas as tabelas."""
    op.drop_table("campaign_metrics")
    op.drop_table("ad_creatives")
    op.drop_table("campaigns")
    op.drop_table("ad_accounts")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
