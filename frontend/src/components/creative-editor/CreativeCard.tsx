/** Card de exibicao de um criativo. */

import { CheckCircle, Trash2, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";
import type { AdCreative } from "@/types";

interface CreativeCardProps {
  creative: AdCreative;
  onApprove?: () => void;
  onDelete?: () => void;
  onClick?: () => void;
}

const statusColors: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  approved: "bg-green-100 text-green-700",
  active: "bg-blue-100 text-blue-700",
  paused: "bg-orange-100 text-orange-700",
};

export default function CreativeCard({ creative, onApprove, onDelete, onClick }: CreativeCardProps) {
  const isAI = creative.variant_label.startsWith("ai_");

  return (
    <div
      onClick={onClick}
      className="cursor-pointer rounded-xl border border-gray-200 bg-white p-4 shadow-sm transition-all hover:shadow-md"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {isAI && (
            <span className="inline-flex items-center gap-1 rounded-full bg-purple-100 px-2 py-0.5 text-xs font-medium text-purple-700">
              <Sparkles className="h-3 w-3" /> AI
            </span>
          )}
          <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", statusColors[creative.status] || statusColors.draft)}>
            {creative.status}
          </span>
        </div>
        <span className="text-xs text-gray-400">{creative.variant_label}</span>
      </div>

      {/* Imagem thumbnail */}
      <div className="mb-3 aspect-video w-full overflow-hidden rounded-lg bg-gray-100">
        {creative.image_url ? (
          <img src={creative.image_url} alt="" className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full items-center justify-center text-gray-300">
            <svg className="h-10 w-10" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          </div>
        )}
      </div>

      {/* Conteudo */}
      <h4 className="text-sm font-semibold text-gray-900 truncate">{creative.headline}</h4>
      <p className="mt-1 text-xs text-gray-500 line-clamp-2">{creative.primary_text}</p>

      {/* AI Rationale */}
      {creative.ai_rationale && (
        <p className="mt-2 rounded-lg bg-purple-50 p-2 text-xs text-purple-700 italic">
          {creative.ai_rationale}
        </p>
      )}

      {/* Acoes */}
      <div className="mt-3 flex gap-2">
        {onApprove && creative.status === "draft" && (
          <button
            onClick={(e) => { e.stopPropagation(); onApprove(); }}
            className="flex items-center gap-1 rounded-lg bg-green-50 px-3 py-1.5 text-xs font-medium text-green-700 hover:bg-green-100"
          >
            <CheckCircle className="h-3.5 w-3.5" /> Aprovar
          </button>
        )}
        {onDelete && (
          <button
            onClick={(e) => { e.stopPropagation(); onDelete(); }}
            className="flex items-center gap-1 rounded-lg bg-red-50 px-3 py-1.5 text-xs font-medium text-red-700 hover:bg-red-100"
          >
            <Trash2 className="h-3.5 w-3.5" /> Remover
          </button>
        )}
      </div>
    </div>
  );
}
