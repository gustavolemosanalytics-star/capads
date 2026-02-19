/** Interfaces TypeScript do AdsPilot. */

// ─── Auth / User ─────────────────────────────────────────

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name?: string;
}

// ─── Ad Account ──────────────────────────────────────────

export interface AdAccount {
  id: string;
  platform: string;
  platform_account_id: string;
  account_name: string;
  page_id: string | null;
  is_active: boolean;
  created_at: string;
}

export interface MetaPage {
  id: string;
  name: string;
  access_token: string | null;
}

// ─── Campaign ────────────────────────────────────────────

export type CampaignObjective =
  | "CONVERSIONS"
  | "TRAFFIC"
  | "AWARENESS"
  | "LEADS"
  | "ENGAGEMENT";

export type CampaignStatus =
  | "draft"
  | "review"
  | "publishing"
  | "active"
  | "paused"
  | "completed"
  | "error"
  | "deleted";

export interface Targeting {
  age_min?: number;
  age_max?: number;
  genders?: string[];
  locations?: string[];
  interests?: string[];
  custom_audiences?: string[];
  placements?: string[];
  optimization_goal?: string;
  page_id?: string;
  pixel_id?: string;
  product_description?: string;
}

export interface Campaign {
  id: string;
  user_id: string;
  ad_account_id: string;
  name: string;
  objective: CampaignObjective;
  status: CampaignStatus;
  daily_budget: number;
  lifetime_budget: number | null;
  currency: string;
  start_date: string;
  end_date: string | null;
  targeting: Targeting | null;
  platform_campaign_id: string | null;
  platform_adset_id: string | null;
  error_message: string | null;
  ai_suggestions: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface CampaignCreate {
  ad_account_id: string;
  name: string;
  objective: CampaignObjective;
  daily_budget: number;
  lifetime_budget?: number;
  currency?: string;
  start_date: string;
  end_date?: string;
  targeting?: Targeting;
}

export interface CampaignUpdate {
  name?: string;
  objective?: CampaignObjective;
  daily_budget?: number;
  lifetime_budget?: number;
  start_date?: string;
  end_date?: string;
}

export interface CampaignListResponse {
  items: Campaign[];
  total: number;
}

// ─── Ad Creative ─────────────────────────────────────────

export interface AdCreative {
  id: string;
  campaign_id: string;
  headline: string;
  primary_text: string;
  description: string | null;
  call_to_action: string;
  destination_url: string;
  image_url: string | null;
  image_hash: string | null;
  variant_label: string;
  ai_rationale: string | null;
  platform_ad_id: string | null;
  platform_creative_id: string | null;
  status: string;
  created_at: string;
}

export interface AdCreativeCreate {
  headline: string;
  primary_text: string;
  description?: string;
  call_to_action?: string;
  destination_url: string;
  image_url?: string;
  variant_label?: string;
  ai_rationale?: string;
}

// ─── AI ──────────────────────────────────────────────────

export interface GenerateVariationsRequest {
  campaign_id: string;
  creative_id: string;
  num_variations?: number;
}

export interface SuggestTargetingRequest {
  campaign_id: string;
  product_description: string;
}

export interface AnalyzePerformanceRequest {
  campaign_id: string;
  days?: number;
}

export interface AnalyzePerformanceResponse {
  diagnosis: string;
  health_score: number;
  top_issues: string[];
  recommendations: {
    action: string;
    type: string;
    expected_impact: string;
    details: string;
  }[];
}

// ─── Metrics ─────────────────────────────────────────────

export interface CampaignMetric {
  id: number;
  campaign_id: string;
  date: string;
  impressions: number;
  clicks: number;
  spend: number;
  conversions: number;
  ctr: number | null;
  cpc: number | null;
  cpa: number | null;
  roas: number | null;
  synced_at: string;
}

export interface MetricsSummary {
  total_impressions: number;
  total_clicks: number;
  total_spend: number;
  total_conversions: number;
  avg_ctr: number | null;
  avg_cpc: number | null;
  avg_cpa: number | null;
  avg_roas: number | null;
}

// ─── Wizard ──────────────────────────────────────────────

export interface WizardData {
  // Step 1 — Objetivo
  name: string;
  objective: CampaignObjective | "";
  ad_account_id: string;
  // Step 2 — Budget
  daily_budget: number;
  start_date: string;
  end_date: string;
  // Step 3 — Targeting
  targeting: Targeting;
  // Step 4 — Criativos
  creatives: AdCreativeCreate[];
}
