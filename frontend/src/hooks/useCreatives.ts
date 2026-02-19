/** React Query hooks para criativos. */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { creativesApi } from "@/api/client";
import type { AdCreativeCreate } from "@/types";

export function useCreatives(campaignId: string) {
  return useQuery({
    queryKey: ["creatives", campaignId],
    queryFn: () => creativesApi.list(campaignId),
    enabled: !!campaignId,
  });
}

export function useCreateCreative() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ campaignId, data }: { campaignId: string; data: AdCreativeCreate }) =>
      creativesApi.create(campaignId, data),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: ["creatives", variables.campaignId] });
    },
  });
}

export function useUpdateCreative() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ creativeId, data }: { creativeId: string; data: Partial<AdCreativeCreate> }) =>
      creativesApi.update(creativeId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["creatives"] });
    },
  });
}

export function useApproveCreative() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (creativeId: string) => creativesApi.approve(creativeId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["creatives"] });
    },
  });
}

export function useDeleteCreative() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (creativeId: string) => creativesApi.delete(creativeId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["creatives"] });
    },
  });
}
