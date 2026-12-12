import { apiFetch } from "@/lib/api/client";
import type {
  PageSchemaVestibularAssessmentRead,
  VestibularAssessmentCreate,
  VestibularAssessmentRead,
  VestibularAssessmentUpdate,
  CanalPatternConfirm,
  VestibularExamUpdate,
  CriteriaChecklistsResponse,
} from "@/lib/api/generated";

export async function fetchVestibularAssessments(
  patientId: string,
  encounterId?: string,
): Promise<PageSchemaVestibularAssessmentRead> {
  const params = new URLSearchParams();
  if (encounterId) {
    params.set("encounter_id", encounterId);
  }
  const query = params.size ? `?${params.toString()}` : "";
  return apiFetch<PageSchemaVestibularAssessmentRead>(
    `/api/v1/patients/${encodeURIComponent(patientId)}/vestibular-assessments${query}`,
  );
}

export async function fetchVestibularAssessment(
  assessmentId: string,
): Promise<VestibularAssessmentRead> {
  return apiFetch<VestibularAssessmentRead>(
    `/api/v1/vestibular-assessments/${encodeURIComponent(assessmentId)}`,
  );
}

export async function fetchCriteriaChecklists(
  assessmentId: string,
): Promise<CriteriaChecklistsResponse> {
  return apiFetch<CriteriaChecklistsResponse>(
    `/api/v1/vestibular-assessments/${encodeURIComponent(assessmentId)}/criteria-checklists`,
  );
}

export async function createVestibularAssessment(
  body: VestibularAssessmentCreate,
  idempotencyKey: string,
): Promise<VestibularAssessmentRead> {
  return apiFetch<VestibularAssessmentRead>("/api/v1/vestibular-assessments", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify(body),
  });
}

export async function confirmCanalPattern(
  assessmentId: string,
  body: CanalPatternConfirm,
): Promise<VestibularAssessmentRead> {
  return apiFetch<VestibularAssessmentRead>(
    `/api/v1/vestibular-assessments/${encodeURIComponent(assessmentId)}/canal-pattern/confirm`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
  );
}

export async function updateVestibularExam(
  assessmentId: string,
  body: VestibularExamUpdate,
): Promise<VestibularAssessmentRead> {
  return apiFetch<VestibularAssessmentRead>(
    `/api/v1/vestibular-assessments/${encodeURIComponent(assessmentId)}/exam`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
  );
}
export async function updateVestibularAssessment(
  assessmentId: string,
  body: VestibularAssessmentUpdate,
): Promise<VestibularAssessmentRead> {
  return apiFetch<VestibularAssessmentRead>(
    `/api/v1/vestibular-assessments/${encodeURIComponent(assessmentId)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
  );
}
