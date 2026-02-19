/** Step 2 do wizard — Orcamento e datas. */

import { useCampaignStore } from "@/stores/campaignStore";

export default function StepBudget() {
  const { wizardData, updateWizard } = useCampaignStore();

  return (
    <div className="space-y-6 max-w-xl">
      {/* Orcamento diario */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Orcamento diario (R$)
        </label>
        <div className="relative">
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-sm text-gray-500">
            R$
          </span>
          <input
            type="number"
            min={1}
            step={0.01}
            value={wizardData.daily_budget}
            onChange={(e) => updateWizard({ daily_budget: parseFloat(e.target.value) || 0 })}
            className="w-full rounded-lg border border-gray-300 pl-10 pr-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          />
        </div>
        <p className="mt-1 text-xs text-gray-500">
          Valor minimo recomendado: R$ 20,00/dia
        </p>
      </div>

      {/* Data de inicio */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Data de inicio
        </label>
        <input
          type="date"
          value={wizardData.start_date}
          onChange={(e) => updateWizard({ start_date: e.target.value })}
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      {/* Data de fim */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Data de fim (opcional)
        </label>
        <input
          type="date"
          value={wizardData.end_date}
          onChange={(e) => updateWizard({ end_date: e.target.value })}
          min={wizardData.start_date}
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
        <p className="mt-1 text-xs text-gray-500">
          Se nao definir, a campanha roda ate voce pausar manualmente.
        </p>
      </div>

      {/* Resumo do orcamento */}
      {wizardData.daily_budget > 0 && wizardData.start_date && (
        <div className="rounded-lg bg-blue-50 p-4">
          <p className="text-sm font-medium text-blue-800">Estimativa de gasto</p>
          <p className="text-xs text-blue-600 mt-1">
            R$ {wizardData.daily_budget.toFixed(2)}/dia
            {wizardData.end_date && wizardData.start_date && (
              <>
                {" = R$ "}
                {(
                  wizardData.daily_budget *
                  Math.ceil(
                    (new Date(wizardData.end_date).getTime() - new Date(wizardData.start_date).getTime()) /
                      (1000 * 60 * 60 * 24)
                  )
                ).toFixed(2)}{" "}
                total estimado
              </>
            )}
          </p>
        </div>
      )}
    </div>
  );
}
