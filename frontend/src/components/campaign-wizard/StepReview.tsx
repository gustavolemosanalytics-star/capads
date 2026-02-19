/** Step 5 do wizard — Revisao e publicacao. */

import { useCampaignStore } from "@/stores/campaignStore";
import { objectiveLabels, formatCurrency } from "@/lib/utils";

interface StepReviewProps {
  onPublish: () => void;
  onSaveDraft: () => void;
  isPublishing: boolean;
  isSaving: boolean;
}

export default function StepReview({ onPublish, onSaveDraft, isPublishing, isSaving }: StepReviewProps) {
  const { wizardData, setStep } = useCampaignStore();

  return (
    <div className="space-y-6">
      <h3 className="text-lg font-semibold text-gray-900">Revisao da Campanha</h3>

      {/* Objetivo */}
      <section className="rounded-lg border border-gray-200 bg-white p-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-gray-700">Objetivo</h4>
          <button onClick={() => setStep(0)} className="text-xs text-primary-600 hover:underline">
            Editar
          </button>
        </div>
        <div className="space-y-1 text-sm text-gray-600">
          <p><span className="font-medium">Nome:</span> {wizardData.name || "—"}</p>
          <p><span className="font-medium">Objetivo:</span> {wizardData.objective ? objectiveLabels[wizardData.objective] || wizardData.objective : "—"}</p>
        </div>
      </section>

      {/* Orcamento */}
      <section className="rounded-lg border border-gray-200 bg-white p-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-gray-700">Orcamento e Datas</h4>
          <button onClick={() => setStep(1)} className="text-xs text-primary-600 hover:underline">
            Editar
          </button>
        </div>
        <div className="space-y-1 text-sm text-gray-600">
          <p><span className="font-medium">Orcamento diario:</span> {formatCurrency(wizardData.daily_budget)}</p>
          <p><span className="font-medium">Inicio:</span> {wizardData.start_date || "—"}</p>
          <p><span className="font-medium">Fim:</span> {wizardData.end_date || "Sem data de fim"}</p>
        </div>
      </section>

      {/* Targeting */}
      <section className="rounded-lg border border-gray-200 bg-white p-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-gray-700">Segmentacao</h4>
          <button onClick={() => setStep(2)} className="text-xs text-primary-600 hover:underline">
            Editar
          </button>
        </div>
        <div className="space-y-1 text-sm text-gray-600">
          <p><span className="font-medium">Idade:</span> {wizardData.targeting.age_min} - {wizardData.targeting.age_max} anos</p>
          <p><span className="font-medium">Generos:</span> {(wizardData.targeting.genders || []).join(", ") || "Todos"}</p>
          <p><span className="font-medium">Localizacoes:</span> {(wizardData.targeting.locations || []).join(", ") || "—"}</p>
          <p><span className="font-medium">Interesses:</span> {(wizardData.targeting.interests || []).join(", ") || "Nenhum"}</p>
        </div>
      </section>

      {/* Criativos */}
      <section className="rounded-lg border border-gray-200 bg-white p-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-gray-700">
            Criativos ({wizardData.creatives.length})
          </h4>
          <button onClick={() => setStep(3)} className="text-xs text-primary-600 hover:underline">
            Editar
          </button>
        </div>
        {wizardData.creatives.length === 0 ? (
          <p className="text-sm text-red-500">Nenhum criativo adicionado.</p>
        ) : (
          <div className="space-y-2">
            {wizardData.creatives.map((c, i) => (
              <div key={i} className="rounded-lg bg-gray-50 p-3">
                <p className="text-sm font-medium text-gray-900">{c.headline || "Sem headline"}</p>
                <p className="text-xs text-gray-500 truncate">{c.primary_text || "Sem texto"}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Acoes */}
      <div className="flex gap-3 pt-4">
        <button
          onClick={onSaveDraft}
          disabled={isSaving}
          className="flex-1 rounded-lg border border-gray-300 bg-white px-6 py-3 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
        >
          {isSaving ? "Salvando..." : "Salvar como Rascunho"}
        </button>
        <button
          onClick={onPublish}
          disabled={isPublishing || wizardData.creatives.length === 0}
          className="flex-1 rounded-lg bg-green-600 px-6 py-3 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
        >
          {isPublishing ? "Publicando..." : "Publicar Campanha"}
        </button>
      </div>
    </div>
  );
}
