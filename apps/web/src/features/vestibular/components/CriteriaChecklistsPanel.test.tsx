import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, describe, expect, it, vi } from "vitest";

import { testIds } from "@/lib/test/test-id";
import vestibularMessages from "../../../../../../packages/i18n-messages/en/vestibular.json";

import { CriteriaChecklistsPanel } from "./CriteriaChecklistsPanel";

const sample = {
  assessmentId: "01ARZ3NDEKTSV4RRFFQ69G5FAV",
  locale: "en",
  engineVersion: "1.0.0",
  reference: "ref",
  checklists: [
    {
      code: "bppv_posterior",
      title: "BPPV posterior",
      criteriaVersion: "barany-2015-2022",
      publicationYear: 2015,
      citation: "von Brevern et al.",
      documentedCount: 1,
      missingCount: 1,
      clinicianReviewCount: 0,
      items: [
        {
          itemCode: "positional_vertigo",
          position: 1,
          text: "Brief positional vertigo",
          status: "documented",
          missingHint: null,
        },
        {
          itemCode: "posterior_pattern",
          position: 2,
          text: "Posterior pattern",
          status: "missing",
          missingHint: "posterior_canal_pattern",
        },
      ],
    },
  ],
};

vi.mock("../hooks/use-vestibular", () => ({
  useVestibularCriteria: () => ({
    isLoading: false,
    isError: false,
    data: sample,
  }),
}));

describe("CriteriaChecklistsPanel", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders checklists by test id", () => {
    const view = render(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider
          locale="en"
          messages={{ vestibular: vestibularMessages }}
        >
          <CriteriaChecklistsPanel assessmentId="01ARZ3NDEKTSV4RRFFQ69G5FAV" />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(
      view.getByTestId(testIds.vestibular.criteriaChecklists),
    ).toBeTruthy();
    expect(
      view.getByTestId(testIds.vestibular.criteriaChecklist("bppv_posterior")),
    ).toBeTruthy();
    expect(
      view.getByTestId(
        testIds.vestibular.criteriaItem("bppv_posterior", "positional_vertigo"),
      ),
    ).toBeTruthy();
  });
});
