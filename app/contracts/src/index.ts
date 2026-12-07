/**
 * Shared request, response and event shapes between the API, the web app and the modules.
 * Every shape here is a contract: change it only with a schema version bump for events.
 */
import { z } from "zod";

export const ROLES = ["applicant", "store_manager", "procurement_manager", "viewer", "super_admin"] as const;
export const Role = z.enum(ROLES);
export type Role = z.infer<typeof Role>;

export const Locale = z.enum(["en", "ar"]);
export type Locale = z.infer<typeof Locale>;

/** Where a user lands after sign-in (PLT-05, D-81). */
export const Landing = z.enum(["store.waiting", "procurement.received", "procurement.my-requests", "viewer.lists", "admin"]);
export type Landing = z.infer<typeof Landing>;

export const CompanyCode = z.string().regex(/^[A-Z]{2}$/);

export const MeResponse = z.object({
  user: z.object({
    id: z.uuid(),
    email: z.string(),
    displayName: z.string(),
    jobTitle: z.string().nullable(),
    locale: Locale,
  }),
  roles: z.array(Role),
  companies: z.array(z.object({ id: z.uuid(), code: CompanyCode, nameEn: z.string(), nameAr: z.string() })),
  landing: Landing,
  csrfToken: z.string(),
});
export type MeResponse = z.infer<typeof MeResponse>;

export const RegisterUserBody = z.object({
  /** Linked when Microsoft 365 is connected (D-108); optional until then. */
  entraObjectId: z.uuid().nullable().default(null),
  email: z.email(),
  displayName: z.string().min(1).max(200),
  jobTitle: z.string().max(200).nullable().default(null),
  locale: Locale.default("ar"),
  roles: z.array(Role).min(1),
  companyIds: z.array(z.uuid()).min(1),
});
export type RegisterUserBody = z.infer<typeof RegisterUserBody>;

export const SetRolesBody = z.object({ roles: z.array(Role).min(1) });

export const DeviceCodeBody = z.object({ code: z.string().regex(/^\d{6}$/) });

export const ErrorBody = z.object({ error: z.string(), message: z.string() });

/** Envelope of every business event (PRD section 9). */
export const BusinessEventEnvelope = z.object({
  id: z.uuid(),
  aggregateType: z.string(),
  aggregateId: z.string(),
  aggregateSeq: z.number().int().positive(),
  type: z.string(),
  schemaVersion: z.number().int().positive(),
  occurredAt: z.string(),
  payload: z.record(z.string(), z.unknown()),
});
export type BusinessEventEnvelope = z.infer<typeof BusinessEventEnvelope>;

const Colour = z.string().regex(/^#[0-9a-f]{6}$/);

/** Change to a company's settings: a new version with the given fields changed (PLT-03). */
export const CompanySettingsChange = z
  .object({
    legalNameEn: z.string().min(1).max(300),
    legalNameAr: z.string().min(1).max(300),
    crNumber: z.string().regex(/^\d{10}$/).nullable(),
    addressEn: z.string().max(500).nullable(),
    addressAr: z.string().max(500).nullable(),
    colorPrimary: Colour,
    colorAccent: Colour,
    colorTint: Colour,
    colorTextAccent: Colour,
    documentFont: z.string().min(1).max(100),
    procurementEnabled: z.boolean(),
  })
  .partial()
  .refine((o) => Object.keys(o).length > 0, "nothing to change");
export type CompanySettingsChange = z.infer<typeof CompanySettingsChange>;

/** Function mailboxes (D-103). */
export const Mailboxes = z.object({ erp: z.email(), pr: z.email(), store: z.email() });
export type Mailboxes = z.infer<typeof Mailboxes>;

export const NewDepartment = z.object({ companyId: z.uuid(), nameEn: z.string().min(1).max(200), nameAr: z.string().min(1).max(200) });
export const NewProject = z.object({
  companyId: z.uuid(),
  number: z.string().min(1).max(50),
  nameEn: z.string().min(1).max(200),
  nameAr: z.string().min(1).max(200),
});

/** Stand-in sign-in until Microsoft 365 is connected (D-108). */
export const DevSignInBody = z.object({ email: z.email(), passphrase: z.string().min(1).max(200) });
