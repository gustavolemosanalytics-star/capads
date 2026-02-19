import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/** Combina classes CSS com tailwind-merge para resolver conflitos. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Formata valor monetario em BRL. */
export function formatCurrency(value: number): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
  }).format(value);
}

/** Formata numero grande com separador de milhares. */
export function formatNumber(value: number): string {
  return new Intl.NumberFormat("pt-BR").format(value);
}

/** Formata porcentagem. */
export function formatPercent(value: number): string {
  return `${value.toFixed(2)}%`;
}

/** Cores por status de campanha. */
export const statusColors: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  review: "bg-yellow-100 text-yellow-700",
  publishing: "bg-blue-100 text-blue-700",
  active: "bg-green-100 text-green-700",
  paused: "bg-orange-100 text-orange-700",
  completed: "bg-purple-100 text-purple-700",
  error: "bg-red-100 text-red-700",
  deleted: "bg-gray-100 text-gray-400",
};

/** Labels de status em portugues. */
export const statusLabels: Record<string, string> = {
  draft: "Rascunho",
  review: "Em revisao",
  publishing: "Publicando",
  active: "Ativa",
  paused: "Pausada",
  completed: "Concluida",
  error: "Erro",
  deleted: "Excluida",
};

/** Labels de objetivos em portugues. */
export const objectiveLabels: Record<string, string> = {
  CONVERSIONS: "Conversoes",
  TRAFFIC: "Trafego",
  AWARENESS: "Reconhecimento",
  LEADS: "Leads",
  ENGAGEMENT: "Engajamento",
};
