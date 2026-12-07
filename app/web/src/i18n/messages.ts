/**
 * Interface strings in English and Arabic (PLT-13, NFR-08). Both catalogues must have the same keys;
 * a test fails the build otherwise. Arabic is written natively, never translated word for word.
 */
export const en = {
  appName: "Almiras ERP",
  language: "العربية",
  signInTitle: "Sign in",
  signInLead: "Use your Microsoft 365 work account.",
  signInButton: "Sign in with Microsoft",
  deviceTitle: "Confirm this device",
  deviceLead: "We emailed a 6-digit code to your work address. It is valid for 10 minutes.",
  deviceCodeLabel: "Code",
  deviceConfirm: "Confirm",
  deviceResend: "Send a new code",
  deviceSent: "A new code is on its way.",
  deviceWait: "Please wait a little before asking for another code.",
  deviceMailFailed: "We could not send the code. Try again in a moment.",
  deviceInvalid: "That code is not valid. Check it and try again.",
  deviceLocked: "Too many tries. Signing in is paused for 15 minutes.",
  homeTitle: "Welcome",
  homeLead: "Your module opens here once its screens are ready.",
  homeRoles: "Your roles",
  homeCompanies: "Your companies",
  signOut: "Sign out",
  loading: "Loading…",
  errorGeneric: "Something went wrong. Please try again.",
  role_applicant: "Applicant",
  role_store_manager: "Store manager",
  role_procurement_manager: "Procurement manager",
  role_viewer: "Viewer",
  role_super_admin: "Super admin",
} as const;

export type MessageKey = keyof typeof en;

export const ar: Record<MessageKey, string> = {
  appName: "منصة المراس",
  language: "English",
  signInTitle: "تسجيل الدخول",
  signInLead: "ادخل بحساب العمل في Microsoft 365.",
  signInButton: "الدخول عبر Microsoft",
  deviceTitle: "تأكيد هذا الجهاز",
  deviceLead: "أرسلنا إلى بريد العمل رمزًا من ست خانات، صالحًا عشر دقائق.",
  deviceCodeLabel: "الرمز",
  deviceConfirm: "تأكيد",
  deviceResend: "أرسل رمزًا جديدًا",
  deviceSent: "الرمز الجديد في الطريق إليك.",
  deviceWait: "انتظر قليلًا قبل طلب رمز آخر.",
  deviceMailFailed: "تعذّر إرسال الرمز. حاول بعد لحظات.",
  deviceInvalid: "الرمز غير صحيح. راجعه وحاول مرة أخرى.",
  deviceLocked: "تجاوزت عدد المحاولات، وتوقف الدخول ربع ساعة.",
  homeTitle: "أهلًا بك",
  homeLead: "ستفتح وحدتك هنا حين تجهز شاشاتها.",
  homeRoles: "أدوارك",
  homeCompanies: "شركاتك",
  signOut: "تسجيل الخروج",
  loading: "جارٍ التحميل…",
  errorGeneric: "حدث خطأ. حاول مرة أخرى.",
  role_applicant: "مقدّم الطلب",
  role_store_manager: "أمين المستودع",
  role_procurement_manager: "مدير المشتريات",
  role_viewer: "مطّلع",
  role_super_admin: "المشرف العام",
};

export const catalogues = { en, ar } as const;
export type Lang = keyof typeof catalogues;
