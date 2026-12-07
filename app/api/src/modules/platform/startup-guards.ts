/**
 * Start-up checks against the database (D108-SEC-01, D108-SEC-03).
 *
 * - A production server writes a "deployment=production" marker once. Any server that later starts on
 *   that database with a stand-in (dev sign-in or in-app outbox) refuses to start, even if its variables
 *   say staging.
 * - A server that starts with Microsoft 365 sign-in refuses while sessions from the dev sign-in are still
 *   live or test mail is still stored: the cut-over (cli/cutover-m365) must run first.
 */
import { type Kysely, sql } from "kysely";
import type { Config } from "../../config.js";
import type { PlatformDb } from "../../shared/db.js";

export async function startupGuards(config: Config, db: Kysely<PlatformDb>, now = new Date()): Promise<void> {
  const marker = await db.selectFrom("platform_setting").select("value").where("key", "=", "deployment").orderBy("version", "desc").limit(1).executeTakeFirst();
  const isProductionDb = (marker?.value as { env?: string } | undefined)?.env === "production";
  const standIns = config.AUTH_PROVIDER === "dev" || config.MAIL_TRANSPORT !== "graph";

  if (config.APP_ENV === "production" && !isProductionDb) {
    await db.insertInto("platform_setting").values({ key: "deployment", version: 1, value: JSON.stringify({ env: "production" }), created_by: null }).onConflict((oc) => oc.doNothing()).execute();
  }
  if ((isProductionDb || config.APP_ENV === "production") && standIns) {
    throw new Error("Refusing to start: this is the production database and a stand-in (dev sign-in or in-app mail) is configured.");
  }

  if (config.AUTH_PROVIDER === "entra") {
    const devSessions = await db
      .selectFrom("session")
      .select("user_id")
      .where(sql<boolean>`'dev' = ANY(amr)`)
      .where("revoked_at", "is", null)
      .where("absolute_expires_at", ">", now)
      .limit(1)
      .execute();
    if (devSessions.length) throw new Error("Refusing to start with Microsoft 365 sign-in: sessions from the dev sign-in are still live. Run the cut-over first (cli/cutover-m365).");
  }
  if (config.MAIL_TRANSPORT === "graph") {
    const stored = await db.selectFrom("mail_message").select("id").limit(1).execute();
    if (stored.length) throw new Error("Refusing to start with Graph mail: test mail is still stored. Run the cut-over first (cli/cutover-m365).");
  }
}
