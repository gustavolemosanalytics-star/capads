"""Modelo de metricas de campanha."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.user import Base


class CampaignMetric(Base):
    """Tabela de metricas diarias por campanha."""

    __tablename__ = "campaign_metrics"

    __table_args__ = (
        UniqueConstraint(
            "campaign_id", "date",
            name="uq_campaign_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )
    campaign_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )
    date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    impressions: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    clicks: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    spend: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=0,
        nullable=False,
    )
    conversions: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    ctr: Mapped[Decimal | None] = mapped_column(
        Numeric(8, 4),
        nullable=True,
    )
    cpc: Mapped[Decimal | None] = mapped_column(
        Numeric(8, 2),
        nullable=True,
    )
    cpa: Mapped[Decimal | None] = mapped_column(
        Numeric(8, 2),
        nullable=True,
    )
    roas: Mapped[Decimal | None] = mapped_column(
        Numeric(8, 2),
        nullable=True,
    )
    # Dados brutos do Meta para referencia
    raw_data: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relacionamento
    campaign: Mapped["Campaign"] = relationship(
        "Campaign",
        back_populates="metrics",
    )
