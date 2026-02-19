/** Componente de preview visual de um anuncio no feed do Facebook/Instagram. */

import { ThumbsUp, MessageCircle, Share2 } from "lucide-react";

interface AdPreviewProps {
  headline: string;
  primaryText: string;
  imageUrl: string;
  ctaLabel: string;
  destinationUrl: string;
}

export default function AdPreview({
  headline,
  primaryText,
  imageUrl,
  ctaLabel,
  destinationUrl,
}: AdPreviewProps) {
  const displayUrl = destinationUrl
    ? new URL(destinationUrl.startsWith("http") ? destinationUrl : `https://${destinationUrl}`).hostname
    : "seusite.com";

  return (
    <div className="rounded-xl border border-gray-200 bg-white shadow-sm overflow-hidden max-w-sm">
      {/* Header do post */}
      <div className="flex items-center gap-3 px-4 pt-3 pb-2">
        <div className="h-10 w-10 rounded-full bg-gradient-to-br from-primary-400 to-primary-600" />
        <div>
          <p className="text-sm font-semibold text-gray-900">Sua Empresa</p>
          <p className="text-xs text-gray-500">Patrocinado</p>
        </div>
      </div>

      {/* Texto do anuncio */}
      <div className="px-4 pb-3">
        <p className="text-sm text-gray-800 line-clamp-3">
          {primaryText || "Texto principal do anuncio aparecera aqui..."}
        </p>
      </div>

      {/* Imagem */}
      <div className="aspect-square w-full bg-gray-100 flex items-center justify-center">
        {imageUrl ? (
          <img src={imageUrl} alt="Preview" className="h-full w-full object-cover" />
        ) : (
          <div className="flex flex-col items-center gap-2 text-gray-400">
            <svg className="h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            <span className="text-xs">Imagem do anuncio</span>
          </div>
        )}
      </div>

      {/* CTA section */}
      <div className="flex items-center justify-between border-t border-gray-100 px-4 py-3">
        <div className="flex-1 min-w-0">
          <p className="truncate text-xs text-gray-500 uppercase">{displayUrl}</p>
          <p className="truncate text-sm font-semibold text-gray-900">
            {headline || "Headline do anuncio"}
          </p>
        </div>
        <button className="ml-3 shrink-0 rounded-lg bg-gray-200 px-4 py-2 text-sm font-semibold text-gray-800">
          {ctaLabel}
        </button>
      </div>

      {/* Acoes */}
      <div className="flex items-center justify-around border-t border-gray-100 px-4 py-2">
        <button className="flex items-center gap-1.5 text-xs text-gray-500">
          <ThumbsUp className="h-4 w-4" /> Curtir
        </button>
        <button className="flex items-center gap-1.5 text-xs text-gray-500">
          <MessageCircle className="h-4 w-4" /> Comentar
        </button>
        <button className="flex items-center gap-1.5 text-xs text-gray-500">
          <Share2 className="h-4 w-4" /> Compartilhar
        </button>
      </div>
    </div>
  );
}
