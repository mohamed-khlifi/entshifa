export const queryKeys = {
  auth: {
    all: ["auth"] as const,
    me: () => [...queryKeys.auth.all, "me"] as const,
    clinics: () => [...queryKeys.auth.all, "clinics"] as const,
  },
  clinics: {
    all: ["clinics"] as const,
    current: () => [...queryKeys.clinics.all, "current"] as const,
    sites: (params?: { offset?: number; limit?: number }) =>
      [...queryKeys.clinics.all, "sites", params ?? {}] as const,
    clinicalSettings: () =>
      [...queryKeys.clinics.all, "clinical-settings"] as const,
  },
  users: {
    all: ["users"] as const,
    list: (params?: { offset?: number; limit?: number; search?: string }) =>
      [...queryKeys.users.all, "list", params ?? {}] as const,
    detail: (publicId: string) =>
      [...queryKeys.users.all, "detail", publicId] as const,
    roles: () => [...queryKeys.users.all, "roles"] as const,
    permissions: () => [...queryKeys.users.all, "permissions"] as const,
  },
  patients: {
    all: ["patients"] as const,
    list: (filters?: {
      search?: string;
      birthDate?: string;
      sex?: string;
      flagCode?: string;
      sort?: string;
      limit?: number;
      offset?: number;
    }) => [...queryKeys.patients.all, "list", filters ?? {}] as const,
    detail: (publicId: string) =>
      [...queryKeys.patients.all, "detail", publicId] as const,
    timeline: (
      publicId: string,
      filters?: { type?: string; laterality?: string; problemId?: string },
    ) =>
      [
        ...queryKeys.patients.all,
        "detail",
        publicId,
        "timeline",
        filters ?? {},
      ] as const,
  },
  scheduling: {
    all: ["scheduling"] as const,
    types: () => [...queryKeys.scheduling.all, "types"] as const,
    doctors: () => [...queryKeys.scheduling.all, "doctors"] as const,
    appointments: (filters?: {
      startsAfter?: string;
      startsBefore?: string;
      doctorUserId?: string;
      room?: string;
      siteId?: string;
    }) => [...queryKeys.scheduling.all, "appointments", filters ?? {}] as const,
    waitingRoom: (params?: { on?: string; siteId?: string }) =>
      [...queryKeys.scheduling.all, "waiting-room", params ?? {}] as const,
  },
  documents: {
    all: ["documents"] as const,
    templates: () => [...queryKeys.documents.all, "templates"] as const,
    template: (publicId: string) =>
      [...queryKeys.documents.all, "template", publicId] as const,
    patient: (patientPublicId: string) =>
      [...queryKeys.documents.all, "patient", patientPublicId] as const,
    encounter: (encounterPublicId: string) =>
      [...queryKeys.documents.all, "encounter", encounterPublicId] as const,
    preview: (publicId: string) =>
      [...queryKeys.documents.all, "preview", publicId] as const,
  },
  attachments: {
    all: ["attachments"] as const,
    list: (filters: {
      patientPublicId: string;
      category?: string;
      laterality?: string;
      capturedFrom?: string;
      capturedTo?: string;
      procedurePublicId?: string;
      limit?: number;
      offset?: number;
    }) => [...queryKeys.attachments.all, "list", filters] as const,
    detail: (publicId: string) =>
      [...queryKeys.attachments.all, "detail", publicId] as const,
    download: (publicId: string, variant?: string) =>
      [
        ...queryKeys.attachments.all,
        "download",
        publicId,
        variant ?? "original",
      ] as const,
  },
  examination: {
    all: ["examination"] as const,
    encounters: (patientId: string) =>
      [...queryKeys.examination.all, "encounters", patientId] as const,
    valueSet: (code: string, locale: string) =>
      [...queryKeys.examination.all, "value-set", code, locale] as const,
    narrative: (patientId: string, mapId: string, signature: string) =>
      [
        ...queryKeys.examination.all,
        "narrative",
        patientId,
        mapId,
        signature,
      ] as const,
    encounterObservations: (encounterId: string) =>
      [...queryKeys.examination.all, "observations", encounterId] as const,
    snapshots: (patientId: string) =>
      [...queryKeys.examination.all, "snapshots", patientId] as const,
    problems: (patientId: string) =>
      [...queryKeys.examination.all, "problems", patientId] as const,
  },
  endoscopy: {
    all: ["endoscopy"] as const,
    patient: (patientId: string) =>
      [...queryKeys.endoscopy.all, "patient", patientId] as const,
    detail: (examId: string) =>
      [...queryKeys.endoscopy.all, "detail", examId] as const,
  },
  laryngoscopy: {
    all: ["laryngoscopy"] as const,
    patient: (patientId: string) =>
      [...queryKeys.laryngoscopy.all, "patient", patientId] as const,
    detail: (examId: string) =>
      [...queryKeys.laryngoscopy.all, "detail", examId] as const,
  },
  officeProcedures: {
    all: ["office-procedures"] as const,
    patient: (patientId: string) =>
      [...queryKeys.officeProcedures.all, "patient", patientId] as const,
    detail: (procedureId: string) =>
      [...queryKeys.officeProcedures.all, "detail", procedureId] as const,
  },
  otology: {
    all: ["otology"] as const,
    patient: (patientId: string) =>
      [...queryKeys.otology.all, "patient", patientId] as const,
    detail: (examId: string) =>
      [...queryKeys.otology.all, "detail", examId] as const,
    devices: (patientId: string) =>
      [...queryKeys.otology.all, "devices", patientId] as const,
  },
  vestibular: {
    all: ["vestibular"] as const,
    patient: (patientId: string) =>
      [...queryKeys.vestibular.all, "patient", patientId] as const,
    detail: (assessmentId: string) =>
      [...queryKeys.vestibular.all, "detail", assessmentId] as const,
    criteria: (assessmentId: string) =>
      [...queryKeys.vestibular.all, "criteria", assessmentId] as const,
    labPatient: (patientId: string) =>
      [...queryKeys.vestibular.all, "lab", patientId] as const,
  },
  audiology: {
    all: ["audiology"] as const,
    patient: (patientId: string) =>
      [...queryKeys.audiology.all, "patient", patientId] as const,
    detail: (audiogramId: string) =>
      [...queryKeys.audiology.all, "detail", audiogramId] as const,
    speechByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "speech", patientId] as const,
    tympanogramsByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "tympanograms", patientId] as const,
    oaeByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "oae", patientId] as const,
    abrByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "abr", patientId] as const,
    hearingDevicesByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "hearing-devices", patientId] as const,
    pediatricByPatient: (patientId: string) =>
      [...queryKeys.audiology.all, "pediatric", patientId] as const,
  },
  diagnoses: {
    all: ["diagnoses"] as const,
    favorites: (locale: string) =>
      [...queryKeys.diagnoses.all, "favorites", locale] as const,
  },
  encounters: {
    all: ["encounters"] as const,
    patient: (patientId: string) =>
      [...queryKeys.encounters.all, "patient", patientId] as const,
    detail: (encounterId: string) =>
      [...queryKeys.encounters.all, "detail", encounterId] as const,
    templates: () => [...queryKeys.encounters.all, "templates"] as const,
    templateRoute: (
      complaintCodes: readonly string[],
      primary: string | null,
    ) =>
      [
        ...queryKeys.encounters.all,
        "template-route",
        primary ?? "",
        ...complaintCodes,
      ] as const,
    narrative: (patientId: string, signature: string) =>
      [...queryKeys.encounters.all, "narrative", patientId, signature] as const,
  },
  prescriptions: {
    all: ["prescriptions"] as const,
    drugs: (q: string) => [...queryKeys.prescriptions.all, "drugs", q] as const,
    formulary: (q: string) =>
      [...queryKeys.prescriptions.all, "formulary", q] as const,
    templates: () => [...queryKeys.prescriptions.all, "templates"] as const,
    patient: (patientId: string) =>
      [...queryKeys.prescriptions.all, "patient", patientId] as const,
    detail: (prescriptionId: string) =>
      [...queryKeys.prescriptions.all, "detail", prescriptionId] as const,
  },
  recalls: {
    all: ["recalls"] as const,
    summary: () => [...queryKeys.recalls.all, "summary"] as const,
    list: (filters?: {
      bucket?: string;
      patientId?: string;
      limit?: number;
      offset?: number;
    }) => [...queryKeys.recalls.all, "list", filters ?? {}] as const,
  },
  calculators: {
    all: ["calculators"] as const,
    list: (filters?: { domain?: string }) =>
      [...queryKeys.calculators.all, "list", filters ?? {}] as const,
    detail: (code: string) =>
      [...queryKeys.calculators.all, "detail", code] as const,
  },
  questionnaires: {
    all: ["questionnaires"] as const,
    patientResponses: (
      patientId: string,
      filters?: { instrumentCode?: string; locale?: string },
    ) =>
      [
        ...queryKeys.questionnaires.all,
        "responses",
        patientId,
        filters ?? {},
      ] as const,
    patientInvitations: (patientId: string) =>
      [...queryKeys.questionnaires.all, "invitations", patientId] as const,
    publicSession: (token: string) =>
      [...queryKeys.questionnaires.all, "public", token] as const,
    responseDetail: (responseId: string, locale?: string) =>
      [
        ...queryKeys.questionnaires.all,
        "detail",
        responseId,
        locale ?? "",
      ] as const,
    instruments: (locale?: string) =>
      [...queryKeys.questionnaires.all, "instruments", locale ?? ""] as const,
  },
  terminology: {
    all: ["terminology"] as const,
    adminConcepts: (params?: { q?: string; limit?: number; offset?: number }) =>
      [...queryKeys.terminology.all, "admin-concepts", params ?? {}] as const,
    valueSets: () => [...queryKeys.terminology.all, "value-sets"] as const,
    valueSet: (code: string) =>
      [...queryKeys.terminology.all, "value-set", code] as const,
    coverage: (locale: string) =>
      [...queryKeys.terminology.all, "coverage", locale] as const,
    search: (params: { q: string; locale: string; kind?: string }) =>
      [...queryKeys.terminology.all, "search", params] as const,
    dictionary: (params: {
      locale: string;
      kinds?: string;
      valueSet?: string;
    }) => [...queryKeys.terminology.all, "dictionary", params] as const,
  },
} as const;
