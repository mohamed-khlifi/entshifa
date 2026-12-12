/**
 * Generated API wire types.
 *
 * Source of truth: `packages/contracts/openapi.json` via `make contracts`.
 * Prefer these aliases over hand-written request/response types.
 */

export type { components, operations, paths } from "@entshifa/contracts";

import type { components } from "@entshifa/contracts";

type Schemas = components["schemas"];

export type LoginRequest = Schemas["LoginRequest"];
export type LoginResponse = Schemas["LoginResponse"];
export type MeResponse = Schemas["MeResponse"];
export type SessionPayload = Schemas["SessionResponse"];

export type LiveHealthResponse = Schemas["LiveHealthResponse"];
export type ReadyHealthResponse = Schemas["ReadyHealthResponse"];

export type ConceptSearchResponse = Schemas["ConceptSearchResponse"];
export type ConceptDictionaryResponse = Schemas["ConceptDictionaryResponse"];
export type ValueSetRead = Schemas["ValueSetRead"];
export type ResolvedConcept = Schemas["ResolvedConcept"];

export type AttachmentUploadUrlRequest = Schemas["AttachmentUploadUrlRequest"];
export type AttachmentUploadUrlResponse =
  Schemas["AttachmentUploadUrlResponse"];
export type AttachmentConfirmRequest = Schemas["AttachmentConfirmRequest"];
export type AttachmentRead = Schemas["AttachmentRead"];
export type PageSchemaAttachmentRead = Schemas["PageSchema_AttachmentRead_"];
export type AttachmentDownloadUrlResponse =
  Schemas["AttachmentDownloadUrlResponse"];
export type MediaVariantRead = Schemas["MediaVariantRead"];
export type PresignedUrlResponse = Schemas["PresignedUrlResponse"];

export type ClinicRead = Schemas["ClinicRead"];
export type ClinicUpdate = Schemas["ClinicUpdate"];
export type SiteRead = Schemas["SiteRead"];
export type SiteCreate = Schemas["SiteCreate"];
export type SiteUpdate = Schemas["SiteUpdate"];
export type PageSchemaSiteRead = Schemas["PageSchema_SiteRead_"];
export type CodeableConcept = Schemas["CodeableConcept"];
export type ClinicalSettingsRead = Schemas["ClinicalSettingsRead"];
export type ClinicalSettingsPut = Schemas["ClinicalSettingsPut"];
export type ResolvedSettingRead = Schemas["ResolvedSettingRead"];

export type UserRead = Schemas["UserRead"];
export type UserUpdate = Schemas["UserUpdate"];
export type PageSchemaUserRead = Schemas["PageSchema_UserRead_"];
export type RoleRead = Schemas["RoleRead"];
export type PermissionRead = Schemas["PermissionRead"];
export type CustomRoleCreate = Schemas["CustomRoleCreate"];
export type CustomRoleUpdate = Schemas["CustomRoleUpdate"];
export type RoleAssignment = Schemas["RoleAssignment"];
export type InvitationCreate = Schemas["InvitationCreate"];
export type InvitationRead = Schemas["InvitationRead"];
export type InvitationAccept = Schemas["InvitationAccept"];
export type PasswordResetRequest = Schemas["PasswordResetRequest"];
export type PasswordResetConfirm = Schemas["PasswordResetConfirm"];
export type MfaCode = Schemas["MfaCode"];
export type MfaDisable = Schemas["MfaDisable"];
export type MfaLogin = Schemas["MfaLogin"];
export type MfaEnrollResponse = Schemas["MfaEnrollResponse"];
export type ActiveClinicRequest = Schemas["ActiveClinicRequest"];
export type ClinicMembershipList = Schemas["ClinicMembershipList"];
export type ClinicMembershipRead = Schemas["ClinicMembershipRead"];

export type ConceptAdminRead = Schemas["ConceptAdminRead"];
export type ConceptCreate = Schemas["ConceptCreate"];
export type ConceptUpdate = Schemas["ConceptUpdate"];
export type ConceptTranslationUpsert = Schemas["ConceptTranslationUpsert"];
export type PageSchemaConceptAdminRead =
  Schemas["PageSchema_ConceptAdminRead_"];
export type TranslationCoverageItem = Schemas["TranslationCoverageItem"];
export type PageSchemaTranslationCoverageItem =
  Schemas["PageSchema_TranslationCoverageItem_"];
export type ValueSetMemberCreate = Schemas["ValueSetMemberCreate"];
export type ValueSetSummaryRead = Schemas["ValueSetSummaryRead"];

export type PatientRead = Schemas["PatientRead"];
export type PatientCreate = Schemas["PatientCreate"];
export type PatientUpdate = Schemas["PatientUpdate"];
export type PatientSummaryRead = Schemas["PatientSummaryRead"];
export type PageSchemaPatientSummaryRead =
  Schemas["PageSchema_PatientSummaryRead_"];
export type PatientIdentifierCreate = Schemas["PatientIdentifierCreate"];
export type PatientIdentifierRead = Schemas["PatientIdentifierRead"];
export type PatientAllergyCreate = Schemas["PatientAllergyCreate"];
export type PatientAllergyRead = Schemas["PatientAllergyRead"];
export type PatientMedicationCreate = Schemas["PatientMedicationCreate"];
export type PatientMedicationRead = Schemas["PatientMedicationRead"];
export type PatientFlagCreate = Schemas["PatientFlagCreate"];
export type PatientFlagUpdate = Schemas["PatientFlagUpdate"];
export type PatientFlagRead = Schemas["PatientFlagRead"];
export type PatientProblemCreate = Schemas["PatientProblemCreate"];
export type PatientProblemRead = Schemas["PatientProblemRead"];
export type PatientHistoryCreate = Schemas["PatientHistoryCreate"];
export type PatientHistoryRead = Schemas["PatientHistoryRead"];

export type AppointmentTypeRead = Schemas["AppointmentTypeRead"];
export type AppointmentTypeCreate = Schemas["AppointmentTypeCreate"];
export type AppointmentTypeUpdate = Schemas["AppointmentTypeUpdate"];
export type PageSchemaAppointmentTypeRead =
  Schemas["PageSchema_AppointmentTypeRead_"];
export type AppointmentRead = Schemas["AppointmentRead"];
export type AppointmentCreate = Schemas["AppointmentCreate"];
export type AppointmentUpdate = Schemas["AppointmentUpdate"];
export type PageSchemaAppointmentRead = Schemas["PageSchema_AppointmentRead_"];
export type WaitingRoomEntryRead = Schemas["WaitingRoomEntryRead"];
export type PageSchemaWaitingRoomEntryRead =
  Schemas["PageSchema_WaitingRoomEntryRead_"];
export type SchedulableDoctorRead = Schemas["SchedulableDoctorRead"];
export type PageSchemaSchedulableDoctorRead =
  Schemas["PageSchema_SchedulableDoctorRead_"];

export type DocumentCreate = Schemas["DocumentCreate"];
export type DocumentBatchPreviewRequest =
  Schemas["DocumentBatchPreviewRequest"];
export type ImagingRequestInput = Schemas["ImagingRequestInput"];
export type LabRequestInput = Schemas["LabRequestInput"];
export type SickLeaveInput = Schemas["SickLeaveInput"];
export type CertificateInput = Schemas["CertificateInput"];
export type ReferralInput = Schemas["ReferralInput"];
export type ConsultationReportInput = Schemas["ConsultationReportInput"];
export type DocumentFinalize = Schemas["DocumentFinalize"];
export type DocumentRead = Schemas["DocumentRead"];
export type DocumentDownloadRead = Schemas["DocumentDownloadRead"];
export type DocumentPreviewRead = Schemas["DocumentPreviewRead"];
export type PageSchemaDocumentRead = Schemas["PageSchema_DocumentRead_"];
export type DocumentTemplateCreate = Schemas["DocumentTemplateCreate"];
export type DocumentTemplateRead = Schemas["DocumentTemplateRead"];
export type DocumentTemplateDetailRead = Schemas["DocumentTemplateDetailRead"];
export type DocumentTemplatePreview = Schemas["DocumentTemplatePreview"];
export type DocumentTemplateVersionCreate =
  Schemas["DocumentTemplateVersionCreate"];
export type DocumentTemplateVersionRead =
  Schemas["DocumentTemplateVersionRead"];
export type PageSchemaDocumentTemplateRead =
  Schemas["PageSchema_DocumentTemplateRead_"];
export type PlaceholderSpec = Schemas["PlaceholderSpec"];

export type NarrativeFindingIn = Schemas["NarrativeFindingIn"];
export type NarrativeRenderRequest = Schemas["NarrativeRenderRequest"];
export type NarrativeRenderRead = Schemas["NarrativeRenderRead"];
export type ObservationCreate = Schemas["ObservationCreate"];
export type ObservationBatchCreate = Schemas["ObservationBatchCreate"];
export type ObservationRead = Schemas["ObservationRead"];
export type PageSchemaObservationRead = Schemas["PageSchema_ObservationRead_"];
export type ExaminationSnapshotCreate = Schemas["ExaminationSnapshotCreate"];
export type ExaminationSnapshotRead = Schemas["ExaminationSnapshotRead"];
export type PageSchemaExaminationSnapshotRead =
  Schemas["PageSchema_ExaminationSnapshotRead_"];
export type EncounterComplaintWrite = Schemas["EncounterComplaintWrite"];
export type EncounterCopyForward = Schemas["EncounterCopyForward"];
export type EncounterCreate = Schemas["EncounterCreate"];
export type EncounterPatch = Schemas["EncounterPatch"];
export type EncounterRead = Schemas["EncounterRead"];
export type DiagnosisRead = Schemas["DiagnosisRead"];
export type DiagnosisWrite = Schemas["DiagnosisWrite"];
export type DiagnosisFavoriteRead = Schemas["DiagnosisFavoriteRead"];
export type DiagnosisFavoriteReplace = Schemas["DiagnosisFavoriteReplace"];
export type PageSchemaDiagnosisFavoriteRead =
  Schemas["PageSchema_DiagnosisFavoriteRead_"];
export type EncounterSign = Schemas["EncounterSign"];
export type EncounterAddendumCreate = Schemas["EncounterAddendumCreate"];
export type EncounterTemplateRead = Schemas["EncounterTemplateRead"];
export type EncounterTemplateRouteRequest =
  Schemas["EncounterTemplateRouteRequest"];
export type PageSchemaEncounterRead = Schemas["PageSchema_EncounterRead_"];
export type PageSchemaPatientProblemRead =
  Schemas["PageSchema_PatientProblemRead_"];
export type PatientTimelineItemRead = Schemas["PatientTimelineItemRead"];
export type PageSchemaPatientTimelineItemRead =
  Schemas["PageSchema_PatientTimelineItemRead_"];
export type RecallRead = Schemas["RecallRead"];
export type RecallCreate = Schemas["RecallCreate"];
export type RecallSummaryRead = Schemas["RecallSummaryRead"];
export type RecallActionCreate = Schemas["RecallActionCreate"];
export type RecallBook = Schemas["RecallBook"];
export type RecallCancel = Schemas["RecallCancel"];
export type PageSchemaRecallRead = Schemas["PageSchema_RecallRead_"];

export type DrugRead = Schemas["DrugRead"];
export type DrugFormRead = Schemas["DrugFormRead"];
export type PageSchemaDrugRead = Schemas["PageSchema_DrugRead_"];
export type FormularyEntryRead = Schemas["FormularyEntryRead"];
export type PageSchemaFormularyEntryRead =
  Schemas["PageSchema_FormularyEntryRead_"];
export type PrescriptionRead = Schemas["PrescriptionRead"];
export type PrescriptionCreate = Schemas["PrescriptionCreate"];
export type PrescriptionUpdate = Schemas["PrescriptionUpdate"];
export type PrescriptionItemRead = Schemas["PrescriptionItemRead"];
export type PrescriptionItemWrite = Schemas["PrescriptionItemWrite"];
export type PageSchemaPrescriptionRead =
  Schemas["PageSchema_PrescriptionRead_"];
export type PrescriptionTemplateRead = Schemas["PrescriptionTemplateRead"];
export type PrescriptionTemplateCreate = Schemas["PrescriptionTemplateCreate"];
export type PageSchemaPrescriptionTemplateRead =
  Schemas["PageSchema_PrescriptionTemplateRead_"];
export type SafetyCheckRequest = Schemas["SafetyCheckRequest"];
export type SafetyAlertRead = Schemas["SafetyAlertRead"];
export type SafetyOverrideWrite = Schemas["SafetyOverrideWrite"];
export type PediatricDoseRequest = Schemas["PediatricDoseRequest"];
export type TaperRequest = Schemas["TaperRequest"];
export type TaperWrite = Schemas["TaperWrite"];
export type EndoscopyCreate = Schemas["EndoscopyCreate"];
export type EndoscopyUpdate = Schemas["EndoscopyUpdate"];
export type EndoscopyExamRead = Schemas["EndoscopyExamRead"];
export type EndoscopyStructureRead = Schemas["EndoscopyStructureRead"];
export type EndoscopyStructureWrite = Schemas["EndoscopyStructureWrite"];
export type LundKennedySideRead = Schemas["LundKennedySideRead"];
export type LundKennedySideWrite = Schemas["LundKennedySideWrite"];
export type ScoreStampRead = Schemas["ScoreStampRead"];
export type PageSchemaEndoscopyExamRead =
  Schemas["PageSchema_EndoscopyExamRead_"];
export type ProcedureSign = Schemas["ProcedureSign"];
export type LaryngoscopyCreate = Schemas["LaryngoscopyCreate"];
export type LaryngoscopyUpdate = Schemas["LaryngoscopyUpdate"];
export type LaryngoscopyExamRead = Schemas["LaryngoscopyExamRead"];
export type LaryngoscopyStructureRead = Schemas["LaryngoscopyStructureRead"];
export type LaryngoscopyStructureWrite = Schemas["LaryngoscopyStructureWrite"];
export type VocalFoldWrite = Schemas["VocalFoldWrite"];
export type VocalFoldRead = Schemas["VocalFoldRead"];
export type VocalFoldLesionWrite = Schemas["VocalFoldLesionWrite"];
export type VocalFoldLesionRead = Schemas["VocalFoldLesionRead"];
export type StroboscopyWrite = Schemas["StroboscopyWrite"];
export type RefluxFindingScoreWrite = Schemas["RefluxFindingScoreWrite"];
export type RefluxFindingScoreRead = Schemas["RefluxFindingScoreRead"];
export type GrbasWrite = Schemas["GrbasWrite"];
export type GrbasRead = Schemas["GrbasRead"];
export type FeesWrite = Schemas["FeesWrite"];
export type PageSchemaLaryngoscopyExamRead =
  Schemas["PageSchema_LaryngoscopyExamRead_"];
export type OfficeProcedureCreate = Schemas["OfficeProcedureCreate"];
export type OfficeProcedureUpdate = Schemas["OfficeProcedureUpdate"];
export type OfficeProcedureRead =
  Schemas["ent__features__office_procedures__schemas__responses__OfficeProcedureRead"];
export type PageSchemaOfficeProcedureRead =
  Schemas["PageSchema_OfficeProcedureRead_"];
export type OtologyCreate = Schemas["OtologyCreate"];
export type OtologyUpdate = Schemas["OtologyUpdate"];
export type OtologyExamRead = Schemas["OtologyExamRead"];
export type OtologyStructureWrite = Schemas["OtologyStructureWrite"];
export type EarDeviceRead = Schemas["EarDeviceRead"];
export type EarDeviceStatusUpdate = Schemas["EarDeviceStatusUpdate"];
export type PageSchemaOtologyExamRead = Schemas["PageSchema_OtologyExamRead_"];
export type PageSchemaEarDeviceRead = Schemas["PageSchema_EarDeviceRead_"];
export type CalculationRead = Schemas["CalculationRead"];
export type FlagRead = Schemas["FlagRead"];
export type ThresholdInput = Schemas["ThresholdInput"];
export type ThresholdRead = Schemas["ThresholdRead"];
export type AudiogramCreate = Schemas["AudiogramCreate"];
export type AudiogramUpdate = Schemas["AudiogramUpdate"];
export type AudiogramRead = Schemas["AudiogramRead"];
export type AudiogramFinalize = Schemas["AudiogramFinalize"];
export type AudiogramInterpret = Schemas["AudiogramInterpret"];
export type AudiogramBaselineUpdate = Schemas["AudiogramBaselineUpdate"];
export type PageSchemaAudiogramRead = Schemas["PageSchema_AudiogramRead_"];
export type AdditionalWrsPoint = Schemas["AdditionalWrsPoint"];
export type SpeechAudiometryCreate = Schemas["SpeechAudiometryCreate"];
export type SpeechAudiometryUpdate = Schemas["SpeechAudiometryUpdate"];
export type SpeechAudiometryRead = Schemas["SpeechAudiometryRead"];
export type PageSchemaSpeechAudiometryRead =
  Schemas["PageSchema_SpeechAudiometryRead_"];
export type AcousticReflexInput = Schemas["AcousticReflexInput"];
export type AcousticReflexRead = Schemas["AcousticReflexRead"];
export type TympanometryCreate = Schemas["TympanometryCreate"];
export type TympanometryUpdate = Schemas["TympanometryUpdate"];
export type TympanometryInterpret = Schemas["TympanometryInterpret"];
export type TympanometryRead = Schemas["TympanometryRead"];
export type PageSchemaTympanometryRead =
  Schemas["PageSchema_TympanometryRead_"];
export type OaeBandInput = Schemas["OaeBandInput"];
export type OaeBandRead = Schemas["OaeBandRead"];
export type OaeResultCreate = Schemas["OaeResultCreate"];
export type OaeResultUpdate = Schemas["OaeResultUpdate"];
export type OaeInterpret = Schemas["OaeInterpret"];
export type OaeResultRead = Schemas["OaeResultRead"];
export type PageSchemaOaeResultRead = Schemas["PageSchema_OaeResultRead_"];
export type AssrThresholdInput = Schemas["AssrThresholdInput"];
export type AbrResultCreate = Schemas["AbrResultCreate"];
export type AbrResultUpdate = Schemas["AbrResultUpdate"];
export type AbrInterpret = Schemas["AbrInterpret"];
export type AbrResultRead = Schemas["AbrResultRead"];
export type PageSchemaAbrResultRead = Schemas["PageSchema_AbrResultRead_"];
export type CandidacyEvaluate = Schemas["CandidacyEvaluate"];
export type CandidacyEvaluationRead = Schemas["CandidacyEvaluationRead"];
export type CandidacyConfirm = Schemas["CandidacyConfirm"];
export type CandidacyConfirmationRead = Schemas["CandidacyConfirmationRead"];
export type HearingDeviceCreate = Schemas["HearingDeviceCreate"];
export type HearingDeviceUpdate = Schemas["HearingDeviceUpdate"];
export type HearingDeviceRead = Schemas["HearingDeviceRead"];
export type PageSchemaHearingDeviceRead =
  Schemas["PageSchema_HearingDeviceRead_"];
export type NewbornScreeningUpdate = Schemas["NewbornScreeningUpdate"];
export type MilestonesUpdate = Schemas["MilestonesUpdate"];
export type PediatricAudiologyRead = Schemas["PediatricAudiologyRead"];
export type PediatricSummaryRead = Schemas["PediatricSummaryRead"];
export type OmeEpisodeCreate = Schemas["OmeEpisodeCreate"];
export type OmeEpisodeUpdate = Schemas["OmeEpisodeUpdate"];
export type OmeEpisodeRead = Schemas["OmeEpisodeRead"];
export type HearingDeviceType = HearingDeviceRead["deviceType"];
export type OmeLaterality = OmeEpisodeRead["laterality"];

export type InstrumentSummaryRead = Schemas["InstrumentSummaryRead"];
export type InstrumentDetailRead = Schemas["InstrumentDetailRead"];
export type InstrumentLocalizedRead = Schemas["InstrumentLocalizedRead"];
export type InstrumentScoreRead = Schemas["InstrumentScoreRead"];
export type PageSchemaInstrumentSummaryRead =
  Schemas["PageSchema_InstrumentSummaryRead_"];
export type QuestionnaireResponseRead = Schemas["QuestionnaireResponseRead"];
export type QuestionnaireResponseDetailRead =
  Schemas["QuestionnaireResponseDetailRead"];
export type QuestionnaireResponseItemDetailRead =
  Schemas["QuestionnaireResponseItemDetailRead"];
export type QuestionnaireInvitationRead =
  Schemas["QuestionnaireInvitationRead"];
export type QuestionnaireInvitationCreatedRead =
  Schemas["QuestionnaireInvitationCreatedRead"];
export type PageSchemaQuestionnaireResponseRead =
  Schemas["PageSchema_QuestionnaireResponseRead_"];
export type PublicQuestionnaireSessionRead =
  Schemas["PublicQuestionnaireSessionRead"];
export type PublicInstrumentItemRead = Schemas["PublicInstrumentItemRead"];
export type PublicInstrumentOptionRead = Schemas["PublicInstrumentOptionRead"];
export type QuestionnaireAnswerRead = Schemas["QuestionnaireAnswerRead"];

export type VestibularAssessmentRead = Schemas["VestibularAssessmentRead"];
export type VestibularAssessmentCreate = Schemas["VestibularAssessmentCreate"];
export type VestibularAssessmentUpdate = Schemas["VestibularAssessmentUpdate"];
export type VestibularExamUpdate = Schemas["VestibularExamUpdate"];
export type CanalPatternConfirm = Schemas["CanalPatternConfirm"];
export type CanalPatternRead = Schemas["CanalPatternRead"];
export type CriteriaChecklistItemRead = Schemas["CriteriaChecklistItemRead"];
export type CriteriaChecklistRead = Schemas["CriteriaChecklistRead"];
export type CriteriaChecklistsResponse = Schemas["CriteriaChecklistsResponse"];
export type PageSchemaVestibularAssessmentRead =
  Schemas["PageSchema_VestibularAssessmentRead_"];
export type VestibularLabResultRead = Schemas["VestibularLabResultRead"];
export type VestibularLabResultCreate = Schemas["VestibularLabResultCreate"];
export type VestibularLabResultUpdate = Schemas["VestibularLabResultUpdate"];
export type PageSchemaVestibularLabResultRead =
  Schemas["PageSchema_VestibularLabResultRead_"];
export type LabMetricFlagRead = Schemas["LabMetricFlagRead"];
export type VertigoSummaryRead = Schemas["VertigoSummaryRead"];
export type DhiSummaryRead = Schemas["DhiSummaryRead"];
