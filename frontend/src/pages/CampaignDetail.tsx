/** Pagina de detalhes de uma campanha. */

import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft, Pause, Play, Sparkles, RefreshCw, Loader2 } from "lucide-react";
import { useCampaign, usePauseCampaign, useResumeCampaign } from "@/hooks/useCampaigns";
import { useCreatives, useApproveCreative, useDeleteCreative } from "@/hooks/useCreatives";
import { useGenerateVariations, useAnalyzePerformance } from "@/hooks/useAI";
import { useQuery } from "@tanstack/react-query";
import { metricsApi } from "@/api/client";
import MetricsChart from "@/components/metrics/MetricsChart";
import MetricsSummary from "@/components/metrics/MetricsSummary";
import CreativeCard from "@/components/creative-editor/CreativeCard";
import { cn, statusColors, statusLabels, objectiveLabels, formatCurrency } from "@/lib/utils";
import type { MetricsSummary as MetricsSummaryType } from "@/types";

type Tab = "creatives" | "metrics" | "settings";

export default function CampaignDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<Tab>("creatives");

  const { data: campaign, isLoading } = useCampaign(id || "");
  const { data: creatives = [] } = useCreatives(id || "");
  const pauseMutation = usePauseCampaign();
  const resumeMutation = useResumeCampaign();
  const approveCreative = useApproveCreative();
  const deleteCreative = useDeleteCreative();
  const generateVariations = useGenerateVariations();
  const analyzePerformance = useAnalyzePerformance();

  const { data: metricsData } = useQuery({
    queryKey: ["metrics", id],
    queryFn: () => metricsApi.getCampaignMetrics(id || ""),
    enabled: !!id && activeTab === "metrics",
  });

  const { data: metricsSummary } = useQuery({
    queryKey: ["metrics-summary", id],
    queryFn: () => metricsApi.getSummary(id || ""),
    enabled: !!id && activeTab === "metrics",
  });

  if (isLoading || !campaign) {
    return <div className="p-12 text-center text-sm text-gray-500">Carregando...</div>;
  }

  const defaultSummary: MetricsSummaryType = {
    total_impressions: 0,
    total_clicks: 0,
    total_spend: 0,
    total_conversions: 0,
    avg_ctr: null,
    avg_cpc: null,
    avg_cpa: null,
    avg_roas: null,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate("/campaigns")} className="rounded-lg p-1.5 hover:bg-gray-100">
            <ArrowLeft className="h-5 w-5 text-gray-500" />
          </button>
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-bold text-gray-900">{campaign.name}</h1>
              <span className={cn("rounded-full px-2.5 py-0.5 text-xs font-medium", statusColors[campaign.status])}>
                {statusLabels[campaign.status] || campaign.status}
              </span>
            </div>
            <p className="text-sm text-gray-500">
              {objectiveLabels[campaign.objective] || campaign.objective} &middot;{" "}
              {formatCurrency(campaign.daily_budget)}/dia
            </p>
          </div>
        </div>

        {/* Acoes */}
        <div className="flex gap-2">
          {campaign.status === "active" && (
            <button
              onClick={() => pauseMutation.mutate(campaign.id)}
              disabled={pauseMutation.isPending}
              className="flex items-center gap-2 rounded-lg border border-orange-300 bg-orange-50 px-4 py-2 text-sm font-medium text-orange-700 hover:bg-orange-100"
            >
              <Pause className="h-4 w-4" /> Pausar
            </button>
          )}
          {campaign.status === "paused" && (
            <button
              onClick={() => resumeMutation.mutate(campaign.id)}
              disabled={resumeMutation.isPending}
              className="flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
            >
              <Play className="h-4 w-4" /> Reativar
            </button>
          )}
        </div>
      </div>

      {/* Erro */}
      {campaign.error_message && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4">
          <p className="text-sm font-medium text-red-800">Erro na publicacao</p>
          <p className="mt-1 text-sm text-red-600">{campaign.error_message}</p>
        </div>
      )}

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <div className="flex gap-6">
          {([
            { key: "creatives" as Tab, label: "Criativos" },
            { key: "metrics" as Tab, label: "Metricas" },
            { key: "settings" as Tab, label: "Configuracoes" },
          ]).map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={cn(
                "border-b-2 pb-3 text-sm font-medium transition-colors",
                activeTab === tab.key
                  ? "border-primary-600 text-primary-600"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              )}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Conteudo das tabs */}
      {activeTab === "creatives" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-gray-700">
              {creatives.length} criativo(s)
            </h3>
            {creatives.length > 0 && (
              <button
                onClick={() =>
                  generateVariations.mutate({
                    campaign_id: campaign.id,
                    creative_id: creatives[0]!.id,
                    num_variations: 3,
                  })
                }
                disabled={generateVariations.isPending}
                className="flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-50"
              >
                {generateVariations.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Sparkles className="h-4 w-4" />
                )}
                Gerar Variacoes AI
              </button>
            )}
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {creatives.map((creative) => (
              <CreativeCard
                key={creative.id}
                creative={creative}
                onApprove={() => approveCreative.mutate(creative.id)}
                onDelete={() => deleteCreative.mutate(creative.id)}
              />
            ))}
          </div>
        </div>
      )}

      {activeTab === "metrics" && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-gray-700">Metricas da Campanha</h3>
            <div className="flex gap-2">
              <button
                onClick={() => analyzePerformance.mutate({ campaign_id: campaign.id, days: 7 })}
                disabled={analyzePerformance.isPending}
                className="flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-50"
              >
                {analyzePerformance.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                Analisar com AI
              </button>
              <button
                onClick={() => metricsApi.sync(campaign.id)}
                className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              >
                <RefreshCw className="h-4 w-4" /> Sincronizar
              </button>
            </div>
          </div>

          <MetricsSummary data={metricsSummary || defaultSummary} />

          {metricsData?.items && metricsData.items.length > 0 && (
            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              <MetricsChart data={metricsData.items} dataKey="impressions" label="Impressoes" color="#3b82f6" />
              <MetricsChart data={metricsData.items} dataKey="clicks" label="Cliques" color="#10b981" />
              <MetricsChart data={metricsData.items} dataKey="spend" label="Gasto (R$)" color="#f59e0b" isCurrency />
              <MetricsChart data={metricsData.items} dataKey="conversions" label="Conversoes" color="#8b5cf6" />
            </div>
          )}

          {/* Resultado da analise AI */}
          {analyzePerformance.data && (
            <div className="rounded-xl border border-purple-200 bg-purple-50 p-6">
              <div className="flex items-center gap-2 mb-4">
                <Sparkles className="h-5 w-5 text-purple-600" />
                <h4 className="text-sm font-semibold text-purple-800">Analise AI</h4>
                <span className="rounded-full bg-purple-200 px-2 py-0.5 text-xs font-bold text-purple-800">
                  Score: {analyzePerformance.data.health_score}/100
                </span>
              </div>
              <p className="text-sm text-purple-700 whitespace-pre-line">{analyzePerformance.data.diagnosis}</p>
              {analyzePerformance.data.top_issues.length > 0 && (
                <div className="mt-4">
                  <p className="text-xs font-semibold text-purple-800 mb-2">Problemas identificados:</p>
                  <ul className="space-y-1">
                    {analyzePerformance.data.top_issues.map((issue, i) => (
                      <li key={i} className="text-xs text-purple-700">• {issue}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {activeTab === "settings" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-gray-200 bg-white p-6">
            <h3 className="mb-4 text-sm font-semibold text-gray-700">Segmentacao</h3>
            {campaign.targeting ? (
              <pre className="rounded-lg bg-gray-50 p-4 text-xs text-gray-600 overflow-auto">
                {JSON.stringify(campaign.targeting, null, 2)}
              </pre>
            ) : (
              <p className="text-sm text-gray-500">Nenhum targeting configurado.</p>
            )}
          </div>
          <div className="rounded-xl border border-gray-200 bg-white p-6">
            <h3 className="mb-4 text-sm font-semibold text-gray-700">Informacoes</h3>
            <div className="space-y-2 text-sm text-gray-600">
              <p><span className="font-medium">ID:</span> {campaign.id}</p>
              <p><span className="font-medium">Meta Campaign ID:</span> {campaign.platform_campaign_id || "—"}</p>
              <p><span className="font-medium">Meta AdSet ID:</span> {campaign.platform_adset_id || "—"}</p>
              <p><span className="font-medium">Moeda:</span> {campaign.currency}</p>
              <p><span className="font-medium">Criada em:</span> {new Date(campaign.created_at).toLocaleString("pt-BR")}</p>
              <p><span className="font-medium">Atualizada em:</span> {new Date(campaign.updated_at).toLocaleString("pt-BR")}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
