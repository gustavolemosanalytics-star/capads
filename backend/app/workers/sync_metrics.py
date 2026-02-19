"""Task Celery para sincronizar metricas de campanhas com o Meta."""

import asyncio
import uuid
from datetime import date, timedelta
from decimal import Decimal

from app.workers.celery_app import celery_app
from app.utils.logger import celery_logger


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=120,
    name="app.workers.sync_metrics.sync_metrics_task",
)
def sync_metrics_task(self, campaign_id: str) -> dict:
    """Sincroniza metricas de uma campanha com o Meta."""
    celery_logger.info("Sincronizando metricas da campanha: %s", campaign_id)

    async def _sync() -> dict:
        from sqlalchemy import select
        from sqlalchemy.dialects.postgresql import insert

        from app.database import async_session_factory
        from app.models.campaign import Campaign
        from app.models.ad_account import AdAccount
        from app.models.campaign_metrics import CampaignMetric
        from app.services import meta_service
        from app.services.crypto import decrypt_token

        async with async_session_factory() as db:
            try:
                # Buscar campanha
                result = await db.execute(
                    select(Campaign).where(Campaign.id == uuid.UUID(campaign_id))
                )
                campaign = result.scalar_one_or_none()
                if not campaign or not campaign.platform_campaign_id:
                    return {"status": "skipped", "reason": "Campanha sem ID do Meta"}

                # Buscar conta de anuncios
                result = await db.execute(
                    select(AdAccount).where(AdAccount.id == campaign.ad_account_id)
                )
                ad_account = result.scalar_one()
                access_token = decrypt_token(ad_account.access_token_encrypted)

                # Buscar insights dos ultimos 30 dias
                end_date = date.today()
                start_date = end_date - timedelta(days=30)

                insights = await meta_service.get_campaign_insights(
                    access_token=access_token,
                    campaign_id=campaign.platform_campaign_id,
                    since=start_date.isoformat(),
                    until=end_date.isoformat(),
                )

                # Processar e upsert cada dia de metricas
                synced_count = 0
                for insight in insights:
                    insight_date = insight.get("date_start", "")
                    if not insight_date:
                        continue

                    impressions = int(insight.get("impressions", 0))
                    clicks = int(insight.get("clicks", 0))
                    spend = Decimal(insight.get("spend", "0"))

                    # Extrair conversoes das actions
                    conversions = 0
                    for action in insight.get("actions", []):
                        if action.get("action_type") in ("offsite_conversion", "purchase"):
                            conversions += int(action.get("value", 0))

                    # Calcular metricas derivadas
                    ctr = Decimal(str(impressions and (clicks / impressions * 100))) if impressions > 0 else None
                    cpc = spend / clicks if clicks > 0 else None
                    cpa = spend / conversions if conversions > 0 else None
                    roas = None  # Precisa de revenue que nao vem nos insights basicos

                    # Upsert usando ON CONFLICT
                    stmt = insert(CampaignMetric).values(
                        campaign_id=uuid.UUID(campaign_id),
                        date=insight_date,
                        impressions=impressions,
                        clicks=clicks,
                        spend=spend,
                        conversions=conversions,
                        ctr=ctr,
                        cpc=cpc,
                        cpa=cpa,
                        roas=roas,
                        raw_data=insight,
                    ).on_conflict_do_update(
                        constraint="uq_campaign_date",
                        set_={
                            "impressions": impressions,
                            "clicks": clicks,
                            "spend": spend,
                            "conversions": conversions,
                            "ctr": ctr,
                            "cpc": cpc,
                            "cpa": cpa,
                            "roas": roas,
                            "raw_data": insight,
                        },
                    )
                    await db.execute(stmt)
                    synced_count += 1

                await db.commit()
                celery_logger.info(
                    "Metricas sincronizadas: campanha=%s registros=%d",
                    campaign_id, synced_count,
                )

                return {
                    "status": "synced",
                    "campaign_id": campaign_id,
                    "records_synced": synced_count,
                }

            except Exception as e:
                celery_logger.error("Erro ao sincronizar metricas %s: %s", campaign_id, str(e))
                await db.rollback()
                raise

    try:
        return asyncio.run(_sync())
    except Exception as exc:
        celery_logger.error("Retry sync metricas %s: %s", campaign_id, str(exc))
        raise self.retry(exc=exc)


@celery_app.task(name="app.workers.sync_metrics.sync_all_metrics_task")
def sync_all_metrics_task() -> dict:
    """Sincroniza metricas de todas as campanhas ativas (executada pelo Celery Beat)."""
    celery_logger.info("Iniciando sync de metricas de todas as campanhas ativas")

    async def _sync_all() -> list[str]:
        from sqlalchemy import select

        from app.database import async_session_factory
        from app.models.campaign import Campaign

        async with async_session_factory() as db:
            result = await db.execute(
                select(Campaign.id).where(Campaign.status == "active")
            )
            campaign_ids = [str(row[0]) for row in result.all()]
            return campaign_ids

    campaign_ids = asyncio.run(_sync_all())

    # Enfileirar sync individual para cada campanha
    for cid in campaign_ids:
        sync_metrics_task.delay(cid)

    celery_logger.info("Sync enfileirado para %d campanhas ativas", len(campaign_ids))
    return {"status": "dispatched", "campaigns_count": len(campaign_ids)}
