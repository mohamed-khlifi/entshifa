import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  createVestibularLabResult,
  fetchVestibularLabResults,
  updateVestibularLabResult,
} from "@/features/vestibular/api/vestibular-lab.api";
import type {
  VestibularLabResultCreate,
  VestibularLabResultUpdate,
} from "@/lib/api/generated";
import { queryKeys } from "@/lib/api/query-keys";

export function useVestibularLabResults(patientId: string) {
  return useQuery({
    queryKey: queryKeys.vestibular.labPatient(patientId),
    queryFn: () => fetchVestibularLabResults(patientId),
    enabled: Boolean(patientId),
  });
}

export function useCreateVestibularLabResult(patientId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (body: VestibularLabResultCreate) =>
      createVestibularLabResult(body, crypto.randomUUID()),
    onSuccess: async () => {
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.labPatient(patientId),
      });
    },
  });
}

export function useUpdateVestibularLabResult(patientId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({
      publicId,
      body,
    }: {
      publicId: string;
      body: VestibularLabResultUpdate;
    }) => updateVestibularLabResult(publicId, body),
    onSuccess: async () => {
      await client.invalidateQueries({
        queryKey: queryKeys.vestibular.labPatient(patientId),
      });
    },
  });
}
