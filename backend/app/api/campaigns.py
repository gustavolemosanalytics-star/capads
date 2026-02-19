"""Endpoints de campanhas de anuncios."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ad_account import AdAccount
from app.models.campaign import Campaign
from app.schemas.schemas import (
    CampaignCreate,
    CampaignListResponse,
    CampaignResponse,
    CampaignUpdate,
    PublishResponse,
    TargetingUpdate,
)
from app.services.crypto import decrypt_token
from app.services import meta_service
from app.utils.logger import logger

router = APIRouter()


@router.post("/", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    data: CampaignCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Cria uma nova campanha em status draft."""
    # Verificar se a conta de anuncios pertence ao usuario
    result = await db.execute(
        select(AdAccount).where(
            AdAccount.id == data.ad_account_id,
            AdAccount.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta de anuncios nao encontrada")

    campaign = Campaign(
        user_id=current_user.id,
        ad_account_id=data.ad_account_id,
        name=data.name,
        objective=data.objective,
        daily_budget=data.daily_budget,
        lifetime_budget=data.lifetime_budget,
        currency=data.currency,
        start_date=data.start_date,
        end_date=data.end_date,
        targeting=data.targeting,
        status="draft",
    )
    db.add(campaign)
    await db.flush()
    await db.refresh(campaign)

    logger.info("Campanha criada: %s (user=%s)", campaign.name, current_user.email)
    return CampaignResponse.model_validate(campaign)


@router.get("/", response_model=CampaignListResponse)
async def list_campaigns(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    campaign_status: str | None = Query(None, alias="status"),
    platform: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
) -> CampaignListResponse:
    """Lista campanhas do usuario com filtros e paginacao."""
    query = select(Campaign).where(Campaign.user_id == current_user.id)

    if campaign_status:
        query = query.where(Campaign.status == campaign_status)

    # Contagem total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Paginacao
    query = query.order_by(Campaign.created_at.desc())
    query = query.offset((page - 1) * size).limit(size)

    result = await db.execute(query)
    campaigns = result.scalars().all()

    return CampaignListResponse(
        items=[CampaignResponse.model_validate(c) for c in campaigns],
        total=total,
    )


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Retorna detalhes de uma campanha com criativos."""
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.ad_creatives))
        .where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    return CampaignResponse.model_validate(campaign)


@router.patch("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: uuid.UUID,
    data: CampaignUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Atualiza dados de uma campanha."""
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    if campaign.status not in ("draft", "paused"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas campanhas em draft ou pausadas podem ser editadas",
        )

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)

    await db.flush()
    await db.refresh(campaign)

    logger.info("Campanha atualizada: %s", campaign.name)
    return CampaignResponse.model_validate(campaign)


@router.patch("/{campaign_id}/targeting", response_model=CampaignResponse)
async def update_targeting(
    campaign_id: uuid.UUID,
    data: TargetingUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Atualiza o targeting de uma campanha."""
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    campaign.targeting = data.targeting
    await db.flush()
    await db.refresh(campaign)

    logger.info("Targeting atualizado: campanha=%s", campaign.name)
    return CampaignResponse.model_validate(campaign)


@router.post("/{campaign_id}/publish", response_model=PublishResponse)
async def publish_campaign(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PublishResponse:
    """Enfileira a publicacao de uma campanha no Meta via Celery."""
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.ad_creatives))
        .where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    if campaign.status not in ("draft", "error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Campanha em status '{campaign.status}' nao pode ser publicada",
        )

    if not campaign.ad_creatives:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A campanha precisa de pelo menos um criativo para ser publicada",
        )

    # Atualizar status para publishing
    campaign.status = "publishing"
    await db.flush()

    # Enfileirar task no Celery
    from app.workers.publish_campaign import publish_campaign_task
    publish_campaign_task.delay(str(campaign_id))

    logger.info("Publicacao enfileirada: campanha=%s", campaign.name)
    return PublishResponse(
        campaign_id=campaign_id,
        status="publishing",
        message="Campanha sendo publicada no Meta Ads",
    )


@router.post("/{campaign_id}/pause", response_model=CampaignResponse)
async def pause_campaign(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Pausa uma campanha ativa no Meta."""
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    if campaign.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas campanhas ativas podem ser pausadas",
        )

    if campaign.platform_campaign_id:
        # Buscar token da conta de anuncios
        result = await db.execute(
            select(AdAccount).where(AdAccount.id == campaign.ad_account_id)
        )
        ad_account = result.scalar_one()
        access_token = decrypt_token(ad_account.access_token_encrypted)

        await meta_service.pause_campaign(access_token, campaign.platform_campaign_id)

    campaign.status = "paused"
    await db.flush()
    await db.refresh(campaign)

    logger.info("Campanha pausada: %s", campaign.name)
    return CampaignResponse.model_validate(campaign)


@router.post("/{campaign_id}/resume", response_model=CampaignResponse)
async def resume_campaign(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignResponse:
    """Reativa uma campanha pausada no Meta."""
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    if campaign.status != "paused":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas campanhas pausadas podem ser reativadas",
        )

    if campaign.platform_campaign_id:
        result = await db.execute(
            select(AdAccount).where(AdAccount.id == campaign.ad_account_id)
        )
        ad_account = result.scalar_one()
        access_token = decrypt_token(ad_account.access_token_encrypted)

        await meta_service.resume_campaign(access_token, campaign.platform_campaign_id)

    campaign.status = "active"
    await db.flush()
    await db.refresh(campaign)

    logger.info("Campanha reativada: %s", campaign.name)
    return CampaignResponse.model_validate(campaign)


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_campaign(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Soft delete de uma campanha (muda status para deleted)."""
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    campaign.status = "deleted"
    logger.info("Campanha deletada (soft): %s", campaign.name)
