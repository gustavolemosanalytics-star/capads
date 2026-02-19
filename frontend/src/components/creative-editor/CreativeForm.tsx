/** Formulario de edicao de criativo. */

import { useState } from "react";
import type { AdCreativeCreate } from "@/types";

const ctaOptions = [
  { value: "LEARN_MORE", label: "Saiba Mais" },
  { value: "SHOP_NOW", label: "Comprar Agora" },
  { value: "SIGN_UP", label: "Cadastre-se" },
  { value: "CONTACT_US", label: "Fale Conosco" },
  { value: "DOWNLOAD", label: "Baixar" },
  { value: "GET_OFFER", label: "Obter Oferta" },
];

interface CreativeFormProps {
  initial?: AdCreativeCreate;
  onSubmit: (data: AdCreativeCreate) => void;
  onCancel?: () => void;
  isLoading?: boolean;
}

export default function CreativeForm({ initial, onSubmit, onCancel, isLoading }: CreativeFormProps) {
  const [form, setForm] = useState<AdCreativeCreate>({
    headline: initial?.headline || "",
    primary_text: initial?.primary_text || "",
    description: initial?.description || "",
    call_to_action: initial?.call_to_action || "LEARN_MORE",
    destination_url: initial?.destination_url || "",
    image_url: initial?.image_url || "",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(form);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Headline</label>
        <input
          type="text"
          maxLength={40}
          value={form.headline}
          onChange={(e) => setForm({ ...form, headline: e.target.value })}
          required
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
        <p className="mt-0.5 text-xs text-gray-400">{form.headline.length}/40</p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Texto principal</label>
        <textarea
          value={form.primary_text}
          onChange={(e) => setForm({ ...form, primary_text: e.target.value })}
          required
          rows={3}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Descricao</label>
        <input
          type="text"
          maxLength={30}
          value={form.description || ""}
          onChange={(e) => setForm({ ...form, description: e.target.value })}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Call to Action</label>
        <select
          value={form.call_to_action}
          onChange={(e) => setForm({ ...form, call_to_action: e.target.value })}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        >
          {ctaOptions.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">URL de destino</label>
        <input
          type="url"
          value={form.destination_url}
          onChange={(e) => setForm({ ...form, destination_url: e.target.value })}
          required
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">URL da imagem</label>
        <input
          type="url"
          value={form.image_url || ""}
          onChange={(e) => setForm({ ...form, image_url: e.target.value })}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        />
      </div>

      <div className="flex gap-3 pt-2">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            Cancelar
          </button>
        )}
        <button
          type="submit"
          disabled={isLoading}
          className="flex-1 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700 disabled:opacity-50"
        >
          {isLoading ? "Salvando..." : "Salvar"}
        </button>
      </div>
    </form>
  );
}
