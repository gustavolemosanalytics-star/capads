"""Modelo de criativo de anuncio."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.user import Base


class AdCreative(Base):
    """Tabela de criativos vinculados a uma campanha."""

    __tablename__ = "ad_creatives"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )
    headline: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    primary_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    call_to_action: Mapped[str] = mapped_column(
        String(50),
        default="LEARN_MORE",
        nullable=False,
    )
    destination_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )
    image_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )
    image_hash: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    # Identificador da variante: "original", "ai_v1", "ai_v2"...
    variant_label: Mapped[str] = mapped_column(
        String(50),
        default="original",
        nullable=False,
    )
    # Explicacao da AI para a variante gerada
    ai_rationale: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    # IDs retornados pelo Meta
    platform_ad_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    platform_creative_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    # Status: draft → approved → active → paused
    status: Mapped[str] = mapped_column(
        String(30),
        default="draft",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relacionamento
    campaign: Mapped["Campaign"] = relationship(
        "Campaign",
        back_populates="ad_creatives",
    )
