import { apiFetch } from "@/lib/api/client";
import type {
  PageSchemaVestibularLabResultRead,
  VestibularLabResultCreate,
  VestibularLabResultRead,
  VestibularLabResultUpdate,
} from "@/lib/api/generated";

export async function fetchVestibularLabResults(
  patientId: string,
  options?: { encounterId?: string; testType?: string },
): Promise<PageSchemaVestibularLabResultRead> {
  const params = new URLSearchParams();
  if (options?.encounterId) {
    params.set("encounter_id", options.encounterId);
  }
  if (options?.testType) {
    params.set("test_type", options.testType);
  }
  const query = params.size ? `?${params.toString()}` : "";
  return apiFetch<PageSchemaVestibularLabResultRead>(
    `/api/v1/patients/${encodeURIComponent(patientId)}/vestibular-lab-results${query}`,
  );
}

export async function createVestibularLabResult(
  body: VestibularLabResultCreate,
  idempotencyKey: string,
): Promise<VestibularLabResultRead> {
  return apiFetch<VestibularLabResultRead>("/api/v1/vestibular-lab-results", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify(body),
  });
}

export async function updateVestibularLabResult(
  publicId: string,
  body: VestibularLabResultUpdate,
): Promise<VestibularLabResultRead> {
  return apiFetch<VestibularLabResultRead>(
    `/api/v1/vestibular-lab-results/${encodeURIComponent(publicId)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
  );
}
