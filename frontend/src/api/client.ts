/** Cliente HTTP Axios com interceptors para autenticacao JWT. */

import axios from "axios";
import type {
  AdAccount,
  AdCreative,
  AdCreativeCreate,
  AnalyzePerformanceRequest,
  AnalyzePerformanceResponse,
  Campaign,
  CampaignCreate,
  CampaignListResponse,
  CampaignMetric,
  CampaignUpdate,
  GenerateVariationsRequest,
  LoginRequest,
  MetaPage,
  MetricsSummary,
  RegisterRequest,
  SuggestTargetingRequest,
  Targeting,
  TokenResponse,
  User,
} from "@/types";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

// Interceptor para adicionar token JWT em todas as requisicoes
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("adspilot_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Interceptor para redirecionar ao login em caso de 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("adspilot_token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// ─── Auth ────────────────────────────────────────────────

export const authApi = {
  register: (data: RegisterRequest) =>
    api.post<TokenResponse>("/api/v1/auth/register", data).then((r) => r.data),

  login: (data: LoginRequest) =>
    api.post<TokenResponse>("/api/v1/auth/login", data).then((r) => r.data),

  getMe: () =>
    api.get<User>("/api/v1/auth/me").then((r) => r.data),

  getMetaAuthUrl: () =>
    api.get<{ url: string }>("/api/v1/auth/meta/authorize").then((r) => r.data),
};

// ─── Ad Accounts ─────────────────────────────────────────

export const accountsApi = {
  list: () =>
    api.get<AdAccount[]>("/api/v1/accounts/").then((r) => r.data),

  listPages: (accountId: string) =>
    api.get<MetaPage[]>(`/api/v1/accounts/${accountId}/pages`).then((r) => r.data),

  disconnect: (accountId: string) =>
    api.delete(`/api/v1/accounts/${accountId}`),
};

// ─── Campaigns ───────────────────────────────────────────

export const campaignsApi = {
  create: (data: CampaignCreate) =>
    api.post<Campaign>("/api/v1/campaigns/", data).then((r) => r.data),

  list: (params?: { status?: string; page?: number; size?: number }) =>
    api.get<CampaignListResponse>("/api/v1/campaigns/", { params }).then((r) => r.data),

  get: (id: string) =>
    api.get<Campaign>(`/api/v1/campaigns/${id}`).then((r) => r.data),

  update: (id: string, data: CampaignUpdate) =>
    api.patch<Campaign>(`/api/v1/campaigns/${id}`, data).then((r) => r.data),

  updateTargeting: (id: string, targeting: Targeting) =>
    api.patch<Campaign>(`/api/v1/campaigns/${id}/targeting`, { targeting }).then((r) => r.data),

  publish: (id: string) =>
    api.post<{ campaign_id: string; status: string; message: string }>(`/api/v1/campaigns/${id}/publish`).then((r) => r.data),

  pause: (id: string) =>
    api.post<Campaign>(`/api/v1/campaigns/${id}/pause`).then((r) => r.data),

  resume: (id: string) =>
    api.post<Campaign>(`/api/v1/campaigns/${id}/resume`).then((r) => r.data),

  delete: (id: string) =>
    api.delete(`/api/v1/campaigns/${id}`),
};

// ─── Creatives ───────────────────────────────────────────

export const creativesApi = {
  create: (campaignId: string, data: AdCreativeCreate) =>
    api.post<AdCreative>(`/api/v1/campaigns/${campaignId}/creatives`, data).then((r) => r.data),

  list: (campaignId: string) =>
    api.get<AdCreative[]>(`/api/v1/campaigns/${campaignId}/creatives`).then((r) => r.data),

  update: (creativeId: string, data: Partial<AdCreativeCreate>) =>
    api.patch<AdCreative>(`/api/v1/campaigns/creatives/${creativeId}`, data).then((r) => r.data),

  approve: (creativeId: string) =>
    api.patch<AdCreative>(`/api/v1/campaigns/creatives/${creativeId}/approve`).then((r) => r.data),

  delete: (creativeId: string) =>
    api.delete(`/api/v1/campaigns/creatives/${creativeId}`),
};

// ─── AI ──────────────────────────────────────────────────

export const aiApi = {
  generateVariations: (data: GenerateVariationsRequest) =>
    api.post<{ variations: AdCreative[] }>("/api/v1/ai/generate-variations", data).then((r) => r.data),

  suggestTargeting: (data: SuggestTargetingRequest) =>
    api.post<{ targeting: Targeting; rationale: string }>("/api/v1/ai/suggest-targeting", data).then((r) => r.data),

  analyzePerformance: (data: AnalyzePerformanceRequest) =>
    api.post<AnalyzePerformanceResponse>("/api/v1/ai/analyze-performance", data).then((r) => r.data),
};

// ─── Metrics ─────────────────────────────────────────────

export const metricsApi = {
  getCampaignMetrics: (campaignId: string, params?: { date_from?: string; date_to?: string }) =>
    api.get<{ items: CampaignMetric[] }>(`/api/v1/campaigns/${campaignId}/metrics`, { params }).then((r) => r.data),

  getSummary: (campaignId: string) =>
    api.get<MetricsSummary>(`/api/v1/campaigns/${campaignId}/metrics/summary`).then((r) => r.data),

  sync: (campaignId: string) =>
    api.post(`/api/v1/campaigns/${campaignId}/metrics/sync`).then((r) => r.data),
};

export default api;
