/**
 * Cut-over from the stand-ins to Microsoft 365 (plan phase 1J, D108-SEC-03), with the platform owner
 * connection: ends every session and trusted device made while the dev sign-in was on, and deletes the
 * in-app test mail, which holds codes in clear.
 */
import pg from "pg";

export async function cutoverToMicrosoft365(ownerUrl: string): Promise<{ sessions: number; devices: number; messages: number }> {
  const c = new pg.Client({ connectionString: ownerUrl });
  await c.connect();
  try {
    await c.query("BEGIN");
    const s = await c.query("UPDATE session SET revoked_at = now() WHERE revoked_at IS NULL");
    const d = await c.query("UPDATE trusted_device SET revoked_at = now() WHERE revoked_at IS NULL");
    const m = await c.query("DELETE FROM mail_message");
    await c.query("COMMIT");
    return { sessions: s.rowCount ?? 0, devices: d.rowCount ?? 0, messages: m.rowCount ?? 0 };
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    await c.end();
  }
}
