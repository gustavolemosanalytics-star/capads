/** Step 4 do wizard — Criativos do anuncio. */

import { useState } from "react";
import { Plus, Sparkles, Trash2 } from "lucide-react";
import { useCampaignStore } from "@/stores/campaignStore";
import AdPreview from "@/components/creative-editor/AdPreview";
import type { AdCreativeCreate } from "@/types";

const emptyCreative: AdCreativeCreate = {
  headline: "",
  primary_text: "",
  description: "",
  call_to_action: "LEARN_MORE",
  destination_url: "",
  image_url: "",
};

const ctaOptions = [
  { value: "LEARN_MORE", label: "Saiba Mais" },
  { value: "SHOP_NOW", label: "Comprar Agora" },
  { value: "SIGN_UP", label: "Cadastre-se" },
  { value: "BOOK_TRAVEL", label: "Reservar" },
  { value: "CONTACT_US", label: "Fale Conosco" },
  { value: "DOWNLOAD", label: "Baixar" },
  { value: "GET_OFFER", label: "Obter Oferta" },
];

export default function StepCreatives() {
  const { wizardData, addCreative, removeCreative, updateCreative } = useCampaignStore();
  const [editingIndex, setEditingIndex] = useState<number | null>(
    wizardData.creatives.length === 0 ? null : 0
  );

  const handleAddCreative = () => {
    addCreative({ ...emptyCreative });
    setEditingIndex(wizardData.creatives.length);
  };

  const handleFieldChange = (index: number, field: keyof AdCreativeCreate, value: string) => {
    const current = wizardData.creatives[index];
    if (current) {
      updateCreative(index, { ...current, [field]: value });
    }
  };

  const currentCreative = editingIndex !== null ? wizardData.creatives[editingIndex] : null;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-gray-700">
          Criativos ({wizardData.creatives.length})
        </h3>
        <button
          onClick={handleAddCreative}
          className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700"
        >
          <Plus className="h-4 w-4" />
          Adicionar Criativo
        </button>
      </div>

      {wizardData.creatives.length === 0 ? (
        <div className="rounded-lg border-2 border-dashed border-gray-300 p-12 text-center">
          <p className="text-sm text-gray-500">
            Nenhum criativo adicionado. Clique em "Adicionar Criativo" para comecar.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Lista de criativos */}
          <div className="space-y-3">
            {wizardData.creatives.map((creative, index) => (
              <div
                key={index}
                onClick={() => setEditingIndex(index)}
                className={`cursor-pointer rounded-lg border p-4 transition-all ${
                  editingIndex === index
                    ? "border-primary-500 bg-primary-50"
                    : "border-gray-200 bg-white hover:border-gray-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <p className="truncate text-sm font-medium text-gray-900">
                      {creative.headline || "Sem headline"}
                    </p>
                    <p className="truncate text-xs text-gray-500">
                      {creative.primary_text || "Sem texto principal"}
                    </p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      removeCreative(index);
                      if (editingIndex === index) setEditingIndex(null);
                    }}
                    className="ml-2 rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-500"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Editor do criativo selecionado + preview */}
          {currentCreative && editingIndex !== null && (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Headline (max 40 chars)</label>
                <input
                  type="text"
                  maxLength={40}
                  value={currentCreative.headline}
                  onChange={(e) => handleFieldChange(editingIndex, "headline", e.target.value)}
                  placeholder="Headline do anuncio"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Texto principal</label>
                <textarea
                  value={currentCreative.primary_text}
                  onChange={(e) => handleFieldChange(editingIndex, "primary_text", e.target.value)}
                  placeholder="Texto principal do anuncio"
                  rows={3}
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Descricao (max 30 chars)</label>
                <input
                  type="text"
                  maxLength={30}
                  value={currentCreative.description || ""}
                  onChange={(e) => handleFieldChange(editingIndex, "description", e.target.value)}
                  placeholder="Descricao curta"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">CTA</label>
                <select
                  value={currentCreative.call_to_action || "LEARN_MORE"}
                  onChange={(e) => handleFieldChange(editingIndex, "call_to_action", e.target.value)}
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                >
                  {ctaOptions.map((opt) => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">URL de destino</label>
                <input
                  type="url"
                  value={currentCreative.destination_url}
                  onChange={(e) => handleFieldChange(editingIndex, "destination_url", e.target.value)}
                  placeholder="https://seusite.com/oferta"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">URL da imagem</label>
                <input
                  type="url"
                  value={currentCreative.image_url || ""}
                  onChange={(e) => handleFieldChange(editingIndex, "image_url", e.target.value)}
                  placeholder="https://exemplo.com/imagem.jpg"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
                />
              </div>

              {/* Preview */}
              <AdPreview
                headline={currentCreative.headline}
                primaryText={currentCreative.primary_text}
                imageUrl={currentCreative.image_url || ""}
                ctaLabel={ctaOptions.find((o) => o.value === currentCreative.call_to_action)?.label || "Saiba Mais"}
                destinationUrl={currentCreative.destination_url}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
