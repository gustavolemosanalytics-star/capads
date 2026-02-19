"""Endpoints de metricas de campanhas."""

import uuid
from datetime import date as date_type, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.campaign import Campaign
from app.models.campaign_metrics import CampaignMetric
from app.schemas.schemas import (
    MetricsListResponse,
    MetricsResponse,
    MetricsSummaryResponse,
)
from app.utils.logger import logger

router = APIRouter()


@router.get("/{campaign_id}/metrics", response_model=MetricsListResponse)
async def get_campaign_metrics(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    date_from: date_type | None = Query(None),
    date_to: date_type | None = Query(None),
) -> MetricsListResponse:
    """Consulta metricas de uma campanha em um periodo."""
    # Verificar propriedade
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    # Definir periodo padrao (ultimos 30 dias)
    if not date_to:
        date_to = date_type.today()
    if not date_from:
        date_from = date_to - timedelta(days=30)

    result = await db.execute(
        select(CampaignMetric)
        .where(
            CampaignMetric.campaign_id == campaign_id,
            CampaignMetric.date >= date_from,
            CampaignMetric.date <= date_to,
        )
        .order_by(CampaignMetric.date)
    )
    metrics = result.scalars().all()

    return MetricsListResponse(
        items=[MetricsResponse.model_validate(m) for m in metrics]
    )


@router.get("/{campaign_id}/metrics/summary", response_model=MetricsSummaryResponse)
async def get_metrics_summary(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MetricsSummaryResponse:
    """Retorna resumo agregado de metricas de uma campanha."""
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
        select(
            func.coalesce(func.sum(CampaignMetric.impressions), 0).label("total_impressions"),
            func.coalesce(func.sum(CampaignMetric.clicks), 0).label("total_clicks"),
            func.coalesce(func.sum(CampaignMetric.spend), 0).label("total_spend"),
            func.coalesce(func.sum(CampaignMetric.conversions), 0).label("total_conversions"),
            func.avg(CampaignMetric.ctr).label("avg_ctr"),
            func.avg(CampaignMetric.cpc).label("avg_cpc"),
            func.avg(CampaignMetric.cpa).label("avg_cpa"),
            func.avg(CampaignMetric.roas).label("avg_roas"),
        ).where(CampaignMetric.campaign_id == campaign_id)
    )
    row = result.one()

    return MetricsSummaryResponse(
        total_impressions=row.total_impressions or 0,
        total_clicks=row.total_clicks or 0,
        total_spend=row.total_spend or Decimal("0"),
        total_conversions=row.total_conversions or 0,
        avg_ctr=row.avg_ctr,
        avg_cpc=row.avg_cpc,
        avg_cpa=row.avg_cpa,
        avg_roas=row.avg_roas,
    )


@router.post("/{campaign_id}/metrics/sync")
async def sync_metrics(
    campaign_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Forca sincronizacao de metricas de uma campanha com o Meta."""
    # Verificar propriedade
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    if not campaign.platform_campaign_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campanha ainda nao foi publicada no Meta",
        )

    # Enfileirar task de sync
    from app.workers.sync_metrics import sync_metrics_task
    sync_metrics_task.delay(str(campaign_id))

    logger.info("Sync de metricas enfileirado: campanha=%s", campaign_id)
    return {"message": "Sincronizacao de metricas enfileirada", "campaign_id": str(campaign_id)}
