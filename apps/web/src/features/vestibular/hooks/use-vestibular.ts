"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { toast } from "sonner";

import {
  createVestibularAssessment,
  fetchVestibularAssessment,
  fetchVestibularAssessments,
  confirmCanalPattern,
  fetchCriteriaChecklists,
  updateVestibularAssessment,
  updateVestibularExam,
} from "@/features/vestibular/api/vestibular.api";
import type {
  CanalPatternConfirm,
  VestibularAssessmentCreate,
  VestibularAssessmentUpdate,
  VestibularExamUpdate,
} from "@/lib/api/generated";
import { ApiError, resolveErrorMessage } from "@/lib/api/errors";
import { queryKeys } from "@/lib/api/query-keys";

function useVestibularErrorToast(): (error: unknown) => void {
  const tErrors = useTranslations("errors");
  return (error: unknown) => {
    const message =
      error instanceof ApiError
        ? resolveErrorMessage(
            error,
            (key) => tErrors(key as Parameters<typeof tErrors>[0]),
            (key) => tErrors.has(key as Parameters<typeof tErrors.has>[0]),
          )
        : tErrors("generic");
    toast.error(message);
  };
}

export function useVestibularAssessments(patientId: string) {
  return useQuery({
    queryKey: queryKeys.vestibular.patient(patientId),
    queryFn: () => fetchVestibularAssessments(patientId),
    staleTime: 30_000,
  });
}

export function useVestibularAssessment(
  patientId: string,
  assessmentId: string | null,
) {
  return useQuery({
    queryKey: queryKeys.vestibular.detail(assessmentId ?? "new"),
    queryFn: () => fetchVestibularAssessment(assessmentId!),
    enabled: assessmentId !== null,
    staleTime: 30_000,
  });
}

export function useVestibularCriteria(assessmentId: string | null) {
  return useQuery({
    queryKey: queryKeys.vestibular.criteria(assessmentId ?? "none"),
    queryFn: () => fetchCriteriaChecklists(assessmentId!),
    enabled: assessmentId !== null,
    staleTime: 30_000,
  });
}

export function useCreateVestibularAssessment(patientId: string) {
  const client = useQueryClient();
  const t = useTranslations("vestibular");
  const onError = useVestibularErrorToast();
  return useMutation({
    mutationFn: ({
      body,
      idempotencyKey,
    }: {
      body: VestibularAssessmentCreate;
      idempotencyKey: string;
    }) => createVestibularAssessment(body, idempotencyKey),
    onSuccess: async () => {
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.patient(patientId),
      });
      toast.success(t("state.saved"));
    },
    onError,
  });
}

export function useUpdateVestibularAssessment(patientId: string) {
  const client = useQueryClient();
  const t = useTranslations("vestibular");
  const onError = useVestibularErrorToast();
  return useMutation({
    mutationFn: ({
      assessmentId,
      body,
    }: {
      assessmentId: string;
      body: VestibularAssessmentUpdate;
    }) => updateVestibularAssessment(assessmentId, body),
    onSuccess: async (data, variables) => {
      client.setQueryData(
        queryKeys.vestibular.detail(variables.assessmentId),
        data,
      );
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.patient(patientId),
      });
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.criteria(variables.assessmentId),
      });
      toast.success(t("state.saved"));
    },
    onError,
  });
}

export function useConfirmCanalPattern(patientId: string) {
  const client = useQueryClient();
  const t = useTranslations("vestibular");
  const onError = useVestibularErrorToast();
  return useMutation({
    mutationFn: ({
      assessmentId,
      body,
    }: {
      assessmentId: string;
      body: CanalPatternConfirm;
    }) => confirmCanalPattern(assessmentId, body),
    onSuccess: async (data, variables) => {
      client.setQueryData(
        queryKeys.vestibular.detail(variables.assessmentId),
        data,
      );
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.patient(patientId),
      });
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.criteria(variables.assessmentId),
      });
      toast.success(t("state.saved"));
    },
    onError,
  });
}

export function useUpdateVestibularExam(patientId: string) {
  const client = useQueryClient();
  const t = useTranslations("vestibular");
  const onError = useVestibularErrorToast();
  return useMutation({
    mutationFn: ({
      assessmentId,
      body,
    }: {
      assessmentId: string;
      body: VestibularExamUpdate;
    }) => updateVestibularExam(assessmentId, body),
    onSuccess: async (data, variables) => {
      client.setQueryData(
        queryKeys.vestibular.detail(variables.assessmentId),
        data,
      );
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.patient(patientId),
      });
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.criteria(variables.assessmentId),
      });
      toast.success(t("state.saved"));
    },
    onError,
  });
}
