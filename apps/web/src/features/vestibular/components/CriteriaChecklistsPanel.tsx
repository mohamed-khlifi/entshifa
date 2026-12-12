"use client";

import { useTranslations } from "next-intl";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useVestibularCriteria } from "@/features/vestibular/hooks/use-vestibular";
import { testIdProps, testIds } from "@/lib/test/test-id";
import type { CriteriaChecklistRead } from "@/lib/api/generated";

function statusClassName(status: string): string {
  if (status === "documented") {
    return "rounded-full bg-primary/15 px-2 py-0.5 text-xs font-medium text-primary";
  }
  if (status === "clinician_review") {
    return "rounded-full bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground";
  }
  return "rounded-full border border-border px-2 py-0.5 text-xs font-medium text-muted-foreground";
}

function ChecklistCard({ checklist }: { checklist: CriteriaChecklistRead }) {
  const t = useTranslations("vestibular");
  return (
    <details
      className="rounded-lg border border-border bg-background"
      {...testIdProps(testIds.vestibular.criteriaChecklist(checklist.code))}
    >
      <summary className="cursor-pointer list-none px-3 py-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-sm font-medium">{checklist.title}</span>
          <span className="text-xs text-muted-foreground">
            {t("criteriaChecklists.documentedCount", {
              documented: checklist.documentedCount,
              total: checklist.items.length,
            })}
          </span>
        </div>
        <p className="mt-1 text-xs text-muted-foreground">
          {t("criteriaChecklists.versionLine", {
            version: checklist.criteriaVersion,
            year: checklist.publicationYear,
          })}
        </p>
      </summary>
      <div className="space-y-2 border-t border-border px-3 py-3">
        <p className="text-xs text-muted-foreground">{checklist.citation}</p>
        <ul className="space-y-2">
          {checklist.items.map((item) => (
            <li
              key={item.itemCode}
              className="flex flex-col gap-1 sm:flex-row sm:items-start sm:justify-between"
              {...testIdProps(
                testIds.vestibular.criteriaItem(checklist.code, item.itemCode),
              )}
            >
              <span className="text-sm leading-snug">{item.text}</span>
              <span className={statusClassName(item.status)}>
                {t(`criteriaChecklists.status.${item.status}`)}
              </span>
              {item.missingHint ? (
                <span
                  className="text-xs text-muted-foreground sm:col-span-2"
                  {...testIdProps(
                    testIds.vestibular.criteriaMissingHint(
                      checklist.code,
                      item.itemCode,
                    ),
                  )}
                >
                  {t.has(`criteriaChecklists.hints.${item.missingHint}`)
                    ? t(`criteriaChecklists.hints.${item.missingHint}`)
                    : item.missingHint}
                </span>
              ) : null}
            </li>
          ))}
        </ul>
      </div>
    </details>
  );
}

export function CriteriaChecklistsPanel({
  assessmentId,
}: {
  assessmentId: string;
}) {
  const t = useTranslations("vestibular");
  const query = useVestibularCriteria(assessmentId);

  if (query.isLoading) {
    return (
      <Card {...testIdProps(testIds.vestibular.criteriaChecklists)}>
        <CardHeader>
          <CardTitle className="text-base">
            {t("criteriaChecklists.title")}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            {t("criteriaChecklists.loading")}
          </p>
        </CardContent>
      </Card>
    );
  }

  if (query.isError || !query.data) {
    return null;
  }

  return (
    <Card {...testIdProps(testIds.vestibular.criteriaChecklists)}>
      <CardHeader>
        <CardTitle className="text-base">
          {t("criteriaChecklists.title")}
        </CardTitle>
        <p className="text-xs text-muted-foreground">
          {t("criteriaChecklists.disclaimer")}
        </p>
      </CardHeader>
      <CardContent className="space-y-3">
        {query.data.checklists.map((checklist) => (
          <ChecklistCard key={checklist.code} checklist={checklist} />
        ))}
      </CardContent>
    </Card>
  );
}
