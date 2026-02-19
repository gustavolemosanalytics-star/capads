/** React Query hooks para funcionalidades de AI. */

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { aiApi } from "@/api/client";
import type {
  AnalyzePerformanceRequest,
  GenerateVariationsRequest,
  SuggestTargetingRequest,
} from "@/types";

export function useGenerateVariations() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: GenerateVariationsRequest) => aiApi.generateVariations(data),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: ["creatives", variables.campaign_id] });
    },
  });
}

export function useSuggestTargeting() {
  return useMutation({
    mutationFn: (data: SuggestTargetingRequest) => aiApi.suggestTargeting(data),
  });
}

export function useAnalyzePerformance() {
  return useMutation({
    mutationFn: (data: AnalyzePerformanceRequest) => aiApi.analyzePerformance(data),
  });
}
