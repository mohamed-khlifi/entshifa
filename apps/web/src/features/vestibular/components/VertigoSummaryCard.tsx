"use client";

import { useTranslations } from "next-intl";

import type { DhiSummaryRead, VertigoSummaryRead } from "@/lib/api/generated";
import { testIdProps, testIds } from "@/lib/test/test-id";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type VertigoSummaryCardProps = {
  summary: VertigoSummaryRead;
  dhi: DhiSummaryRead | null;
};

export function VertigoSummaryCard({ summary, dhi }: VertigoSummaryCardProps) {
  const t = useTranslations("vestibular");
  const neuroFlag = summary.flags.find(
    (flag) =>
      flag.code === "neuro_red_flag_present" && flag.detail?.met === "true",
  );
  return (
    <Card {...testIdProps(testIds.vestibular.summaryCard)}>
      <CardHeader>
        <CardTitle>{t("summary.title")}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-base leading-relaxed">{summary.text}</p>
        {neuroFlag ? (
          <p
            className="rounded-md border border-destructive/40 bg-destructive/5 px-3 py-2 text-sm text-destructive"
            {...testIdProps(testIds.vestibular.neuroAlert)}
          >
            {t("alerts.neuroRedFlag")}
          </p>
        ) : null}
        <div {...testIdProps(testIds.vestibular.dhiPanel)}>
          {dhi ? (
            <div className="space-y-1 text-sm text-muted-foreground">
              <p>{t("dhi.total", { score: dhi.totalScore })}</p>
              {dhi.severityBand ? (
                <p>{t("dhi.severity", { band: dhi.severityBand })}</p>
              ) : null}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">{t("dhi.empty")}</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
