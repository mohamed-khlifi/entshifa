import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, describe, expect, it, vi } from "vitest";

import { testIds } from "@/lib/test/test-id";
import vestibularMessages from "../../../../../../packages/i18n-messages/en/vestibular.json";

import { VestibularLabPanel } from "./VestibularLabPanel";

vi.mock("../hooks/use-vestibular-labs", () => ({
  useVestibularLabResults: () => ({
    isLoading: false,
    isError: false,
    data: {
      items: [
        {
          publicId: "01JP1A00000000000000000001",
          testType: "caloric",
          unilateralWeaknessPct: "50.00",
          directionalPreponderancePct: "25.00",
          vempAsymmetryRatioPct: null,
          significanceThresholdPct: "25.00",
          metricsFlags: [
            {
              code: "unilateral_weakness_significant",
              detail: { met: "true" },
            },
          ],
        },
      ],
    },
  }),
  useCreateVestibularLabResult: () => ({
    isPending: false,
    mutateAsync: vi.fn(),
  }),
  useUpdateVestibularLabResult: () => ({
    isPending: false,
    mutateAsync: vi.fn(),
  }),
}));

describe("VestibularLabPanel", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders lab list and form controls by test id", () => {
    const view = render(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider
          locale="en"
          messages={{ vestibular: vestibularMessages }}
        >
          <VestibularLabPanel patientId="01JP1A00000000000000000002" />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(view.getByTestId(testIds.vestibular.labPanel)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.labList)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.labTestType)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.labSave)).toBeTruthy();
  });
});
