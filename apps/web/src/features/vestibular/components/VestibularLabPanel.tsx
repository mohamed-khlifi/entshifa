"use client";

import { useMemo, useState } from "react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import {
  useCreateVestibularLabResult,
  useVestibularLabResults,
} from "@/features/vestibular/hooks/use-vestibular-labs";
import type { VestibularLabResultRead } from "@/lib/api/generated";
import { testIdProps, testIds } from "@/lib/test/test-id";

const TEST_TYPES = [
  "caloric",
  "vhit",
  "cvemp",
  "ovemp",
  "posturography",
  "rotary",
] as const;

type LabTestType = (typeof TEST_TYPES)[number];

type VestibularLabPanelProps = {
  patientId: string;
  assessmentPublicId?: string | null;
};

function metricLine(
  row: VestibularLabResultRead,
  t: ReturnType<typeof useTranslations>,
): string[] {
  const lines: string[] = [];
  if (row.unilateralWeaknessPct) {
    lines.push(
      t("metrics.unilateralWeakness", { value: row.unilateralWeaknessPct }),
    );
  }
  if (row.directionalPreponderancePct) {
    lines.push(
      t("metrics.directionalPreponderance", {
        value: row.directionalPreponderancePct,
      }),
    );
  }
  if (row.vempAsymmetryRatioPct) {
    lines.push(
      t("metrics.vempAsymmetry", { value: row.vempAsymmetryRatioPct }),
    );
  }
  if (row.significanceThresholdPct) {
    lines.push(t("metrics.threshold", { value: row.significanceThresholdPct }));
  }
  return lines;
}

export function VestibularLabPanel({
  patientId,
  assessmentPublicId,
}: VestibularLabPanelProps) {
  const t = useTranslations("vestibular.lab");
  const query = useVestibularLabResults(patientId);
  const createMutation = useCreateVestibularLabResult(patientId);
  const [testType, setTestType] = useState<LabTestType>("caloric");
  const [rightWarm, setRightWarm] = useState("20");
  const [rightCool, setRightCool] = useState("10");
  const [leftWarm, setLeftWarm] = useState("5");
  const [leftCool, setLeftCool] = useState("5");
  const [interpretation, setInterpretation] = useState("");

  const rows = useMemo(() => query.data?.items ?? [], [query.data?.items]);

  async function handleSave() {
    const payload =
      testType === "caloric"
        ? {
            rightWarmSpv: Number(rightWarm),
            rightCoolSpv: Number(rightCool),
            leftWarmSpv: Number(leftWarm),
            leftCoolSpv: Number(leftCool),
          }
        : testType === "posturography"
          ? { compositeScore: 70 }
          : testType === "rotary"
            ? { gain: 0.8 }
            : testType === "vhit"
              ? {
                  canals: [
                    {
                      canal: "right_lateral",
                      gain: 0.85,
                      saccadePresent: false,
                    },
                    { canal: "left_lateral", gain: 0.9, saccadePresent: false },
                  ],
                }
              : {
                  right: { present: true, amplitudeUv: 100 },
                  left: { present: true, amplitudeUv: 80 },
                };

    await createMutation.mutateAsync({
      patientPublicId: patientId,
      vestibularAssessmentPublicId: assessmentPublicId ?? undefined,
      testType,
      payload,
      linkLatestAudiogram: true,
      interpretation: interpretation || undefined,
    });
    setInterpretation("");
  }

  return (
    <Card {...testIdProps(testIds.vestibular.labPanel)}>
      <CardHeader>
        <CardTitle>{t("title")}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {query.isLoading ? (
          <p {...testIdProps(testIds.vestibular.labLoading)}>{t("loading")}</p>
        ) : null}
        {query.isError ? (
          <p {...testIdProps(testIds.vestibular.labError)}>
            {t("errors.load")}
          </p>
        ) : null}
        {!query.isLoading && rows.length === 0 ? (
          <p {...testIdProps(testIds.vestibular.labEmpty)}>{t("empty")}</p>
        ) : null}
        {rows.length > 0 ? (
          <ul
            className="space-y-3"
            {...testIdProps(testIds.vestibular.labList)}
          >
            {rows.map((row) => (
              <li
                key={row.publicId}
                className="rounded-md border p-3 text-sm"
                {...testIdProps(testIds.vestibular.labResult(row.publicId))}
              >
                <div className="font-medium">
                  {t(`options.testType.${row.testType}`)}
                </div>
                {metricLine(row, t).map((line) => (
                  <p key={line}>{line}</p>
                ))}
                {row.metricsFlags.length > 0 ? (
                  <p className="mt-1 text-muted-foreground">
                    {t("metrics.flagsTitle")}:{" "}
                    {row.metricsFlags.map((flag) => flag.code).join(", ")}
                  </p>
                ) : null}
              </li>
            ))}
          </ul>
        ) : null}

        <div className="grid gap-3 md:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="vestibular-lab-test-type">
              {t("fields.testType")}
            </Label>
            <Select
              id="vestibular-lab-test-type"
              value={testType}
              onChange={(event) =>
                setTestType(event.target.value as LabTestType)
              }
              {...testIdProps(testIds.vestibular.labTestType)}
            >
              {TEST_TYPES.map((code) => (
                <option key={code} value={code}>
                  {t(`options.testType.${code}`)}
                </option>
              ))}
            </Select>
          </div>
        </div>

        {testType === "caloric" ? (
          <div className="grid gap-3 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="lab-rw">{t("fields.rightWarmSpv")}</Label>
              <Input
                id="lab-rw"
                inputMode="decimal"
                value={rightWarm}
                onChange={(event) => setRightWarm(event.target.value)}
                {...testIdProps(testIds.vestibular.labCaloricRightWarm)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="lab-rc">{t("fields.rightCoolSpv")}</Label>
              <Input
                id="lab-rc"
                inputMode="decimal"
                value={rightCool}
                onChange={(event) => setRightCool(event.target.value)}
                {...testIdProps(testIds.vestibular.labCaloricRightCool)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="lab-lw">{t("fields.leftWarmSpv")}</Label>
              <Input
                id="lab-lw"
                inputMode="decimal"
                value={leftWarm}
                onChange={(event) => setLeftWarm(event.target.value)}
                {...testIdProps(testIds.vestibular.labCaloricLeftWarm)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="lab-lc">{t("fields.leftCoolSpv")}</Label>
              <Input
                id="lab-lc"
                inputMode="decimal"
                value={leftCool}
                onChange={(event) => setLeftCool(event.target.value)}
                {...testIdProps(testIds.vestibular.labCaloricLeftCool)}
              />
            </div>
          </div>
        ) : null}

        <div className="space-y-2">
          <Label htmlFor="lab-interpretation">
            {t("fields.interpretation")}
          </Label>
          <Input
            id="lab-interpretation"
            value={interpretation}
            onChange={(event) => setInterpretation(event.target.value)}
            {...testIdProps(testIds.vestibular.labInterpretation)}
          />
        </div>

        <Button
          type="button"
          disabled={createMutation.isPending}
          onClick={() => void handleSave()}
          {...testIdProps(testIds.vestibular.labSave)}
        >
          {t("actions.save")}
        </Button>
      </CardContent>
    </Card>
  );
}
