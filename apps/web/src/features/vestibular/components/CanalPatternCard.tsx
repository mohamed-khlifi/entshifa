"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { useConfirmCanalPattern } from "@/features/vestibular/hooks/use-vestibular";
import { ApiError } from "@/lib/api/errors";
import type { VestibularAssessmentRead } from "@/lib/api/generated";
import { testIdProps, testIds } from "@/lib/test/test-id";

const CONFIRMABLE_PATTERNS = [
  "no_positional_nystagmus",
  "posterior_right",
  "posterior_left",
  "posterior_bilateral",
  "horizontal_geotropic_right",
  "horizontal_geotropic_left",
  "horizontal_geotropic_indeterminate",
  "horizontal_apogeotropic_right",
  "horizontal_apogeotropic_left",
  "horizontal_apogeotropic_indeterminate",
  "anterior_downbeating",
  "multicanal",
  "indeterminate",
] as const;

export function CanalPatternCard({
  patientId,
  assessment,
  onConflict,
}: {
  patientId: string;
  assessment: VestibularAssessmentRead;
  onConflict: () => void;
}) {
  const t = useTranslations("vestibular");
  const confirm = useConfirmCanalPattern(patientId);
  const pattern = assessment.canalPattern;
  const [overrideCode, setOverrideCode] = useState("indeterminate");

  if (!pattern.suggestedPattern) {
    return null;
  }

  return (
    <div
      className="space-y-3 rounded-lg border border-border bg-muted/30 p-3"
      {...testIdProps(testIds.vestibular.canalPattern)}
    >
      <p className="text-sm font-medium">{t("canalPattern.title")}</p>
      <div {...testIdProps(testIds.vestibular.canalPatternSuggested)}>
        <p className="text-xs font-medium text-muted-foreground">
          {t("canalPattern.suggested")}
        </p>
        <p className="text-sm leading-relaxed">
          {pattern.suggestedText ?? pattern.suggestedPattern}
        </p>
      </div>
      {pattern.flags.length > 0 ? (
        <div>
          <p className="text-xs font-medium text-muted-foreground">
            {t("canalPattern.flagsTitle")}
          </p>
          <ul className="list-inside list-disc text-sm">
            {pattern.flags.map((flag) => (
              <li key={flag.code}>
                {t.has(`canalPattern.flags.${flag.code}`)
                  ? t(`canalPattern.flags.${flag.code}`)
                  : flag.code}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {pattern.confirmedText ? (
        <div {...testIdProps(testIds.vestibular.canalPatternConfirmed)}>
          <p className="text-xs font-medium text-muted-foreground">
            {pattern.isOverridden
              ? t("canalPattern.overridden")
              : t("canalPattern.confirmed")}
          </p>
          <p className="text-sm leading-relaxed">{pattern.confirmedText}</p>
        </div>
      ) : null}
      <div className="flex flex-wrap gap-2">
        <Button
          type="button"
          size="sm"
          disabled={confirm.isPending || !pattern.suggestedPattern}
          {...testIdProps(testIds.vestibular.canalPatternConfirm)}
          onClick={() => {
            void confirm
              .mutateAsync({
                assessmentId: assessment.publicId,
                body: {
                  version: assessment.version,
                  confirmedPattern: pattern.suggestedPattern!,
                },
              })
              .catch((error: unknown) => {
                if (
                  error instanceof ApiError &&
                  error.code === "vestibular.version_conflict"
                ) {
                  onConflict();
                }
              });
          }}
        >
          {t("canalPattern.confirmSuggested")}
        </Button>
      </div>
      <label className="block space-y-1 text-sm">
        {t("canalPattern.selectPattern")}
        <select
          className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
          value={overrideCode}
          onChange={(event) => setOverrideCode(event.target.value)}
          {...testIdProps(testIds.vestibular.canalPatternOverrideSelect)}
        >
          {CONFIRMABLE_PATTERNS.map((code) => (
            <option key={code} value={code}>
              {t(`canalPattern.patterns.${code}`)}
            </option>
          ))}
        </select>
      </label>
      <Button
        type="button"
        variant="secondary"
        size="sm"
        disabled={confirm.isPending}
        {...testIdProps(testIds.vestibular.canalPatternOverrideSubmit)}
        onClick={() => {
          void confirm
            .mutateAsync({
              assessmentId: assessment.publicId,
              body: {
                version: assessment.version,
                confirmedPattern: overrideCode,
              },
            })
            .catch((error: unknown) => {
              if (
                error instanceof ApiError &&
                error.code === "vestibular.version_conflict"
              ) {
                onConflict();
              }
            });
        }}
      >
        {t("canalPattern.submitOverride")}
      </Button>
    </div>
  );
}
