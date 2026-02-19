"""Task Celery para publicar campanha no Meta Ads."""

import asyncio
import uuid

from app.workers.celery_app import celery_app
from app.utils.logger import celery_logger


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    name="app.workers.publish_campaign.publish_campaign_task",
)
def publish_campaign_task(self, campaign_id: str) -> dict:
    """Publica uma campanha no Meta Ads executando a sequencia completa de 6 steps.

    Step 1: Criar Campaign no Meta
    Step 2: Criar Ad Set com targeting e budget
    Step 3: Upload de imagem (se necessario)
    Step 4: Criar Ad Creative
    Step 5: Criar Ad vinculando adset + creative
    Step 6: Ativar campanha, adset e ads
    """
    celery_logger.info("Iniciando publicacao da campanha: %s", campaign_id)

    async def _publish() -> dict:
        from sqlalchemy import select
        from sqlalchemy.orm import selectinload

        from app.database import async_session_factory
        from app.models.campaign import Campaign
        from app.models.ad_account import AdAccount
        from app.services import meta_service
        from app.services.crypto import decrypt_token

        async with async_session_factory() as db:
            try:
                # Buscar campanha com criativos
                result = await db.execute(
                    select(Campaign)
                    .options(selectinload(Campaign.ad_creatives))
                    .where(Campaign.id == uuid.UUID(campaign_id))
                )
                campaign = result.scalar_one_or_none()
                if not campaign:
                    raise ValueError(f"Campanha nao encontrada: {campaign_id}")

                # Buscar conta de anuncios
                result = await db.execute(
                    select(AdAccount).where(AdAccount.id == campaign.ad_account_id)
                )
                ad_account = result.scalar_one()
                access_token = decrypt_token(ad_account.access_token_encrypted)
                account_id = ad_account.platform_account_id

                # Page ID para o criativo
                page_id = ad_account.page_id or ""

                # Step 1 — Criar Campaign
                celery_logger.info("Step 1: Criando campanha no Meta")
                meta_campaign_id = await meta_service.create_campaign(
                    access_token=access_token,
                    account_id=account_id,
                    name=campaign.name,
                    objective=campaign.objective,
                )
                campaign.platform_campaign_id = meta_campaign_id

                # Step 2 — Criar Ad Set
                celery_logger.info("Step 2: Criando ad set no Meta")
                targeting = campaign.targeting or {}
                start_time = campaign.start_date.isoformat() + "T00:00:00-0300"
                end_time = campaign.end_date.isoformat() + "T23:59:59-0300" if campaign.end_date else None

                meta_adset_id = await meta_service.create_adset(
                    access_token=access_token,
                    account_id=account_id,
                    campaign_id=meta_campaign_id,
                    name=f"{campaign.name} - Ad Set",
                    targeting=targeting,
                    daily_budget=campaign.daily_budget,
                    start_time=start_time,
                    end_time=end_time,
                )
                campaign.platform_adset_id = meta_adset_id

                # Processar cada criativo
                ad_ids = []
                for creative in campaign.ad_creatives:
                    # Step 3 — Upload de imagem (se houver)
                    image_hash = creative.image_hash
                    if creative.image_url and not image_hash:
                        celery_logger.info("Step 3: Upload de imagem para criativo %s", creative.id)
                        image_hash = await meta_service.upload_image(
                            access_token=access_token,
                            account_id=account_id,
                            image_url=creative.image_url,
                        )
                        creative.image_hash = image_hash

                    # Step 4 — Criar Ad Creative
                    celery_logger.info("Step 4: Criando ad creative para %s", creative.headline)
                    meta_creative_id = await meta_service.create_ad_creative(
                        access_token=access_token,
                        account_id=account_id,
                        name=f"{campaign.name} - {creative.variant_label}",
                        page_id=page_id,
                        primary_text=creative.primary_text,
                        headline=creative.headline,
                        description=creative.description or "",
                        link=creative.destination_url,
                        image_hash=image_hash or "",
                        call_to_action=creative.call_to_action,
                    )
                    creative.platform_creative_id = meta_creative_id

                    # Step 5 — Criar Ad
                    celery_logger.info("Step 5: Criando ad para criativo %s", creative.id)
                    meta_ad_id = await meta_service.create_ad(
                        access_token=access_token,
                        account_id=account_id,
                        name=f"{campaign.name} - Ad {creative.variant_label}",
                        adset_id=meta_adset_id,
                        creative_id=meta_creative_id,
                    )
                    creative.platform_ad_id = meta_ad_id
                    creative.status = "active"
                    ad_ids.append(meta_ad_id)

                # Step 6 — Ativar tudo
                celery_logger.info("Step 6: Ativando campanha, adset e ads no Meta")
                await meta_service.activate_campaign(
                    access_token=access_token,
                    campaign_id=meta_campaign_id,
                    adset_id=meta_adset_id,
                    ad_ids=ad_ids,
                )

                # Atualizar status da campanha
                campaign.status = "active"
                campaign.error_message = None
                campaign.response_payload = {
                    "campaign_id": meta_campaign_id,
                    "adset_id": meta_adset_id,
                    "ad_ids": ad_ids,
                }

                await db.commit()
                celery_logger.info("Campanha publicada com sucesso: %s", campaign_id)

                return {
                    "status": "published",
                    "campaign_id": campaign_id,
                    "meta_campaign_id": meta_campaign_id,
                }

            except Exception as e:
                celery_logger.error("Erro ao publicar campanha %s: %s", campaign_id, str(e))

                # Salvar erro na campanha
                try:
                    result = await db.execute(
                        select(Campaign).where(Campaign.id == uuid.UUID(campaign_id))
                    )
                    campaign = result.scalar_one_or_none()
                    if campaign:
                        campaign.status = "error"
                        campaign.error_message = str(e)
                        await db.commit()
                except Exception:
                    await db.rollback()

                raise

    try:
        return asyncio.run(_publish())
    except Exception as exc:
        celery_logger.error("Retry %d/3 para campanha %s: %s", self.request.retries + 1, campaign_id, str(exc))
        raise self.retry(exc=exc)
