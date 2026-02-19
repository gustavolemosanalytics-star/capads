/** Pagina de criacao de campanha com wizard multi-step. */

import { useNavigate } from "react-router-dom";
import { cn } from "@/lib/utils";
import { useCampaignStore } from "@/stores/campaignStore";
import { useCreateCampaign, usePublishCampaign } from "@/hooks/useCampaigns";
import { useCreateCreative } from "@/hooks/useCreatives";
import StepObjective from "@/components/campaign-wizard/StepObjective";
import StepBudget from "@/components/campaign-wizard/StepBudget";
import StepTargeting from "@/components/campaign-wizard/StepTargeting";
import StepCreatives from "@/components/campaign-wizard/StepCreatives";
import StepReview from "@/components/campaign-wizard/StepReview";
import type { CampaignObjective } from "@/types";

const steps = [
  { label: "Objetivo", component: StepObjective },
  { label: "Orcamento", component: StepBudget },
  { label: "Segmentacao", component: StepTargeting },
  { label: "Criativos", component: StepCreatives },
  { label: "Revisao", component: null },
];

export default function CampaignCreate() {
  const navigate = useNavigate();
  const { currentStep, wizardData, setStep, nextStep, prevStep, resetWizard } = useCampaignStore();
  const createCampaign = useCreateCampaign();
  const publishCampaign = usePublishCampaign();
  const createCreative = useCreateCreative();

  const saveCampaign = async (shouldPublish: boolean) => {
    // Criar campanha
    const campaign = await createCampaign.mutateAsync({
      ad_account_id: wizardData.ad_account_id,
      name: wizardData.name,
      objective: wizardData.objective as CampaignObjective,
      daily_budget: wizardData.daily_budget,
      start_date: wizardData.start_date,
      end_date: wizardData.end_date || undefined,
      targeting: wizardData.targeting,
    });

    // Criar cada criativo
    for (const creative of wizardData.creatives) {
      await createCreative.mutateAsync({
        campaignId: campaign.id,
        data: creative,
      });
    }

    // Publicar se solicitado
    if (shouldPublish) {
      await publishCampaign.mutateAsync(campaign.id);
    }

    resetWizard();
    navigate(`/campaigns/${campaign.id}`);
  };

  const StepComponent = steps[currentStep]?.component;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Nova Campanha</h1>
        <p className="text-sm text-gray-500">Configure sua campanha passo a passo</p>
      </div>

      {/* Progress bar */}
      <div className="flex items-center gap-1">
        {steps.map((step, i) => (
          <div key={step.label} className="flex flex-1 items-center">
            <button
              onClick={() => setStep(i)}
              className={cn(
                "flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors w-full",
                i === currentStep
                  ? "bg-primary-50 text-primary-700"
                  : i < currentStep
                  ? "text-green-700"
                  : "text-gray-400"
              )}
            >
              <span
                className={cn(
                  "flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold",
                  i === currentStep
                    ? "bg-primary-600 text-white"
                    : i < currentStep
                    ? "bg-green-500 text-white"
                    : "bg-gray-200 text-gray-500"
                )}
              >
                {i < currentStep ? "\u2713" : i + 1}
              </span>
              <span className="hidden sm:inline">{step.label}</span>
            </button>
            {i < steps.length - 1 && (
              <div className={cn("h-px flex-1", i < currentStep ? "bg-green-300" : "bg-gray-200")} />
            )}
          </div>
        ))}
      </div>

      {/* Conteudo do step */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        {currentStep === 4 ? (
          <StepReview
            onPublish={() => saveCampaign(true)}
            onSaveDraft={() => saveCampaign(false)}
            isPublishing={publishCampaign.isPending || createCampaign.isPending}
            isSaving={createCampaign.isPending}
          />
        ) : StepComponent ? (
          <StepComponent />
        ) : null}
      </div>

      {/* Navegacao */}
      {currentStep < 4 && (
        <div className="flex justify-between">
          <button
            onClick={prevStep}
            disabled={currentStep === 0}
            className="rounded-lg border border-gray-300 px-6 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            Voltar
          </button>
          <button
            onClick={nextStep}
            className="rounded-lg bg-primary-600 px-6 py-2.5 text-sm font-medium text-white hover:bg-primary-700"
          >
            Proximo
          </button>
        </div>
      )}
    </div>
  );
}
