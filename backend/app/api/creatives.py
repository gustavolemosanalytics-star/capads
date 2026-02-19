"""Endpoints de criativos de anuncios."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.campaign import Campaign
from app.models.ad_creative import AdCreative
from app.schemas.schemas import (
    AdCreativeCreate,
    AdCreativeResponse,
    AdCreativeUpdate,
)
from app.utils.logger import logger

router = APIRouter()


@router.post("/{campaign_id}/creatives", response_model=AdCreativeResponse, status_code=status.HTTP_201_CREATED)
async def create_creative(
    campaign_id: uuid.UUID,
    data: AdCreativeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AdCreativeResponse:
    """Cria um novo criativo para uma campanha."""
    # Verificar se a campanha pertence ao usuario
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    creative = AdCreative(
        campaign_id=campaign_id,
        headline=data.headline,
        primary_text=data.primary_text,
        description=data.description,
        call_to_action=data.call_to_action,
        destination_url=data.destination_url,
        image_url=data.image_url,
        variant_label=data.variant_label,
        ai_rationale=data.ai_rationale,
    )
    db.add(creative)
    await db.flush()
    await db.refresh(creative)

    logger.info("Criativo criado: campanha=%s headline=%s", campaign_id, creative.headline)
    return AdCreativeResponse.model_validate(creative)


@router.get("/{campaign_id}/creatives", response_model=list[AdCreativeResponse])
async def list_creatives(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AdCreativeResponse]:
    """Lista todos os criativos de uma campanha."""
    # Verificar propriedade
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    result = await db.execute(
        select(AdCreative)
        .where(AdCreative.campaign_id == campaign_id)
        .order_by(AdCreative.created_at.desc())
    )
    creatives = result.scalars().all()
    return [AdCreativeResponse.model_validate(c) for c in creatives]


@router.patch("/creatives/{creative_id}", response_model=AdCreativeResponse)
async def update_creative(
    creative_id: uuid.UUID,
    data: AdCreativeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AdCreativeResponse:
    """Atualiza um criativo."""
    result = await db.execute(
        select(AdCreative)
        .join(Campaign, Campaign.id == AdCreative.campaign_id)
        .where(
            AdCreative.id == creative_id,
            Campaign.user_id == current_user.id,
        )
    )
    creative = result.scalar_one_or_none()
    if not creative:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criativo nao encontrado")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(creative, field, value)

    await db.flush()
    await db.refresh(creative)

    logger.info("Criativo atualizado: %s", creative_id)
    return AdCreativeResponse.model_validate(creative)


@router.patch("/creatives/{creative_id}/approve", response_model=AdCreativeResponse)
async def approve_creative(
    creative_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AdCreativeResponse:
    """Marca um criativo como aprovado."""
    result = await db.execute(
        select(AdCreative)
        .join(Campaign, Campaign.id == AdCreative.campaign_id)
        .where(
            AdCreative.id == creative_id,
            Campaign.user_id == current_user.id,
        )
    )
    creative = result.scalar_one_or_none()
    if not creative:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criativo nao encontrado")

    creative.status = "approved"
    await db.flush()
    await db.refresh(creative)

    logger.info("Criativo aprovado: %s", creative_id)
    return AdCreativeResponse.model_validate(creative)


@router.delete("/creatives/{creative_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_creative(
    creative_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove um criativo."""
    result = await db.execute(
        select(AdCreative)
        .join(Campaign, Campaign.id == AdCreative.campaign_id)
        .where(
            AdCreative.id == creative_id,
            Campaign.user_id == current_user.id,
        )
    )
    creative = result.scalar_one_or_none()
    if not creative:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criativo nao encontrado")

    await db.delete(creative)
    logger.info("Criativo removido: %s", creative_id)
