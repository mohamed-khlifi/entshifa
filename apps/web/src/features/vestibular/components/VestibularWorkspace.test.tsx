import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, describe, expect, it, vi } from "vitest";

import { testIds } from "@/lib/test/test-id";
import formsMessages from "../../../../../../packages/i18n-messages/en/forms.json";
import vestibularMessages from "../../../../../../packages/i18n-messages/en/vestibular.json";

import { VestibularWorkspace } from "./VestibularWorkspace";

vi.mock("../hooks/use-vestibular", () => ({
  useVestibularAssessments: () => ({
    isLoading: false,
    isError: false,
    data: { items: [], page: { total: 0, limit: 25, offset: 0 } },
  }),
  useVestibularAssessment: () => ({ data: null }),
  useCreateVestibularAssessment: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  useUpdateVestibularAssessment: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  useUpdateVestibularExam: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  useConfirmCanalPattern: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  useVestibularCriteria: () => ({
    isLoading: false,
    isError: false,
    data: null,
  }),
}));

describe("VestibularWorkspace", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders empty state and form controls", () => {
    const view = render(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider
          locale="en"
          messages={{
            vestibular: vestibularMessages,
            forms: formsMessages,
          }}
        >
          <VestibularWorkspace
            patientId="01ARZ3NDEKTSV4RRFFQ69G5FAV"
            assessmentId={null}
            onAssessmentChange={() => undefined}
          />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(view.getByTestId(testIds.vestibular.root)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.empty)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.character)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.triggers)).toBeTruthy();
  });
});
