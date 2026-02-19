/** Componente de grafico de metricas usando Recharts. */

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  type TooltipProps,
} from "recharts";
import { formatCurrency, formatNumber } from "@/lib/utils";

interface MetricsChartProps {
  data: { date: string; [key: string]: string | number }[];
  dataKey: string;
  label: string;
  color?: string;
  isCurrency?: boolean;
}

function CustomTooltip({ active, payload, label }: TooltipProps<number, string>) {
  if (!active || !payload?.length) return null;

  const entry = payload[0];
  if (!entry) return null;

  const isMoney = entry.name === "spend" || entry.name === "cpc" || entry.name === "cpa";
  const value = entry.value as number;
  const formatted = isMoney ? formatCurrency(value) : formatNumber(value);

  return (
    <div className="rounded-lg border border-gray-200 bg-white p-3 shadow-lg">
      <p className="text-xs text-gray-500">{label}</p>
      <p className="text-sm font-semibold" style={{ color: entry.color }}>
        {formatted}
      </p>
    </div>
  );
}

export default function MetricsChart({
  data,
  dataKey,
  label,
  color = "#3b82f6",
  isCurrency = false,
}: MetricsChartProps) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4">
      <h4 className="mb-4 text-sm font-semibold text-gray-700">{label}</h4>
      <ResponsiveContainer width="100%" height={240}>
        <AreaChart data={data} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
          <defs>
            <linearGradient id={`gradient-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={color} stopOpacity={0.1} />
              <stop offset="95%" stopColor={color} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            tickFormatter={(v: number) => (isCurrency ? `R$${v}` : formatNumber(v))}
          />
          <Tooltip content={<CustomTooltip />} />
          <Area
            type="monotone"
            dataKey={dataKey}
            stroke={color}
            strokeWidth={2}
            fill={`url(#gradient-${dataKey})`}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
