import { cleanup, render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, describe, expect, it } from "vitest";

import { testIds } from "@/lib/test/test-id";
import vestibularMessages from "../../../../../../packages/i18n-messages/en/vestibular.json";

import { VertigoSummaryCard } from "./VertigoSummaryCard";

describe("VertigoSummaryCard", () => {
  afterEach(() => {
    cleanup();
  });

  it("shows summary text and neuro alert when flagged", () => {
    const view = render(
      <NextIntlClientProvider
        locale="en"
        messages={{ vestibular: vestibularMessages }}
      >
        <VertigoSummaryCard
          summary={{
            text: "Recurrent episodes lasting seconds.",
            engineVersion: "1",
            locale: "en",
            flags: [
              {
                code: "neuro_red_flag_present",
                detail: { met: "true" },
              },
            ],
          }}
          dhi={{
            totalScore: "48",
            severityBand: "moderate",
            completedAt: "2026-06-01T10:00:00Z",
            responseId: "01ARZ3NDEKTSV4RRFFQ69G5FAV",
            subscaleScores: {},
          }}
        />
      </NextIntlClientProvider>,
    );
    expect(view.getByTestId(testIds.vestibular.summaryCard)).toBeTruthy();
    expect(view.getByText("Recurrent episodes lasting seconds.")).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.neuroAlert)).toBeTruthy();
    expect(view.getByTestId(testIds.vestibular.dhiPanel)).toBeTruthy();
  });
});
