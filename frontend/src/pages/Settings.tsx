/** Pagina de configuracoes — conectar conta Meta, listar contas. */

import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link2, Unlink, ExternalLink, Loader2, CheckCircle } from "lucide-react";
import { accountsApi } from "@/api/client";
import { useAuthStore } from "@/stores/authStore";
import { cn } from "@/lib/utils";

export default function Settings() {
  const { user } = useAuthStore();
  const queryClient = useQueryClient();
  const [isConnecting, setIsConnecting] = useState(false);

  const { data: accounts = [], isLoading } = useQuery({
    queryKey: ["accounts"],
    queryFn: accountsApi.list,
  });

  // Verificar se acabou de conectar (parametro na URL)
  const urlParams = new URLSearchParams(window.location.search);
  const justConnected = urlParams.get("meta_connected") === "true";

  const handleConnectMeta = () => {
    setIsConnecting(true);
    // Redirecionar para o endpoint de OAuth
    const backendUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
    const token = localStorage.getItem("adspilot_token");
    window.location.href = `${backendUrl}/api/v1/auth/meta/authorize?token=${token}`;
  };

  const handleDisconnect = async (accountId: string) => {
    if (confirm("Tem certeza que deseja desconectar esta conta?")) {
      await accountsApi.disconnect(accountId);
      queryClient.invalidateQueries({ queryKey: ["accounts"] });
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Configuracoes</h1>
        <p className="text-sm text-gray-500">Gerencie sua conta e integracoes</p>
      </div>

      {/* Notificacao de sucesso */}
      {justConnected && (
        <div className="flex items-center gap-2 rounded-lg bg-green-50 border border-green-200 p-4">
          <CheckCircle className="h-5 w-5 text-green-600" />
          <p className="text-sm font-medium text-green-800">Conta Meta conectada com sucesso!</p>
        </div>
      )}

      {/* Perfil */}
      <section className="rounded-xl border border-gray-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Perfil</h2>
        <div className="space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-600">Nome</label>
            <p className="text-sm text-gray-900">{user?.full_name || "—"}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-600">Email</label>
            <p className="text-sm text-gray-900">{user?.email}</p>
          </div>
        </div>
      </section>

      {/* Contas Meta */}
      <section className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Contas Meta Ads</h2>
          <button
            onClick={handleConnectMeta}
            disabled={isConnecting}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {isConnecting ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Link2 className="h-4 w-4" />
            )}
            Conectar Conta Meta
          </button>
        </div>

        {isLoading ? (
          <div className="py-8 text-center text-sm text-gray-500">Carregando contas...</div>
        ) : accounts.length === 0 ? (
          <div className="rounded-lg border-2 border-dashed border-gray-200 py-8 text-center">
            <Link2 className="mx-auto h-10 w-10 text-gray-300" />
            <p className="mt-2 text-sm text-gray-500">Nenhuma conta conectada</p>
            <p className="text-xs text-gray-400">
              Conecte sua conta Meta Ads para comecar a criar campanhas
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {accounts.map((account) => (
              <div
                key={account.id}
                className="flex items-center justify-between rounded-lg border border-gray-200 p-4"
              >
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-100">
                    <span className="text-sm font-bold text-blue-700">M</span>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{account.account_name}</p>
                    <p className="text-xs text-gray-500">
                      ID: {account.platform_account_id}
                      {account.page_id && ` · Pagina: ${account.page_id}`}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span
                    className={cn(
                      "rounded-full px-2 py-0.5 text-xs font-medium",
                      account.is_active ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"
                    )}
                  >
                    {account.is_active ? "Ativa" : "Inativa"}
                  </span>
                  <button
                    onClick={() => handleDisconnect(account.id)}
                    className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-500"
                    title="Desconectar"
                  >
                    <Unlink className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
