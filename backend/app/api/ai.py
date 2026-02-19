"""Endpoints de inteligencia artificial (OpenAI)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.campaign import Campaign
from app.models.ad_creative import AdCreative
from app.models.campaign_metrics import CampaignMetric
from app.schemas.schemas import (
    AdCreativeResponse,
    AnalyzePerformanceRequest,
    AnalyzePerformanceResponse,
    GenerateVariationsRequest,
    GenerateVariationsResponse,
    SuggestTargetingRequest,
    SuggestTargetingResponse,
)
from app.services import ai_service
from app.utils.logger import logger

router = APIRouter()


@router.post("/generate-variations", response_model=GenerateVariationsResponse)
async def generate_variations(
    data: GenerateVariationsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GenerateVariationsResponse:
    """Gera variacoes de copy para um criativo usando AI."""
    # Buscar campanha e criativo original
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.ad_creatives))
        .where(
            Campaign.id == data.campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    result = await db.execute(
        select(AdCreative).where(
            AdCreative.id == data.creative_id,
            AdCreative.campaign_id == data.campaign_id,
        )
    )
    creative = result.scalar_one_or_none()
    if not creative:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criativo nao encontrado")

    # Extrair descricao do produto do targeting
    product_description = ""
    target_audience = ""
    if campaign.targeting:
        product_description = campaign.targeting.get("product_description", "")
        interests = campaign.targeting.get("interests", [])
        target_audience = ", ".join(interests) if interests else ""

    # Gerar variacoes
    variations = await ai_service.generate_variations(
        headline=creative.headline,
        primary_text=creative.primary_text,
        description=creative.description or "",
        destination_url=creative.destination_url,
        call_to_action=creative.call_to_action,
        product_description=product_description,
        target_audience=target_audience,
        num_variations=data.num_variations,
    )

    # Salvar cada variacao como novo criativo
    saved_creatives = []
    for i, variation in enumerate(variations, start=1):
        new_creative = AdCreative(
            campaign_id=data.campaign_id,
            headline=variation.get("headline", creative.headline),
            primary_text=variation.get("primary_text", creative.primary_text),
            description=variation.get("description", creative.description),
            call_to_action=variation.get("call_to_action", creative.call_to_action),
            destination_url=creative.destination_url,
            image_url=creative.image_url,
            variant_label=f"ai_v{i}",
            ai_rationale=variation.get("rationale", ""),
        )
        db.add(new_creative)
        await db.flush()
        await db.refresh(new_creative)
        saved_creatives.append(AdCreativeResponse.model_validate(new_creative))

    logger.info(
        "Variacoes geradas: campanha=%s criativo=%s total=%d",
        data.campaign_id, data.creative_id, len(saved_creatives),
    )
    return GenerateVariationsResponse(variations=saved_creatives)


@router.post("/suggest-targeting", response_model=SuggestTargetingResponse)
async def suggest_targeting(
    data: SuggestTargetingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SuggestTargetingResponse:
    """Sugere targeting para uma campanha usando AI."""
    # Buscar campanha
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == data.campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    # Gerar sugestao
    suggestion = await ai_service.suggest_targeting(
        product_description=data.product_description,
        current_targeting=campaign.targeting,
    )

    rationale = suggestion.pop("rationale", "")

    # Salvar sugestao na campanha
    campaign.ai_suggestions = {"targeting": suggestion, "rationale": rationale}
    await db.flush()

    logger.info("Targeting sugerido para campanha: %s", data.campaign_id)
    return SuggestTargetingResponse(targeting=suggestion, rationale=rationale)


@router.post("/analyze-performance", response_model=AnalyzePerformanceResponse)
async def analyze_performance(
    data: AnalyzePerformanceRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnalyzePerformanceResponse:
    """Analisa performance de uma campanha usando AI."""
    # Buscar campanha
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == data.campaign_id,
            Campaign.user_id == current_user.id,
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campanha nao encontrada")

    # Buscar metricas dos ultimos N dias
    from datetime import date as date_type, timedelta
    end_date = date_type.today()
    start_date = end_date - timedelta(days=data.days)

    result = await db.execute(
        select(CampaignMetric)
        .where(
            CampaignMetric.campaign_id == data.campaign_id,
            CampaignMetric.date >= start_date,
            CampaignMetric.date <= end_date,
        )
        .order_by(CampaignMetric.date)
    )
    metrics = result.scalars().all()

    if not metrics:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sem metricas disponiveis para analise",
        )

    # Converter metricas para dict
    metrics_data = [
        {
            "date": str(m.date),
            "impressions": m.impressions,
            "clicks": m.clicks,
            "spend": str(m.spend),
            "conversions": m.conversions,
            "ctr": str(m.ctr) if m.ctr else None,
            "cpc": str(m.cpc) if m.cpc else None,
            "cpa": str(m.cpa) if m.cpa else None,
            "roas": str(m.roas) if m.roas else None,
        }
        for m in metrics
    ]

    # Analisar com AI
    analysis = await ai_service.analyze_performance(
        metrics_data=metrics_data,
        campaign_name=campaign.name,
        campaign_objective=campaign.objective,
        daily_budget=str(campaign.daily_budget),
    )

    logger.info("Performance analisada: campanha=%s score=%s", data.campaign_id, analysis.get("health_score"))
    return AnalyzePerformanceResponse(**analysis)
