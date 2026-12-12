"use client";

import { useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";
import { useTranslations } from "next-intl";

import { AutosaveIndicator } from "@/components/forms/AutosaveIndicator";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { updateVestibularAssessment } from "@/features/vestibular/api/vestibular.api";
import { VertigoSummaryCard } from "@/features/vestibular/components/VertigoSummaryCard";
import { CriteriaChecklistsPanel } from "@/features/vestibular/components/CriteriaChecklistsPanel";
import { VestibularLabPanel } from "@/features/vestibular/components/VestibularLabPanel";
import { VestibularExamPanel } from "@/features/vestibular/components/VestibularExamPanel";
import {
  useCreateVestibularAssessment,
  useUpdateVestibularAssessment,
  useVestibularAssessment,
  useVestibularAssessments,
} from "@/features/vestibular/hooks/use-vestibular";
import type { VestibularHistoryFormValues } from "@/features/vestibular/schemas/vestibular-history.schema";
import { ApiError } from "@/lib/api/errors";
import type { VestibularAssessmentRead } from "@/lib/api/generated";
import type { AutosaveStatus } from "@/lib/forms/autosave";
import { queryKeys } from "@/lib/api/query-keys";
import { testIdProps, testIds } from "@/lib/test/test-id";

const CHARACTER_OPTIONS = [
  "spinning",
  "swaying",
  "lightheadedness",
  "imbalance",
  "presyncope",
  "visual_disturbance",
] as const;
const TIMING_OPTIONS = ["single_episode", "recurrent", "continuous"] as const;
const DURATION_OPTIONS = [
  "seconds",
  "under_minute",
  "minutes",
  "under_hour",
  "hours",
  "days",
] as const;
const TRIGGER_OPTIONS = [
  "head_position",
  "standing_up",
  "sound_or_pressure",
  "visual_motion",
  "stress",
  "menstruation",
  "spontaneous",
] as const;
const AUDITORY_OPTIONS = [
  "hearing_loss",
  "tinnitus",
  "aural_fullness",
] as const;
const LATERALITY_OPTIONS = ["right", "left", "bilateral", "na"] as const;
const NEURO_OPTIONS = [
  "diplopia",
  "dysarthria",
  "dysphagia",
  "weakness",
  "numbness",
  "severe_headache",
  "loss_of_consciousness",
] as const;
const MIGRAINE_OPTIONS = [
  "photophobia",
  "phonophobia",
  "visual_aura",
  "migraine_history",
] as const;
const ASSOCIATED_OPTIONS = [
  "nausea_vomiting",
  "falls",
  "injuries",
  "anxiety_avoidance",
] as const;
const CARDIOVASCULAR_OPTIONS = [
  "hypertension",
  "arrhythmia",
  "syncope_history",
  "antihypertensive_meds",
  "ototoxic_meds",
  "other_dizziness_meds",
] as const;

const AUTOSAVE_MS = 1_500;

type Laterality = "right" | "left" | "bilateral" | "na";

function normalizeLaterality(
  value: string | null | undefined,
): Laterality | undefined {
  if (value === "right" || value === "left" || value === "bilateral") {
    return value;
  }
  if (value === "na" || value === "midline") {
    return "na";
  }
  return undefined;
}

function toFormValues(
  row: VestibularAssessmentRead,
): VestibularHistoryFormValues {
  return {
    character: row.character,
    timingPattern: row.timingPattern,
    episodeDuration: row.episodeDuration,
    firstEpisodeOnsetDate: row.firstEpisodeOnsetDate ?? undefined,
    currentEpisodeOnsetDate: row.currentEpisodeOnsetDate ?? undefined,
    triggers: [...row.triggers],
    auditorySymptoms: row.auditorySymptoms.map((item) => ({
      symptom: item.symptom,
      laterality: normalizeLaterality(item.laterality),
    })),
    neuroSymptoms: [...row.neuroSymptoms],
    migraineFeatures: [...row.migraineFeatures],
    associatedFeatures: [...row.associatedFeatures],
    cardiovascularHistory: [...row.cardiovascularHistory],
    version: row.version,
  };
}

const DEFAULT_FORM: VestibularHistoryFormValues = {
  character: "spinning",
  timingPattern: "recurrent",
  episodeDuration: "seconds",
  triggers: ["head_position"],
  auditorySymptoms: [],
  neuroSymptoms: [],
  migraineFeatures: [],
  associatedFeatures: [],
  cardiovascularHistory: [],
};

function payloadFromForm(
  form: VestibularHistoryFormValues,
  performedAt?: string,
) {
  return {
    character: form.character,
    timingPattern: form.timingPattern,
    episodeDuration: form.episodeDuration,
    firstEpisodeOnsetDate: form.firstEpisodeOnsetDate || null,
    currentEpisodeOnsetDate: form.currentEpisodeOnsetDate || null,
    triggers: form.triggers,
    auditorySymptoms: form.auditorySymptoms.map((item) => ({
      symptom: item.symptom,
      laterality: item.laterality ?? null,
    })),
    neuroSymptoms: form.neuroSymptoms,
    migraineFeatures: form.migraineFeatures,
    associatedFeatures: form.associatedFeatures,
    cardiovascularHistory: form.cardiovascularHistory,
    ...(performedAt ? { performedAt } : {}),
  };
}

export function VestibularWorkspace({
  patientId,
  assessmentId,
  onAssessmentChange,
}: {
  patientId: string;
  assessmentId: string | null;
  onAssessmentChange: (id: string | null) => void;
}) {
  const t = useTranslations("vestibular");
  const queryClient = useQueryClient();
  const listQuery = useVestibularAssessments(patientId);
  const detailQuery = useVestibularAssessment(patientId, assessmentId);
  const createMutation = useCreateVestibularAssessment(patientId);
  const updateMutation = useUpdateVestibularAssessment(patientId);
  const [form, setForm] = useState<VestibularHistoryFormValues>(DEFAULT_FORM);
  const [autosave, setAutosave] = useState<AutosaveStatus>("idle");
  const [baseline, setBaseline] = useState(() => JSON.stringify(DEFAULT_FORM));
  const loadedKey = useRef<string | null>(null);
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    const key = detailQuery.data
      ? `${detailQuery.data.publicId}:${detailQuery.data.version}`
      : assessmentId === null
        ? "draft"
        : "loading";
    if (key === "loading" || loadedKey.current === key) {
      return;
    }
    loadedKey.current = key;
    const next = detailQuery.data
      ? toFormValues(detailQuery.data)
      : DEFAULT_FORM;
    setForm(next);
    setBaseline(JSON.stringify(next));
    setAutosave("idle");
  }, [assessmentId, detailQuery.data]);

  const preview = detailQuery.data;
  const items = listQuery.data?.items ?? [];
  const dirty = JSON.stringify(form) !== baseline;

  const toggleList = (
    field: keyof VestibularHistoryFormValues,
    value: string,
  ) => {
    setForm((current) => {
      const list = current[field];
      if (!Array.isArray(list) || typeof list[0] === "object") {
        return current;
      }
      const stringList = list as string[];
      const next = stringList.includes(value)
        ? stringList.filter((entry) => entry !== value)
        : [...stringList, value];
      return { ...current, [field]: next };
    });
  };

  const toggleAuditory = (symptom: string, checked: boolean) => {
    setForm((current) => {
      const without = current.auditorySymptoms.filter(
        (row) => row.symptom !== symptom,
      );
      if (!checked) {
        return { ...current, auditorySymptoms: without };
      }
      return {
        ...current,
        auditorySymptoms: [...without, { symptom, laterality: "na" }],
      };
    });
  };

  const setAuditoryLaterality = (symptom: string, laterality: Laterality) => {
    setForm((current) => ({
      ...current,
      auditorySymptoms: current.auditorySymptoms.map((row) =>
        row.symptom === symptom ? { ...row, laterality } : row,
      ),
    }));
  };

  const persistAuto = useCallback(async () => {
    if (!assessmentId || !preview || form.triggers.length < 1) {
      return;
    }
    setAutosave("saving");
    try {
      const updated = await updateVestibularAssessment(assessmentId, {
        ...payloadFromForm(form, preview.performedAt),
        version: form.version ?? preview.version,
      });
      const values = toFormValues(updated);
      queryClient.setQueryData(
        queryKeys.vestibular.detail(assessmentId),
        updated,
      );
      await queryClient.invalidateQueries({
        queryKey: queryKeys.vestibular.patient(patientId),
      });
      setForm(values);
      setBaseline(JSON.stringify(values));
      setAutosave("saved");
    } catch (error) {
      if (
        error instanceof ApiError &&
        error.code === "vestibular.version_conflict"
      ) {
        setAutosave("conflict");
      } else {
        setAutosave("error");
      }
    }
  }, [assessmentId, form, patientId, preview, queryClient]);

  const persistManual = useCallback(async () => {
    if (form.triggers.length < 1) {
      setAutosave("error");
      return;
    }
    if (assessmentId && preview) {
      setAutosave("saving");
      try {
        const updated = await updateMutation.mutateAsync({
          assessmentId,
          body: {
            ...payloadFromForm(form, preview.performedAt),
            version: form.version ?? preview.version,
          },
        });
        const values = toFormValues(updated);
        setForm(values);
        setBaseline(JSON.stringify(values));
        setAutosave("saved");
        onAssessmentChange(updated.publicId);
      } catch (error) {
        if (
          error instanceof ApiError &&
          error.code === "vestibular.version_conflict"
        ) {
          setAutosave("conflict");
        } else {
          setAutosave("error");
        }
      }
      return;
    }
    setAutosave("saving");
    const created = await createMutation.mutateAsync({
      body: {
        patientPublicId: patientId,
        performedAt: new Date().toISOString(),
        ...payloadFromForm(form),
      },
      idempotencyKey: crypto.randomUUID(),
    });
    const values = toFormValues(created);
    setForm(values);
    setBaseline(JSON.stringify(values));
    setAutosave("saved");
    onAssessmentChange(created.publicId);
  }, [
    assessmentId,
    createMutation,
    form,
    onAssessmentChange,
    patientId,
    preview,
    updateMutation,
  ]);

  useEffect(() => {
    if (!assessmentId || !dirty || !preview) {
      return;
    }
    if (saveTimer.current) {
      clearTimeout(saveTimer.current);
    }
    saveTimer.current = setTimeout(() => {
      void persistAuto();
    }, AUTOSAVE_MS);
    return () => {
      if (saveTimer.current) {
        clearTimeout(saveTimer.current);
      }
    };
  }, [assessmentId, dirty, form, persistAuto, preview]);

  if (listQuery.isLoading) {
    return (
      <p {...testIdProps(testIds.vestibular.loading)}>{t("state.loading")}</p>
    );
  }
  if (listQuery.isError) {
    return <p {...testIdProps(testIds.vestibular.error)}>{t("state.error")}</p>;
  }

  return (
    <div className="space-y-6" {...testIdProps(testIds.vestibular.root)}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            variant="secondary"
            {...testIdProps(testIds.vestibular.newAssessment)}
            onClick={() => {
              onAssessmentChange(null);
              loadedKey.current = "draft";
              setForm(DEFAULT_FORM);
              setBaseline(JSON.stringify(DEFAULT_FORM));
              setAutosave("idle");
            }}
          >
            {t("actions.newAssessment")}
          </Button>
          <div
            className="flex flex-wrap gap-2"
            {...testIdProps(testIds.vestibular.list)}
          >
            {items.map((row) => (
              <Button
                key={row.publicId}
                type="button"
                variant={
                  assessmentId === row.publicId ? "default" : "secondary"
                }
                onClick={() => onAssessmentChange(row.publicId)}
              >
                {row.performedAt.slice(0, 10)}
              </Button>
            ))}
          </div>
        </div>
        <AutosaveIndicator status={autosave} />
      </div>

      {autosave === "conflict" ? (
        <div
          className="rounded-md border border-destructive/40 bg-destructive/5 px-3 py-2 text-sm"
          {...testIdProps(testIds.vestibular.conflict)}
        >
          <p>{t("alerts.versionConflict")}</p>
          <Button
            type="button"
            size="sm"
            variant="secondary"
            className="mt-2"
            {...testIdProps(testIds.vestibular.reload)}
            onClick={() => void detailQuery.refetch()}
          >
            {t("actions.reload")}
          </Button>
        </div>
      ) : null}

      {preview ? (
        <>
          <VertigoSummaryCard summary={preview.summary} dhi={preview.dhi} />
          <VestibularExamPanel patientId={patientId} assessment={preview} />
          <CriteriaChecklistsPanel assessmentId={preview.publicId} />
        </>
      ) : items.length === 0 ? (
        <p
          className="text-sm text-muted-foreground"
          {...testIdProps(testIds.vestibular.empty)}
        >
          {t("state.empty")}
        </p>
      ) : null}

      <VestibularLabPanel
        patientId={patientId}
        assessmentPublicId={preview?.publicId ?? null}
      />

      <Card>
        <CardHeader>
          <CardTitle>{t("title")}</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-6 md:grid-cols-2">
          <SelectField
            label={t("fields.character")}
            testId={testIds.vestibular.character}
            value={form.character}
            options={CHARACTER_OPTIONS.map((option) => ({
              value: option,
              label: t(`options.character.${option}`),
            }))}
            onChange={(character) => setForm((f) => ({ ...f, character }))}
          />
          <SelectField
            label={t("fields.timing")}
            testId={testIds.vestibular.timingPattern}
            value={form.timingPattern}
            options={TIMING_OPTIONS.map((option) => ({
              value: option,
              label: t(`options.timing.${option}`),
            }))}
            onChange={(timingPattern) =>
              setForm((f) => ({ ...f, timingPattern }))
            }
          />
          <SelectField
            label={t("fields.duration")}
            testId={testIds.vestibular.episodeDuration}
            value={form.episodeDuration}
            options={DURATION_OPTIONS.map((option) => ({
              value: option,
              label: t(`options.duration.${option}`),
            }))}
            onChange={(episodeDuration) =>
              setForm((f) => ({ ...f, episodeDuration }))
            }
          />
          <label className="space-y-1 text-sm">
            {t("fields.firstOnset")}
            <Input
              type="date"
              value={form.firstEpisodeOnsetDate ?? ""}
              onChange={(event) =>
                setForm((f) => ({
                  ...f,
                  firstEpisodeOnsetDate: event.target.value || undefined,
                }))
              }
              {...testIdProps(testIds.vestibular.firstEpisodeOnset)}
            />
          </label>
          <label className="space-y-1 text-sm md:col-span-2">
            {t("fields.currentOnset")}
            <Input
              type="date"
              value={form.currentEpisodeOnsetDate ?? ""}
              onChange={(event) =>
                setForm((f) => ({
                  ...f,
                  currentEpisodeOnsetDate: event.target.value || undefined,
                }))
              }
              {...testIdProps(testIds.vestibular.currentEpisodeOnset)}
            />
          </label>
          <CheckboxSection
            title={t("fields.triggers")}
            testId={testIds.vestibular.triggers}
            options={TRIGGER_OPTIONS}
            selected={form.triggers}
            onToggle={(value) => toggleList("triggers", value)}
            labelPrefix="options.triggers"
            t={t}
          />
          <AuditorySection
            form={form}
            toggleAuditory={toggleAuditory}
            setAuditoryLaterality={setAuditoryLaterality}
            t={t}
          />
          <CheckboxSection
            title={t("fields.neuro")}
            testId={testIds.vestibular.neuroSection}
            options={NEURO_OPTIONS}
            selected={form.neuroSymptoms}
            onToggle={(value) => toggleList("neuroSymptoms", value)}
            labelPrefix="options.neuro"
            t={t}
          />
          <CheckboxSection
            title={t("fields.migraine")}
            testId={testIds.vestibular.migraineSection}
            options={MIGRAINE_OPTIONS}
            selected={form.migraineFeatures}
            onToggle={(value) => toggleList("migraineFeatures", value)}
            labelPrefix="options.migraine"
            t={t}
          />
          <CheckboxSection
            title={t("fields.associated")}
            testId={testIds.vestibular.associatedSection}
            options={ASSOCIATED_OPTIONS}
            selected={form.associatedFeatures}
            onToggle={(value) => toggleList("associatedFeatures", value)}
            labelPrefix="options.associated"
            t={t}
          />
          <CheckboxSection
            title={t("fields.cardiovascular")}
            testId={testIds.vestibular.cardiovascularSection}
            options={CARDIOVASCULAR_OPTIONS}
            selected={form.cardiovascularHistory}
            onToggle={(value) => toggleList("cardiovascularHistory", value)}
            labelPrefix="options.cardiovascular"
            t={t}
          />
        </CardContent>
      </Card>

      <Button
        type="button"
        {...testIdProps(testIds.vestibular.save)}
        disabled={createMutation.isPending || updateMutation.isPending}
        onClick={() => void persistManual()}
      >
        {t("actions.save")}
      </Button>
    </div>
  );
}

function SelectField({
  label,
  testId,
  value,
  options,
  onChange,
}: {
  label: string;
  testId: string;
  value: string;
  options: readonly { value: string; label: string }[];
  onChange: (value: string) => void;
}) {
  return (
    <label className="space-y-1 text-sm">
      {label}
      <select
        className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        {...testIdProps(testId)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function AuditorySection({
  form,
  toggleAuditory,
  setAuditoryLaterality,
  t,
}: {
  form: VestibularHistoryFormValues;
  toggleAuditory: (symptom: string, checked: boolean) => void;
  setAuditoryLaterality: (symptom: string, laterality: Laterality) => void;
  t: ReturnType<typeof useTranslations<"vestibular">>;
}) {
  return (
    <div
      className="md:col-span-2 space-y-3"
      {...testIdProps(testIds.vestibular.auditorySection)}
    >
      <Label>{t("fields.auditory")}</Label>
      <div className="grid gap-3 sm:grid-cols-2">
        {AUDITORY_OPTIONS.map((option) => {
          const row = form.auditorySymptoms.find(
            (entry) => entry.symptom === option,
          );
          const checked = Boolean(row);
          return (
            <div key={option} className="space-y-2 rounded-md border p-3">
              <label className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={(event) =>
                    toggleAuditory(option, event.target.checked)
                  }
                />
                {t(`options.auditory.${option}`)}
              </label>
              {checked ? (
                <select
                  className="flex h-10 w-full rounded-lg border border-input bg-card px-2 text-sm"
                  value={row?.laterality ?? "na"}
                  onChange={(event) =>
                    setAuditoryLaterality(
                      option,
                      event.target.value as Laterality,
                    )
                  }
                >
                  {LATERALITY_OPTIONS.map((lat) => (
                    <option key={lat} value={lat}>
                      {t(`options.laterality.${lat}`)}
                    </option>
                  ))}
                </select>
              ) : null}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function CheckboxSection({
  title,
  testId,
  options,
  selected,
  onToggle,
  labelPrefix,
  t,
}: {
  title: string;
  testId: string;
  options: readonly string[];
  selected: string[];
  onToggle: (value: string) => void;
  labelPrefix: string;
  t: ReturnType<typeof useTranslations<"vestibular">>;
}) {
  return (
    <div className="md:col-span-2 space-y-2" {...testIdProps(testId)}>
      <Label>{title}</Label>
      <div className="grid gap-2 sm:grid-cols-2">
        {options.map((option) => (
          <label key={option} className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={selected.includes(option)}
              onChange={() => onToggle(option)}
            />
            {t(`${labelPrefix}.${option}` as Parameters<typeof t>[0])}
          </label>
        ))}
      </div>
    </div>
  );
}
