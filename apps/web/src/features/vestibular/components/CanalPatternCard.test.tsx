import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { VestibularAssessmentRead } from "@/lib/api/generated";
import { testIds } from "@/lib/test/test-id";
import vestibularMessages from "../../../../../../packages/i18n-messages/en/vestibular.json";

import { CanalPatternCard } from "./CanalPatternCard";

const mutateAsync = vi.fn();

vi.mock("../hooks/use-vestibular", () => ({
  useConfirmCanalPattern: () => ({
    mutateAsync,
    isPending: false,
  }),
}));

function assessmentStub(): VestibularAssessmentRead {
  return {
    publicId: "01ARZ3NDEKTSV4RRFFQ69G5FAV",
    patientId: "01ARZ3NDEKTSV4RRFFQ69G5FAW",
    encounterId: null,
    performedAt: "2026-06-15T09:00:00Z",
    performedById: "01ARZ3NDEKTSV4RRFFQ69G5FAX",
    character: "spinning",
    timingPattern: "recurrent",
    episodeDuration: "seconds",
    firstEpisodeOnsetDate: null,
    currentEpisodeOnsetDate: null,
    triggers: ["head_position"],
    auditorySymptoms: [],
    neuroSymptoms: [],
    migraineFeatures: [],
    associatedFeatures: [],
    cardiovascularHistory: [],
    dhi: null,
    summary: {
      text: "summary",
      locale: "en",
      engineVersion: "1.0.0",
      flags: [],
    },
    hints: { text: "hints", locale: "en", engineVersion: "1.0.0" },
    spontaneousNystagmusPresent: null,
    spontaneousNystagmusDirection: null,
    spontaneousBeatingDirection: null,
    fixationRemoved: null,
    nystagmusDegree: null,
    gazeNystagmus: [],
    hitRight: null,
    hitLeft: null,
    skew: null,
    headShaking: null,
    rombergEyesOpen: null,
    rombergEyesClosed: null,
    rombergSharpened: null,
    gaitTandem: null,
    fukuda: null,
    unterberger: null,
    cerebellarSigns: [],
    dixHallpikeNeckContraindication: null,
    fistulaTest: null,
    orthostaticBp: null,
    positionalTests: [],
    rollStrongerSide: null,
    canalPattern: {
      suggestedPattern: "posterior_right",
      suggestedText: "Pattern consistent with right posterior canal",
      confirmedPattern: null,
      confirmedText: null,
      confirmedById: null,
      confirmedAt: null,
      isOverridden: false,
      locale: "en",
      engineVersion: "1.0.0",
      reference: "ref",
      flags: [],
    },
    version: 1,
    createdAt: "2026-06-15T09:00:00Z",
    updatedAt: "2026-06-15T09:00:00Z",
  };
}

describe("CanalPatternCard", () => {
  afterEach(() => {
    cleanup();
    mutateAsync.mockReset();
  });

  it("shows suggested pattern and confirm control", () => {
    const view = render(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider
          locale="en"
          messages={{ vestibular: vestibularMessages }}
        >
          <CanalPatternCard
            patientId="01ARZ3NDEKTSV4RRFFQ69G5FAW"
            assessment={assessmentStub()}
            onConflict={() => undefined}
          />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(view.getByTestId(testIds.vestibular.canalPattern)).toBeTruthy();
    expect(
      view.getByTestId(testIds.vestibular.canalPatternSuggested),
    ).toBeTruthy();
    expect(
      view.getByTestId(testIds.vestibular.canalPatternConfirm),
    ).toBeTruthy();
  });

  it("renders nothing when suggestion is absent", () => {
    const empty = assessmentStub();
    empty.canalPattern = {
      ...empty.canalPattern,
      suggestedPattern: null,
      suggestedText: null,
    };
    const view = render(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider
          locale="en"
          messages={{ vestibular: vestibularMessages }}
        >
          <CanalPatternCard
            patientId="01ARZ3NDEKTSV4RRFFQ69G5FAW"
            assessment={empty}
            onConflict={() => undefined}
          />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(view.queryByTestId(testIds.vestibular.canalPattern)).toBeNull();
  });
});
