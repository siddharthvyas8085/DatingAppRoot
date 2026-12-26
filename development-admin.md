# Development Admin Guide

This project supports one local development-only admin account. It is not a production admin setup and should never be used on shared or live data.

## Security rules

- Never commit the admin password to source control.
- Never use a production-like password or a real user’s password.
- Set credentials in a local environment or ask for a secure prompt at runtime.
- The admin account exists only for local development and must be isolated from production data.

## Provision the admin account

From the backend directory, run:

```bash
set APP_ENV=development
set DATINGAPP_ADMIN_EMAIL=admin@example.test
set DATINGAPP_ADMIN_PASSWORD=your_secure_local_password
python scripts/provision_dev_admin.py
```

This creates the admin user only if it does not already exist.

On PowerShell:

```powershell
$env:APP_ENV="development"
$env:DATINGAPP_ADMIN_EMAIL="admin@example.test"
$env:DATINGAPP_ADMIN_PASSWORD="your_secure_local_password"
python scripts/provision_dev_admin.py
```

If `DATINGAPP_ADMIN_PASSWORD` is not set, the script prompts for it without echoing the value.

## Login as admin

Use the normal auth flow:

- POST `/auth/login`
- Email: the admin email value you configured
- Password: the secure local admin password

The token will include the user ID and the `role` field is checked on the backend for admin-only routes.

## Protected admin routes

Admin-only endpoints are guarded with server-side checks. Example:

- `GET /admin/health`
- `GET /admin/users`

Ordinary users receive `403 Forbidden` when they attempt to access these endpoints.

The admin user listing returns only non-sensitive account metadata. Password hashes are never returned by the admin API.

## Disable or remove the admin account

To clean up only the local development admin user, remove the matching test-data entry using the CSV cleanup utility or delete the generated row manually.

Do not delete unrelated user data. Only remove the rows created for local development.
