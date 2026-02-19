"""Modelo de conta de anuncios conectada."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.user import Base


class AdAccount(Base):
    """Tabela de contas de anuncios vinculadas (Meta Ads)."""

    __tablename__ = "ad_accounts"

    __table_args__ = (
        UniqueConstraint(
            "user_id", "platform", "platform_account_id",
            name="uq_user_platform_account",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    platform: Mapped[str] = mapped_column(
        String(20),
        default="meta",
        nullable=False,
    )
    platform_account_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    account_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    access_token_encrypted: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    page_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    page_access_token_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relacionamentos
    user: Mapped["User"] = relationship(
        "User",
        back_populates="ad_accounts",
    )
    campaigns: Mapped[list["Campaign"]] = relationship(
        "Campaign",
        back_populates="ad_account",
        cascade="all, delete-orphan",
    )
