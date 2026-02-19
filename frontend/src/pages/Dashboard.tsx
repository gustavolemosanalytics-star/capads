/** Pagina principal — Dashboard com metricas e campanhas recentes. */

import { Link } from "react-router-dom";
import { Plus, Eye, MousePointerClick, DollarSign, Megaphone } from "lucide-react";
import { useCampaigns } from "@/hooks/useCampaigns";
import MetricsChart from "@/components/metrics/MetricsChart";
import { cn, formatCurrency, formatNumber, statusColors, statusLabels, objectiveLabels } from "@/lib/utils";

export default function Dashboard() {
  const { data: campaignsData, isLoading } = useCampaigns({ page: 1, size: 10 });
  const campaigns = campaignsData?.items || [];

  // Calcular metricas de resumo (baseado nos dados disponiveis)
  const activeCampaigns = campaigns.filter((c) => c.status === "active").length;
  const totalBudget = campaigns
    .filter((c) => c.status === "active")
    .reduce((sum, c) => sum + c.daily_budget, 0);

  // Dados mocados para o grafico (sera substituido por metricas reais)
  const chartData = Array.from({ length: 30 }, (_, i) => {
    const date = new Date();
    date.setDate(date.getDate() - (29 - i));
    return {
      date: date.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" }),
      spend: Math.random() * totalBudget * 0.3 + totalBudget * 0.5,
    };
  });

  const summaryCards = [
    {
      label: "Campanhas Ativas",
      value: activeCampaigns.toString(),
      icon: Megaphone,
      color: "text-blue-600 bg-blue-50",
    },
    {
      label: "Orcamento Diario Total",
      value: formatCurrency(totalBudget),
      icon: DollarSign,
      color: "text-green-600 bg-green-50",
    },
    {
      label: "Total de Campanhas",
      value: (campaignsData?.total || 0).toString(),
      icon: Eye,
      color: "text-purple-600 bg-purple-50",
    },
    {
      label: "Campanhas Pausadas",
      value: campaigns.filter((c) => c.status === "paused").length.toString(),
      icon: MousePointerClick,
      color: "text-orange-600 bg-orange-50",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-sm text-gray-500">Visao geral das suas campanhas</p>
        </div>
        <Link
          to="/campaigns/new"
          className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-primary-700"
        >
          <Plus className="h-4 w-4" />
          Nova Campanha
        </Link>
      </div>

      {/* Cards de resumo */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {summaryCards.map((card) => {
          const Icon = card.icon;
          return (
            <div key={card.label} className="rounded-xl border border-gray-200 bg-white p-4">
              <div className="flex items-center gap-3">
                <div className={`rounded-lg p-2 ${card.color}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-xs text-gray-500">{card.label}</p>
                  <p className="text-xl font-bold text-gray-900">{card.value}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Grafico de gastos */}
      {chartData.length > 0 && (
        <MetricsChart
          data={chartData}
          dataKey="spend"
          label="Gasto nos ultimos 30 dias"
          color="#3b82f6"
          isCurrency
        />
      )}

      {/* Campanhas recentes */}
      <div className="rounded-xl border border-gray-200 bg-white">
        <div className="flex items-center justify-between border-b border-gray-100 px-6 py-4">
          <h3 className="text-sm font-semibold text-gray-900">Campanhas Recentes</h3>
          <Link to="/campaigns" className="text-xs font-medium text-primary-600 hover:underline">
            Ver todas
          </Link>
        </div>

        {isLoading ? (
          <div className="p-8 text-center text-sm text-gray-500">Carregando...</div>
        ) : campaigns.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-sm text-gray-500">Nenhuma campanha criada ainda.</p>
            <Link
              to="/campaigns/new"
              className="mt-2 inline-flex items-center gap-1 text-sm font-medium text-primary-600 hover:underline"
            >
              <Plus className="h-4 w-4" /> Criar primeira campanha
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {campaigns.slice(0, 5).map((campaign) => (
              <Link
                key={campaign.id}
                to={`/campaigns/${campaign.id}`}
                className="flex items-center justify-between px-6 py-3 hover:bg-gray-50"
              >
                <div className="flex-1 min-w-0">
                  <p className="truncate text-sm font-medium text-gray-900">{campaign.name}</p>
                  <p className="text-xs text-gray-500">
                    {objectiveLabels[campaign.objective] || campaign.objective}
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm text-gray-600">
                    {formatCurrency(campaign.daily_budget)}/dia
                  </span>
                  <span className={cn("rounded-full px-2.5 py-0.5 text-xs font-medium", statusColors[campaign.status])}>
                    {statusLabels[campaign.status] || campaign.status}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
