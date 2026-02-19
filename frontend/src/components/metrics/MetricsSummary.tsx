/** Cards de resumo de metricas. */

import { Eye, MousePointerClick, DollarSign, ShoppingCart } from "lucide-react";
import { formatCurrency, formatNumber, formatPercent } from "@/lib/utils";
import type { MetricsSummary as MetricsSummaryType } from "@/types";

interface MetricsSummaryProps {
  data: MetricsSummaryType;
}

export default function MetricsSummary({ data }: MetricsSummaryProps) {
  const cards = [
    {
      label: "Impressoes",
      value: formatNumber(data.total_impressions),
      icon: Eye,
      color: "text-blue-600 bg-blue-50",
    },
    {
      label: "Cliques",
      value: formatNumber(data.total_clicks),
      sub: data.avg_ctr ? `CTR: ${formatPercent(data.avg_ctr)}` : undefined,
      icon: MousePointerClick,
      color: "text-green-600 bg-green-50",
    },
    {
      label: "Gasto Total",
      value: formatCurrency(data.total_spend),
      sub: data.avg_cpc ? `CPC: ${formatCurrency(data.avg_cpc)}` : undefined,
      icon: DollarSign,
      color: "text-orange-600 bg-orange-50",
    },
    {
      label: "Conversoes",
      value: formatNumber(data.total_conversions),
      sub: data.avg_cpa ? `CPA: ${formatCurrency(data.avg_cpa)}` : undefined,
      icon: ShoppingCart,
      color: "text-purple-600 bg-purple-50",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <div key={card.label} className="rounded-xl border border-gray-200 bg-white p-4">
            <div className="flex items-center gap-3">
              <div className={`rounded-lg p-2 ${card.color}`}>
                <Icon className="h-5 w-5" />
              </div>
              <div>
                <p className="text-xs text-gray-500">{card.label}</p>
                <p className="text-lg font-bold text-gray-900">{card.value}</p>
                {card.sub && <p className="text-xs text-gray-400">{card.sub}</p>}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
