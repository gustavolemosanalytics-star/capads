/** Store Zustand para estado do wizard de criacao de campanha. */

import { create } from "zustand";
import type { AdCreativeCreate, CampaignObjective, Targeting, WizardData } from "@/types";

const initialWizardData: WizardData = {
  name: "",
  objective: "",
  ad_account_id: "",
  daily_budget: 50,
  start_date: "",
  end_date: "",
  targeting: {
    age_min: 18,
    age_max: 65,
    genders: ["male", "female"],
    locations: ["BR"],
    interests: [],
    placements: ["facebook_feed", "instagram_feed", "instagram_stories"],
    optimization_goal: "OFFSITE_CONVERSIONS",
  },
  creatives: [],
};

interface CampaignStore {
  currentStep: number;
  wizardData: WizardData;
  setStep: (step: number) => void;
  nextStep: () => void;
  prevStep: () => void;
  updateWizard: (data: Partial<WizardData>) => void;
  updateTargeting: (targeting: Partial<Targeting>) => void;
  addCreative: (creative: AdCreativeCreate) => void;
  removeCreative: (index: number) => void;
  updateCreative: (index: number, creative: AdCreativeCreate) => void;
  resetWizard: () => void;
}

export const useCampaignStore = create<CampaignStore>((set) => ({
  currentStep: 0,
  wizardData: { ...initialWizardData },

  setStep: (step) => set({ currentStep: step }),

  nextStep: () => set((state) => ({ currentStep: Math.min(state.currentStep + 1, 4) })),

  prevStep: () => set((state) => ({ currentStep: Math.max(state.currentStep - 1, 0) })),

  updateWizard: (data) =>
    set((state) => ({
      wizardData: { ...state.wizardData, ...data },
    })),

  updateTargeting: (targeting) =>
    set((state) => ({
      wizardData: {
        ...state.wizardData,
        targeting: { ...state.wizardData.targeting, ...targeting },
      },
    })),

  addCreative: (creative) =>
    set((state) => ({
      wizardData: {
        ...state.wizardData,
        creatives: [...state.wizardData.creatives, creative],
      },
    })),

  removeCreative: (index) =>
    set((state) => ({
      wizardData: {
        ...state.wizardData,
        creatives: state.wizardData.creatives.filter((_, i) => i !== index),
      },
    })),

  updateCreative: (index, creative) =>
    set((state) => ({
      wizardData: {
        ...state.wizardData,
        creatives: state.wizardData.creatives.map((c, i) => (i === index ? creative : c)),
      },
    })),

  resetWizard: () => set({ currentStep: 0, wizardData: { ...initialWizardData } }),
}));
