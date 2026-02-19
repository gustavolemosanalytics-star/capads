"""Servico de integracao com a Meta Marketing API v21.0."""

import asyncio
from decimal import Decimal
from typing import Any

import httpx

from app.config import get_settings
from app.utils.exceptions import MetaAPIException
from app.utils.logger import meta_logger

settings = get_settings()

BASE_URL = "https://graph.facebook.com/v21.0"

# Mapeamento de objetivos internos para o formato da Meta v21.0
OBJECTIVE_MAP = {
    "CONVERSIONS": "OUTCOME_SALES",
    "TRAFFIC": "OUTCOME_TRAFFIC",
    "AWARENESS": "OUTCOME_AWARENESS",
    "LEADS": "OUTCOME_LEADS",
    "ENGAGEMENT": "OUTCOME_ENGAGEMENT",
}

# Mapeamento de generos para o formato da Meta
GENDER_MAP = {
    "male": 1,
    "female": 2,
}


async def _make_request(
    method: str,
    url: str,
    access_token: str,
    data: dict | None = None,
    params: dict | None = None,
    max_retries: int = 3,
) -> dict:
    """Faz uma requisicao HTTP ao Meta com retry e exponential backoff."""
    params = params or {}
    params["access_token"] = access_token

    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                if method == "GET":
                    response = await client.get(url, params=params)
                elif method == "POST":
                    response = await client.post(url, params=params, data=data)
                else:
                    raise ValueError(f"Metodo HTTP nao suportado: {method}")

                response_data = response.json()

                # Verificar erros da API do Meta
                if "error" in response_data:
                    error = response_data["error"]
                    meta_logger.error(
                        "Erro na API do Meta: code=%s subcode=%s message=%s",
                        error.get("code"),
                        error.get("error_subcode"),
                        error.get("message"),
                    )

                    # Retry em erros de rate limit (codigo 17 ou 32)
                    if error.get("code") in (17, 32) and attempt < max_retries - 1:
                        wait_time = (2 ** attempt) * 60
                        meta_logger.info("Rate limit atingido, aguardando %ds antes do retry", wait_time)
                        await asyncio.sleep(wait_time)
                        continue

                    raise MetaAPIException(
                        message=f"Erro na API do Meta: {error.get('message', 'Erro desconhecido')}",
                        meta_error_code=error.get("code"),
                        meta_error_subcode=error.get("error_subcode"),
                        meta_error_message=error.get("message"),
                    )

                return response_data

        except httpx.HTTPError as e:
            meta_logger.error("Erro HTTP na comunicacao com o Meta: %s", str(e))
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) * 5
                await asyncio.sleep(wait_time)
                continue
            raise MetaAPIException(message=f"Erro de conexao com o Meta: {str(e)}")

    raise MetaAPIException(message="Maximo de retentativas excedido")


# ─── OAuth ─────────────────────────────────────────────────

def get_oauth_url(state: str = "") -> str:
    """Retorna a URL de autorizacao OAuth do Facebook."""
    scopes = "ads_management,ads_read,business_management,pages_read_engagement,pages_show_list"
    return (
        f"https://www.facebook.com/v21.0/dialog/oauth"
        f"?client_id={settings.META_APP_ID}"
        f"&redirect_uri={settings.META_REDIRECT_URI}"
        f"&scope={scopes}"
        f"&state={state}"
    )


async def exchange_code_for_token(code: str) -> dict:
    """Troca o code OAuth por um access token de curta duracao."""
    url = f"{BASE_URL}/oauth/access_token"
    params = {
        "client_id": settings.META_APP_ID,
        "client_secret": settings.META_APP_SECRET,
        "redirect_uri": settings.META_REDIRECT_URI,
        "code": code,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, params=params)
        data = response.json()

        if "error" in data:
            raise MetaAPIException(
                message=f"Erro ao trocar code por token: {data['error'].get('message')}",
                meta_error_code=data["error"].get("code"),
            )

        meta_logger.info("Code trocado por token com sucesso")
        return data


async def exchange_for_long_lived_token(short_token: str) -> dict:
    """Troca um token de curta duracao por um de longa duracao (60 dias)."""
    url = f"{BASE_URL}/oauth/access_token"
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": settings.META_APP_ID,
        "client_secret": settings.META_APP_SECRET,
        "fb_exchange_token": short_token,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, params=params)
        data = response.json()

        if "error" in data:
            raise MetaAPIException(
                message=f"Erro ao trocar por long-lived token: {data['error'].get('message')}",
                meta_error_code=data["error"].get("code"),
            )

        meta_logger.info("Token de longa duracao obtido com sucesso")
        return data


async def list_ad_accounts(access_token: str) -> list[dict]:
    """Lista as contas de anuncios do usuario autenticado."""
    url = f"{BASE_URL}/me/adaccounts"
    data = await _make_request(
        "GET", url, access_token,
        params={"fields": "id,name,currency,account_status"},
    )
    return data.get("data", [])


async def list_pages(access_token: str) -> list[dict]:
    """Lista as paginas do Facebook do usuario autenticado."""
    url = f"{BASE_URL}/me/accounts"
    data = await _make_request(
        "GET", url, access_token,
        params={"fields": "id,name,access_token"},
    )
    return data.get("data", [])


# ─── Publicacao de Campanha (6 steps) ─────────────────────

async def create_campaign(
    access_token: str,
    account_id: str,
    name: str,
    objective: str,
) -> str:
    """Step 1 — Cria a campanha no Meta. Retorna o campaign_id."""
    meta_objective = OBJECTIVE_MAP.get(objective, objective)
    url = f"{BASE_URL}/act_{account_id}/campaigns"
    data = {
        "name": name,
        "objective": meta_objective,
        "status": "PAUSED",
        "special_ad_categories": "[]",
    }

    meta_logger.info("Criando campanha no Meta: name=%s objective=%s", name, meta_objective)
    result = await _make_request("POST", url, access_token, data=data)
    campaign_id = result["id"]
    meta_logger.info("Campanha criada no Meta: id=%s", campaign_id)
    return campaign_id


async def create_adset(
    access_token: str,
    account_id: str,
    campaign_id: str,
    name: str,
    targeting: dict,
    daily_budget: Decimal,
    start_time: str,
    end_time: str | None = None,
) -> str:
    """Step 2 — Cria o ad set com targeting e budget. Retorna o adset_id."""
    import json

    # Converter budget para centavos
    budget_cents = int(daily_budget * 100)

    # Converter genders para formato Meta
    genders = []
    for g in targeting.get("genders", []):
        if isinstance(g, str):
            mapped = GENDER_MAP.get(g.lower())
            if mapped:
                genders.append(mapped)
        elif isinstance(g, int):
            genders.append(g)

    # Montar targeting no formato do Meta
    meta_targeting: dict[str, Any] = {
        "age_min": targeting.get("age_min", 18),
        "age_max": targeting.get("age_max", 65),
        "geo_locations": {"countries": targeting.get("locations", ["BR"])},
    }

    if genders:
        meta_targeting["genders"] = genders

    # Interesses
    interests = targeting.get("interests", [])
    if interests:
        meta_targeting["flexible_spec"] = [
            {"interests": [{"name": i} for i in interests]}
        ]

    # Plataformas e posicionamentos
    placements = targeting.get("placements", [])
    if placements:
        publisher_platforms = []
        facebook_positions = []
        instagram_positions = []

        for p in placements:
            if p.startswith("facebook"):
                if "facebook" not in publisher_platforms:
                    publisher_platforms.append("facebook")
                pos = p.replace("facebook_", "")
                if pos:
                    facebook_positions.append(pos)
            elif p.startswith("instagram"):
                if "instagram" not in publisher_platforms:
                    publisher_platforms.append("instagram")
                pos = p.replace("instagram_", "")
                if pos == "stories":
                    instagram_positions.append("story")
                elif pos:
                    instagram_positions.append(pos)

        if publisher_platforms:
            meta_targeting["publisher_platforms"] = publisher_platforms
        if facebook_positions:
            meta_targeting["facebook_positions"] = facebook_positions
        if instagram_positions:
            meta_targeting["instagram_positions"] = instagram_positions

    # Optimization goal
    optimization_goal = targeting.get("optimization_goal", "OFFSITE_CONVERSIONS")

    url = f"{BASE_URL}/act_{account_id}/adsets"
    data: dict[str, Any] = {
        "campaign_id": campaign_id,
        "name": name,
        "targeting": json.dumps(meta_targeting),
        "daily_budget": str(budget_cents),
        "billing_event": "IMPRESSIONS",
        "optimization_goal": optimization_goal,
        "start_time": start_time,
        "status": "PAUSED",
    }

    if end_time:
        data["end_time"] = end_time

    # Promoted object para conversoes
    pixel_id = targeting.get("pixel_id")
    if pixel_id and optimization_goal == "OFFSITE_CONVERSIONS":
        data["promoted_object"] = json.dumps({
            "pixel_id": pixel_id,
            "custom_event_type": "PURCHASE",
        })

    meta_logger.info("Criando ad set no Meta: campaign_id=%s", campaign_id)
    result = await _make_request("POST", url, access_token, data=data)
    adset_id = result["id"]
    meta_logger.info("Ad set criado no Meta: id=%s", adset_id)
    return adset_id


async def upload_image(
    access_token: str,
    account_id: str,
    image_url: str,
) -> str:
    """Step 3 — Upload de imagem via URL. Retorna o image_hash."""
    url = f"{BASE_URL}/act_{account_id}/adimages"
    data = {"url": image_url}

    meta_logger.info("Fazendo upload de imagem no Meta: url=%s", image_url)
    result = await _make_request("POST", url, access_token, data=data)

    # Extrair o hash da resposta
    images = result.get("images", {})
    for key in images:
        image_hash = images[key].get("hash")
        if image_hash:
            meta_logger.info("Imagem uploaded no Meta: hash=%s", image_hash)
            return image_hash

    raise MetaAPIException(message="Nao foi possivel obter o hash da imagem uploaded")


async def create_ad_creative(
    access_token: str,
    account_id: str,
    name: str,
    page_id: str,
    primary_text: str,
    headline: str,
    description: str,
    link: str,
    image_hash: str,
    call_to_action: str = "LEARN_MORE",
) -> str:
    """Step 4 — Cria o ad creative. Retorna o creative_id."""
    import json

    url = f"{BASE_URL}/act_{account_id}/adcreatives"
    object_story_spec = {
        "page_id": page_id,
        "link_data": {
            "message": primary_text,
            "link": link,
            "name": headline,
            "description": description,
            "image_hash": image_hash,
            "call_to_action": {
                "type": call_to_action,
                "value": {"link": link},
            },
        },
    }

    data = {
        "name": name,
        "object_story_spec": json.dumps(object_story_spec),
    }

    meta_logger.info("Criando ad creative no Meta: name=%s", name)
    result = await _make_request("POST", url, access_token, data=data)
    creative_id = result["id"]
    meta_logger.info("Ad creative criado no Meta: id=%s", creative_id)
    return creative_id


async def create_ad(
    access_token: str,
    account_id: str,
    name: str,
    adset_id: str,
    creative_id: str,
) -> str:
    """Step 5 — Cria o ad vinculando adset + creative. Retorna o ad_id."""
    import json

    url = f"{BASE_URL}/act_{account_id}/ads"
    data = {
        "name": name,
        "adset_id": adset_id,
        "creative": json.dumps({"creative_id": creative_id}),
        "status": "PAUSED",
    }

    meta_logger.info("Criando ad no Meta: adset_id=%s creative_id=%s", adset_id, creative_id)
    result = await _make_request("POST", url, access_token, data=data)
    ad_id = result["id"]
    meta_logger.info("Ad criado no Meta: id=%s", ad_id)
    return ad_id


async def activate_campaign(
    access_token: str,
    campaign_id: str,
    adset_id: str,
    ad_ids: list[str],
) -> None:
    """Step 6 — Ativa campanha, adset e todos os ads."""
    meta_logger.info("Ativando campanha no Meta: campaign_id=%s", campaign_id)

    # Ativar campanha
    await _make_request(
        "POST", f"{BASE_URL}/{campaign_id}",
        access_token, data={"status": "ACTIVE"},
    )

    # Ativar adset
    await _make_request(
        "POST", f"{BASE_URL}/{adset_id}",
        access_token, data={"status": "ACTIVE"},
    )

    # Ativar cada ad
    for ad_id in ad_ids:
        await _make_request(
            "POST", f"{BASE_URL}/{ad_id}",
            access_token, data={"status": "ACTIVE"},
        )

    meta_logger.info("Campanha ativada com sucesso no Meta")


async def pause_campaign(
    access_token: str,
    campaign_id: str,
) -> None:
    """Pausa uma campanha no Meta."""
    meta_logger.info("Pausando campanha no Meta: campaign_id=%s", campaign_id)
    await _make_request(
        "POST", f"{BASE_URL}/{campaign_id}",
        access_token, data={"status": "PAUSED"},
    )
    meta_logger.info("Campanha pausada no Meta")


async def resume_campaign(
    access_token: str,
    campaign_id: str,
) -> None:
    """Reativa uma campanha pausada no Meta."""
    meta_logger.info("Reativando campanha no Meta: campaign_id=%s", campaign_id)
    await _make_request(
        "POST", f"{BASE_URL}/{campaign_id}",
        access_token, data={"status": "ACTIVE"},
    )
    meta_logger.info("Campanha reativada no Meta")


# ─── Metricas ──────────────────────────────────────────────

async def get_campaign_insights(
    access_token: str,
    campaign_id: str,
    since: str,
    until: str,
) -> list[dict]:
    """Busca metricas de uma campanha no Meta para um periodo."""
    import json

    url = f"{BASE_URL}/{campaign_id}/insights"
    params = {
        "fields": "impressions,clicks,spend,actions,ctr,cpc,cost_per_action_type",
        "time_range": json.dumps({"since": since, "until": until}),
        "time_increment": "1",
    }

    meta_logger.info(
        "Buscando insights no Meta: campaign_id=%s since=%s until=%s",
        campaign_id, since, until,
    )
    data = await _make_request("GET", url, access_token, params=params)
    insights = data.get("data", [])
    meta_logger.info("Insights recebidos: %d registros", len(insights))
    return insights
