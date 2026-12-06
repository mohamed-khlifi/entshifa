"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useUpdateVestibularExam } from "@/features/vestibular/hooks/use-vestibular";
import { ApiError } from "@/lib/api/errors";
import type { VestibularAssessmentRead } from "@/lib/api/generated";
import { testIdProps, testIds } from "@/lib/test/test-id";

const HIT = ["no_saccade", "overt", "covert"] as const;
const PRESENT = ["absent", "present"] as const;
const DIRECTIONS = ["horizontal", "vertical", "torsional", "mixed"] as const;

type PositionalDraft = {
  test: "dix_hallpike" | "roll";
  sideTested: "right" | "left";
  nystagmusPresent: boolean;
  direction: string;
  latencyS: string;
  durationS: string;
  fatigable: boolean;
  reversalOnSitting: boolean;
};

function emptyPositional(
  test: PositionalDraft["test"],
  side: PositionalDraft["sideTested"],
): PositionalDraft {
  return {
    test,
    sideTested: side,
    nystagmusPresent: false,
    direction: "",
    latencyS: "",
    durationS: "",
    fatigable: false,
    reversalOnSitting: false,
  };
}

export function VestibularExamPanel({
  patientId,
  assessment,
}: {
  patientId: string;
  assessment: VestibularAssessmentRead;
}) {
  const t = useTranslations("vestibular");
  const save = useUpdateVestibularExam(patientId);
  const [hitRight, setHitRight] = useState(assessment.hitRight ?? "");
  const [hitLeft, setHitLeft] = useState(assessment.hitLeft ?? "");
  const [skew, setSkew] = useState(assessment.skew ?? "");
  const [spontaneous, setSpontaneous] = useState(
    assessment.spontaneousNystagmusPresent ?? "",
  );
  const [direction, setDirection] = useState(
    assessment.spontaneousNystagmusDirection ?? "",
  );
  const [neck, setNeck] = useState(
    assessment.dixHallpikeNeckContraindication === true,
  );
  const [rows, setRows] = useState<PositionalDraft[]>(() =>
    seedRows(assessment),
  );
  const [conflict, setConflict] = useState(false);

  useEffect(() => {
    setHitRight(assessment.hitRight ?? "");
    setHitLeft(assessment.hitLeft ?? "");
    setSkew(assessment.skew ?? "");
    setSpontaneous(assessment.spontaneousNystagmusPresent ?? "");
    setDirection(assessment.spontaneousNystagmusDirection ?? "");
    setNeck(assessment.dixHallpikeNeckContraindication === true);
    setRows(seedRows(assessment));
    setConflict(false);
  }, [assessment]);

  return (
    <Card {...testIdProps(testIds.vestibular.exam)}>
      <CardHeader>
        <CardTitle>{t("exam.title")}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div {...testIdProps(testIds.vestibular.hints)}>
          <p className="text-sm font-medium">{t("exam.hintsTitle")}</p>
          <p className="text-sm leading-relaxed">{assessment.hints.text}</p>
        </div>
        {conflict ? (
          <p {...testIdProps(testIds.vestibular.conflict)}>
            {t("alerts.versionConflict")}
          </p>
        ) : null}
        <label className="block space-y-1 text-sm">
          {t("exam.fields.hitRight")}
          <select
            className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
            value={hitRight}
            onChange={(event) => setHitRight(event.target.value)}
            {...testIdProps(testIds.vestibular.hitRight)}
          >
            <option value="" />
            {HIT.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="block space-y-1 text-sm">
          {t("exam.fields.hitLeft")}
          <select
            className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
            value={hitLeft}
            onChange={(event) => setHitLeft(event.target.value)}
          >
            <option value="" />
            {HIT.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="block space-y-1 text-sm">
          {t("exam.fields.skew")}
          <select
            className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
            value={skew}
            onChange={(event) => setSkew(event.target.value)}
            {...testIdProps(testIds.vestibular.skew)}
          >
            <option value="" />
            {PRESENT.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="block space-y-1 text-sm">
          {t("exam.fields.spontaneous")}
          <select
            className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
            value={spontaneous}
            onChange={(event) => setSpontaneous(event.target.value)}
          >
            <option value="" />
            {PRESENT.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="block space-y-1 text-sm">
          {t("exam.fields.direction")}
          <select
            className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
            value={direction}
            onChange={(event) => setDirection(event.target.value)}
          >
            <option value="" />
            {DIRECTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={neck}
            onChange={(event) => setNeck(event.target.checked)}
          />
          {t("exam.fields.neck")}
        </label>
        <div {...testIdProps(testIds.vestibular.positional)}>
          <p className="text-sm font-medium">{t("positional.title")}</p>
          {rows.map((row, index) => (
            <div
              key={`${row.test}-${row.sideTested}`}
              className="mt-3 grid gap-2"
            >
              <p className="text-sm">
                {row.test} {row.sideTested}
              </p>
              <label className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={row.nystagmusPresent}
                  onChange={(event) =>
                    setRows((current) =>
                      current.map((item, itemIndex) =>
                        itemIndex === index
                          ? { ...item, nystagmusPresent: event.target.checked }
                          : item,
                      ),
                    )
                  }
                />
                {t("positional.nystagmus")}
              </label>
              <label className="space-y-1 text-sm">
                {t("positional.latency")}
                <Input
                  inputMode="numeric"
                  value={row.latencyS}
                  onChange={(event) =>
                    setRows((current) =>
                      current.map((item, itemIndex) =>
                        itemIndex === index
                          ? { ...item, latencyS: event.target.value }
                          : item,
                      ),
                    )
                  }
                />
              </label>
              <label className="space-y-1 text-sm">
                {t("positional.duration")}
                <Input
                  inputMode="numeric"
                  value={row.durationS}
                  onChange={(event) =>
                    setRows((current) =>
                      current.map((item, itemIndex) =>
                        itemIndex === index
                          ? { ...item, durationS: event.target.value }
                          : item,
                      ),
                    )
                  }
                />
              </label>
            </div>
          ))}
        </div>
        <Button
          type="button"
          disabled={save.isPending}
          {...testIdProps(testIds.vestibular.saveExam)}
          onClick={() => {
            void save
              .mutateAsync({
                assessmentId: assessment.publicId,
                body: {
                  version: assessment.version,
                  hitRight: hitRight || null,
                  hitLeft: hitLeft || null,
                  skew: skew || null,
                  spontaneousNystagmusPresent: spontaneous || null,
                  spontaneousNystagmusDirection: direction || null,
                  dixHallpikeNeckContraindication: neck,
                  positionalTests: rows
                    .filter((row) => row.nystagmusPresent || row.latencyS)
                    .map((row) => ({
                      test: row.test,
                      sideTested: row.sideTested,
                      nystagmusPresent: row.nystagmusPresent,
                      direction: row.direction || null,
                      latencyS: row.latencyS ? Number(row.latencyS) : null,
                      durationS: row.durationS ? Number(row.durationS) : null,
                      fatigable: row.fatigable,
                      reversalOnSitting: row.reversalOnSitting,
                    })),
                },
              })
              .catch((error: unknown) => {
                if (
                  error instanceof ApiError &&
                  error.code === "vestibular.version_conflict"
                ) {
                  setConflict(true);
                }
              });
          }}
        >
          {t("exam.save")}
        </Button>
      </CardContent>
    </Card>
  );
}

function seedRows(assessment: VestibularAssessmentRead): PositionalDraft[] {
  const defaults = [
    emptyPositional("dix_hallpike", "right"),
    emptyPositional("dix_hallpike", "left"),
    emptyPositional("roll", "right"),
    emptyPositional("roll", "left"),
  ];
  return defaults.map((draft) => {
    const saved = assessment.positionalTests.find(
      (item) =>
        item.test === draft.test && item.sideTested === draft.sideTested,
    );
    if (!saved) {
      return draft;
    }
    return {
      ...draft,
      nystagmusPresent: saved.nystagmusPresent,
      direction: saved.direction ?? "",
      latencyS: saved.latencyS === null ? "" : String(saved.latencyS),
      durationS: saved.durationS === null ? "" : String(saved.durationS),
      fatigable: saved.fatigable === true,
      reversalOnSitting: saved.reversalOnSitting === true,
    };
  });
}
