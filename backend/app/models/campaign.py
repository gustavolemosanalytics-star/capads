"""Modelo de campanha de anuncios."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.user import Base


class Campaign(Base):
    """Tabela de campanhas de anuncios."""

    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    ad_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ad_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    # Objetivos: CONVERSIONS, TRAFFIC, AWARENESS, LEADS, ENGAGEMENT
    objective: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    # Status: draft → review → publishing → active → paused → completed → error
    status: Mapped[str] = mapped_column(
        String(30),
        default="draft",
        nullable=False,
    )
    daily_budget: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )
    lifetime_budget: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        default="BRL",
        nullable=False,
    )
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )
    # Targeting flexivel em JSONB
    targeting: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    # IDs retornados pelo Meta apos publicacao
    platform_campaign_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    platform_adset_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    # Payloads para debug
    request_payload: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    response_payload: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    # Sugestoes da AI
    ai_suggestions: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relacionamentos
    user: Mapped["User"] = relationship(
        "User",
        back_populates="campaigns",
    )
    ad_account: Mapped["AdAccount"] = relationship(
        "AdAccount",
        back_populates="campaigns",
    )
    ad_creatives: Mapped[list["AdCreative"]] = relationship(
        "AdCreative",
        back_populates="campaign",
        cascade="all, delete-orphan",
    )
    metrics: Mapped[list["CampaignMetric"]] = relationship(
        "CampaignMetric",
        back_populates="campaign",
        cascade="all, delete-orphan",
    )
