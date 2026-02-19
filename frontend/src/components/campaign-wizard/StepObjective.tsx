/** Step 1 do wizard — Objetivo da campanha. */

import { useQuery } from "@tanstack/react-query";
import { Target, Globe, Eye, Users, MessageSquare } from "lucide-react";
import { cn } from "@/lib/utils";
import { useCampaignStore } from "@/stores/campaignStore";
import { accountsApi } from "@/api/client";
import type { CampaignObjective } from "@/types";

const objectives: { value: CampaignObjective; label: string; description: string; icon: typeof Target }[] = [
  { value: "CONVERSIONS", label: "Conversoes", description: "Vendas, cadastros e acoes no site", icon: Target },
  { value: "TRAFFIC", label: "Trafego", description: "Direcionar visitantes ao site", icon: Globe },
  { value: "AWARENESS", label: "Reconhecimento", description: "Alcance e visibilidade da marca", icon: Eye },
  { value: "LEADS", label: "Leads", description: "Capturar contatos qualificados", icon: Users },
  { value: "ENGAGEMENT", label: "Engajamento", description: "Curtidas, comentarios e compartilhamentos", icon: MessageSquare },
];

export default function StepObjective() {
  const { wizardData, updateWizard } = useCampaignStore();

  const { data: accounts = [] } = useQuery({
    queryKey: ["accounts"],
    queryFn: accountsApi.list,
  });

  return (
    <div className="space-y-6">
      {/* Nome da campanha */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Nome da campanha
        </label>
        <input
          type="text"
          value={wizardData.name}
          onChange={(e) => updateWizard({ name: e.target.value })}
          placeholder="Ex: Lancamento Produto X - Fev 2026"
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      {/* Conta de anuncios */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Conta de anuncios
        </label>
        <select
          value={wizardData.ad_account_id}
          onChange={(e) => updateWizard({ ad_account_id: e.target.value })}
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        >
          <option value="">Selecione uma conta</option>
          {accounts.map((account) => (
            <option key={account.id} value={account.id}>
              {account.account_name} ({account.platform_account_id})
            </option>
          ))}
        </select>
        {accounts.length === 0 && (
          <p className="mt-1 text-xs text-gray-500">
            Nenhuma conta conectada. Va em Configuracoes para conectar sua conta Meta.
          </p>
        )}
      </div>

      {/* Objetivo */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">
          Objetivo da campanha
        </label>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {objectives.map((obj) => {
            const Icon = obj.icon;
            const isSelected = wizardData.objective === obj.value;
            return (
              <button
                key={obj.value}
                onClick={() => updateWizard({ objective: obj.value })}
                className={cn(
                  "flex flex-col items-start gap-2 rounded-xl border-2 p-4 text-left transition-all",
                  isSelected
                    ? "border-primary-500 bg-primary-50"
                    : "border-gray-200 bg-white hover:border-gray-300"
                )}
              >
                <Icon className={cn("h-6 w-6", isSelected ? "text-primary-600" : "text-gray-400")} />
                <div>
                  <p className={cn("text-sm font-semibold", isSelected ? "text-primary-700" : "text-gray-900")}>
                    {obj.label}
                  </p>
                  <p className="text-xs text-gray-500">{obj.description}</p>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
