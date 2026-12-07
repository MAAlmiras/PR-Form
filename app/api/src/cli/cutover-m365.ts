/**
 * Run once before the web service restarts with AUTH_PROVIDER=entra and MAIL_TRANSPORT=graph (plan 1J).
 * Needs MIGRATION_DATABASE_URL_PLATFORM (owner); run it from the migrate service.
 */
import { cutoverToMicrosoft365 } from "../modules/platform/cutover.js";

const url = process.env.MIGRATION_DATABASE_URL_PLATFORM;
if (!url) throw new Error("MIGRATION_DATABASE_URL_PLATFORM is not set");
const r = await cutoverToMicrosoft365(url);
console.log(`cut-over done: ${r.sessions} sessions and ${r.devices} devices ended, ${r.messages} test messages deleted`);
