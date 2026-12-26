# Test Data Guide

This project uses CSV files as the default local persistence layer. The seed utilities in `backend/scripts/seed_test_profiles.py` are intended only for local development and must never be used in production.

## Safety rules

- Only run seed commands in a development environment.
- Do not run against a live or shared environment.
- Never overwrite existing real profile data or user rows.
- Use the `--dry-run` option before a real seed.
- Keep `DATINGAPP_SEED_PASSWORD` in a local environment variable, not in source control.
- The seeder refuses to run when `APP_ENV=production` or when Supabase mode is enabled.

## Preview a seed

From the backend directory:

```bash
python scripts/seed_test_profiles.py --dry-run --count 50
```

## Seed 50 synthetic profiles

```bash
set DATINGAPP_SEED_PASSWORD=your_local_dev_password
python scripts/seed_test_profiles.py --count 50
```

On PowerShell:

```powershell
$env:DATINGAPP_SEED_PASSWORD="your_local_dev_password"
python scripts/seed_test_profiles.py --count 50
```

## Remove only generated records

```bash
python scripts/seed_test_profiles.py --clean
```

This removes only rows marked as test data. Existing real data is preserved.

## Notes

- Test accounts use `@example.test` email addresses.
- Generated profiles are marked with `is_test_data=true`.
- Passwords are hashed using the project’s existing password hashing service.
- The seed is idempotent: rerunning it does not create duplicates for the same email addresses.
