"use client";

import { useSearchParams } from "next/navigation";

import { VestibularWorkspace } from "@/features/vestibular/components/VestibularWorkspace";
import { usePathname, useRouter } from "@/lib/i18n/navigation";

export function VestibularPage({ patientId }: { patientId: string }) {
  const params = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();
  const assessmentId = params.get("assessment");
  return (
    <VestibularWorkspace
      patientId={patientId}
      assessmentId={assessmentId}
      onAssessmentChange={(next) => {
        const query = next ? `?assessment=${next}` : "";
        router.replace(`${pathname}${query}`);
      }}
    />
  );
}
