/** Step 3 do wizard — Segmentacao de publico. */

import { useState } from "react";
import { Sparkles, Loader2 } from "lucide-react";
import { useCampaignStore } from "@/stores/campaignStore";
import { useSuggestTargeting } from "@/hooks/useAI";

export default function StepTargeting() {
  const { wizardData, updateTargeting } = useCampaignStore();
  const targeting = wizardData.targeting;
  const [interestInput, setInterestInput] = useState("");

  const suggestMutation = useSuggestTargeting();

  const handleSuggestWithAI = () => {
    const description = targeting.product_description || wizardData.name;
    suggestMutation.mutate(
      { campaign_id: "", product_description: description },
      {
        onSuccess: (data) => {
          updateTargeting(data.targeting);
        },
      }
    );
  };

  const addInterest = () => {
    if (interestInput.trim()) {
      const current = targeting.interests || [];
      updateTargeting({ interests: [...current, interestInput.trim()] });
      setInterestInput("");
    }
  };

  const removeInterest = (index: number) => {
    const current = targeting.interests || [];
    updateTargeting({ interests: current.filter((_, i) => i !== index) });
  };

  return (
    <div className="space-y-6">
      {/* Botao AI */}
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-gray-700">Segmentacao de publico</h3>
        <button
          onClick={handleSuggestWithAI}
          disabled={suggestMutation.isPending}
          className="flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-50"
        >
          {suggestMutation.isPending ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Sparkles className="h-4 w-4" />
          )}
          Sugerir com AI
        </button>
      </div>

      {/* Descricao do produto */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Descricao do produto/servico
        </label>
        <textarea
          value={targeting.product_description || ""}
          onChange={(e) => updateTargeting({ product_description: e.target.value })}
          placeholder="Descreva seu produto ou servico para a AI sugerir o targeting ideal..."
          rows={3}
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
        {/* Faixa etaria */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Idade minima</label>
          <input
            type="number"
            min={18}
            max={65}
            value={targeting.age_min || 18}
            onChange={(e) => updateTargeting({ age_min: parseInt(e.target.value) })}
            className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Idade maxima</label>
          <input
            type="number"
            min={18}
            max={65}
            value={targeting.age_max || 65}
            onChange={(e) => updateTargeting({ age_max: parseInt(e.target.value) })}
            className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          />
        </div>

        {/* Generos */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Generos</label>
          <div className="flex gap-3">
            {["male", "female"].map((g) => (
              <label key={g} className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={targeting.genders?.includes(g) || false}
                  onChange={(e) => {
                    const current = targeting.genders || [];
                    updateTargeting({
                      genders: e.target.checked
                        ? [...current, g]
                        : current.filter((x) => x !== g),
                    });
                  }}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-sm text-gray-700">{g === "male" ? "Masculino" : "Feminino"}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Localizacoes */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Localizacoes</label>
          <input
            type="text"
            value={(targeting.locations || []).join(", ")}
            onChange={(e) => updateTargeting({ locations: e.target.value.split(",").map((s) => s.trim()).filter(Boolean) })}
            placeholder="BR, US, PT"
            className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          />
        </div>
      </div>

      {/* Interesses */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Interesses</label>
        <div className="flex gap-2">
          <input
            type="text"
            value={interestInput}
            onChange={(e) => setInterestInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), addInterest())}
            placeholder="Adicionar interesse..."
            className="flex-1 rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          />
          <button
            onClick={addInterest}
            className="rounded-lg bg-gray-100 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-200"
          >
            Adicionar
          </button>
        </div>
        {(targeting.interests || []).length > 0 && (
          <div className="mt-2 flex flex-wrap gap-2">
            {(targeting.interests || []).map((interest, i) => (
              <span
                key={i}
                className="inline-flex items-center gap-1 rounded-full bg-primary-50 px-3 py-1 text-xs font-medium text-primary-700"
              >
                {interest}
                <button onClick={() => removeInterest(i)} className="ml-1 text-primary-400 hover:text-primary-600">
                  &times;
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Pixel ID */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Pixel ID (opcional)</label>
        <input
          type="text"
          value={targeting.pixel_id || ""}
          onChange={(e) => updateTargeting({ pixel_id: e.target.value })}
          placeholder="ID do Meta Pixel"
          className="w-full rounded-lg border border-gray-300 px-4 py-2.5 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>
    </div>
  );
}
