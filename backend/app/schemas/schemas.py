"""Todos os Pydantic models (request/response) do AdsPilot."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ─── Auth / User ───────────────────────────────────────────

class UserCreate(BaseModel):
    """Schema para criacao de usuario."""
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str | None = Field(None, max_length=255)


class LoginRequest(BaseModel):
    """Schema para login."""
    email: str
    password: str


class UserResponse(BaseModel):
    """Schema de resposta do usuario."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str | None
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    """Schema de resposta do token JWT."""
    access_token: str
    token_type: str = "bearer"


# ─── Ad Account ────────────────────────────────────────────

class AdAccountResponse(BaseModel):
    """Schema de resposta de conta de anuncios."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    platform: str
    platform_account_id: str
    account_name: str
    page_id: str | None
    is_active: bool
    created_at: datetime


class MetaPageResponse(BaseModel):
    """Schema de pagina do Facebook retornada pelo Meta."""
    id: str
    name: str
    access_token: str | None = None


# ─── Campaign ──────────────────────────────────────────────

class CampaignCreate(BaseModel):
    """Schema para criacao de campanha."""
    ad_account_id: uuid.UUID
    name: str = Field(..., max_length=255)
    objective: str = Field(..., pattern="^(CONVERSIONS|TRAFFIC|AWARENESS|LEADS|ENGAGEMENT)$")
    daily_budget: Decimal = Field(..., gt=0)
    lifetime_budget: Decimal | None = None
    currency: str = "BRL"
    start_date: date
    end_date: date | None = None
    targeting: dict | None = None


class CampaignUpdate(BaseModel):
    """Schema para atualizacao de campanha."""
    name: str | None = Field(None, max_length=255)
    objective: str | None = None
    daily_budget: Decimal | None = None
    lifetime_budget: Decimal | None = None
    start_date: date | None = None
    end_date: date | None = None


class TargetingUpdate(BaseModel):
    """Schema para atualizacao de targeting da campanha."""
    targeting: dict


class CampaignResponse(BaseModel):
    """Schema de resposta da campanha."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    ad_account_id: uuid.UUID
    name: str
    objective: str
    status: str
    daily_budget: Decimal
    lifetime_budget: Decimal | None
    currency: str
    start_date: date
    end_date: date | None
    targeting: dict | None
    platform_campaign_id: str | None
    platform_adset_id: str | None
    error_message: str | None
    ai_suggestions: dict | None
    created_at: datetime
    updated_at: datetime


class CampaignListResponse(BaseModel):
    """Schema de resposta para listagem de campanhas."""
    items: list[CampaignResponse]
    total: int


class PublishResponse(BaseModel):
    """Schema de resposta ao publicar campanha."""
    campaign_id: uuid.UUID
    status: str
    message: str


# ─── Ad Creative ───────────────────────────────────────────

class AdCreativeCreate(BaseModel):
    """Schema para criacao de criativo."""
    headline: str = Field(..., max_length=255)
    primary_text: str
    description: str | None = None
    call_to_action: str = "LEARN_MORE"
    destination_url: str = Field(..., max_length=2048)
    image_url: str | None = Field(None, max_length=2048)
    variant_label: str = "original"
    ai_rationale: str | None = None


class AdCreativeUpdate(BaseModel):
    """Schema para atualizacao de criativo."""
    headline: str | None = Field(None, max_length=255)
    primary_text: str | None = None
    description: str | None = None
    call_to_action: str | None = None
    destination_url: str | None = None
    image_url: str | None = None


class AdCreativeResponse(BaseModel):
    """Schema de resposta do criativo."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    campaign_id: uuid.UUID
    headline: str
    primary_text: str
    description: str | None
    call_to_action: str
    destination_url: str
    image_url: str | None
    image_hash: str | None
    variant_label: str
    ai_rationale: str | None
    platform_ad_id: str | None
    platform_creative_id: str | None
    status: str
    created_at: datetime


# ─── AI ────────────────────────────────────────────────────

class GenerateVariationsRequest(BaseModel):
    """Schema para gerar variacoes de copy com AI."""
    campaign_id: uuid.UUID
    creative_id: uuid.UUID
    num_variations: int = Field(default=3, ge=1, le=5)


class GenerateVariationsResponse(BaseModel):
    """Schema de resposta das variacoes geradas."""
    variations: list[AdCreativeResponse]


class SuggestTargetingRequest(BaseModel):
    """Schema para sugerir targeting com AI."""
    campaign_id: uuid.UUID
    product_description: str


class SuggestTargetingResponse(BaseModel):
    """Schema de resposta de sugestao de targeting."""
    targeting: dict
    rationale: str


class AnalyzePerformanceRequest(BaseModel):
    """Schema para analise de performance com AI."""
    campaign_id: uuid.UUID
    days: int = Field(default=7, ge=1, le=90)


class AnalyzePerformanceResponse(BaseModel):
    """Schema de resposta de analise de performance."""
    diagnosis: str
    health_score: int = Field(ge=0, le=100)
    top_issues: list[str]
    recommendations: list[dict]


# ─── Metrics ───────────────────────────────────────────────

class MetricsResponse(BaseModel):
    """Schema de resposta de metricas diarias."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: uuid.UUID
    date: date
    impressions: int
    clicks: int
    spend: Decimal
    conversions: int
    ctr: Decimal | None
    cpc: Decimal | None
    cpa: Decimal | None
    roas: Decimal | None
    synced_at: datetime


class MetricsListResponse(BaseModel):
    """Schema de resposta para listagem de metricas."""
    items: list[MetricsResponse]


class MetricsSummaryResponse(BaseModel):
    """Schema de resumo de metricas agregadas."""
    total_impressions: int
    total_clicks: int
    total_spend: Decimal
    total_conversions: int
    avg_ctr: Decimal | None
    avg_cpc: Decimal | None
    avg_cpa: Decimal | None
    avg_roas: Decimal | None
