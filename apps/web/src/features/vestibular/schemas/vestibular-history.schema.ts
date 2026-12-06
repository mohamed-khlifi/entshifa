import { z } from "zod";

const auditorySchema = z.object({
  symptom: z.string().min(1),
  laterality: z.enum(["right", "left", "bilateral", "na"]).optional(),
});

export const vestibularHistorySchema = z.object({
  character: z.string().min(1),
  timingPattern: z.string().min(1),
  episodeDuration: z.string().min(1),
  firstEpisodeOnsetDate: z.string().optional(),
  currentEpisodeOnsetDate: z.string().optional(),
  triggers: z.array(z.string()).min(1),
  auditorySymptoms: z.array(auditorySchema),
  neuroSymptoms: z.array(z.string()),
  migraineFeatures: z.array(z.string()),
  associatedFeatures: z.array(z.string()),
  cardiovascularHistory: z.array(z.string()),
  version: z.number().optional(),
});

export type VestibularHistoryFormValues = z.infer<
  typeof vestibularHistorySchema
>;
