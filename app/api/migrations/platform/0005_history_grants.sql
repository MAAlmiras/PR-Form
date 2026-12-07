-- Versioned and history tables cannot be edited in place by the application (B1A-SEC-02).
-- Settings change by inserting a new version; grants and users change only in the columns listed.
DO $$
DECLARE app text := current_database() || '_app';
BEGIN
  EXECUTE format('REVOKE UPDATE ON company_settings, platform_setting, company FROM %I', app);
  EXECUTE format('REVOKE UPDATE ON user_role, user_company, app_user FROM %I', app);
  EXECUTE format('GRANT UPDATE (revoked_at, revoked_by) ON user_role, user_company TO %I', app);
  EXECUTE format('GRANT UPDATE (active, deactivated_at, display_name, job_title, locale) ON app_user TO %I', app);
  EXECUTE format('REVOKE UPDATE ON email_code FROM %I', app);
  EXECUTE format('GRANT UPDATE (attempts, consumed_at, cancelled_at) ON email_code TO %I', app);
  EXECUTE format('REVOKE UPDATE ON session FROM %I', app);
  EXECUTE format('GRANT UPDATE (last_seen_at, revoked_at) ON session TO %I', app);
  EXECUTE format('REVOKE UPDATE ON trusted_device FROM %I', app);
  EXECUTE format('GRANT UPDATE (revoked_at) ON trusted_device TO %I', app);
END $$;

-- Departments and projects are switched off, never edited or deleted (A-28).
DO $$
DECLARE app text := current_database() || '_app';
BEGIN
  EXECUTE format('REVOKE UPDATE ON department, project FROM %I', app);
  EXECUTE format('GRANT UPDATE (active) ON department, project TO %I', app);
END $$;
