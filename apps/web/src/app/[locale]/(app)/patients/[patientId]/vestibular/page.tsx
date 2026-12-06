import { Suspense } from "react";

import { VestibularPage } from "@/features/vestibular";

export default async function PatientVestibularPage({
  params,
}: {
  params: Promise<{ patientId: string }>;
}) {
  const { patientId } = await params;
  return (
    <Suspense fallback={null}>
      <VestibularPage patientId={patientId} />
    </Suspense>
  );
}
