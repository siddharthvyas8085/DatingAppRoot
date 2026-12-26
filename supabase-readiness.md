# Supabase and Android Release Readiness

**Audit date:** 2026-12-26. The configured Supabase project is reachable, but the application is not ready for an external Android release. No public FastAPI deployment or release APK has been verified.

## Verified Supabase configuration

- The backend `.env` selects Supabase and contains server-side Supabase credentials. The credential values are intentionally not recorded here.
- A read-only request to `public.profiles` succeeded.
- Supabase Auth reports email signup enabled, email confirmation required, and phone signup disabled.
- Anonymous count-only requests returned zero visible rows for profiles, preferences, likes, matches, and messages. The server key saw profile, preference, and like rows. This is evidence of anonymous isolation; it does not verify the complete authenticated-user policy set.
- Registration and login use Supabase Auth. Protected FastAPI routes validate access tokens through Supabase Auth. Database calls use the backend server key, so API route authorization remains important and the key must never leave the backend.

## Live schema gaps

Read-only zero-row checks found these missing columns:

- `profiles`: `education`, `height`, `languages`, `interests`, `hobbies`, `dating_intention`, `smoking`, `drinking`, `diet`, `fitness`, `pets`, `relationship_preferences`, and `profile_prompts`.
- `preferences`: `gender` and `distance_km`.
- `messages`: `receiver_id`, `updated_at`, `is_read`, and `read_at`.
- The `passes`, `blocks`, and `reports` tables were not available.

The matching and safety repository methods have been added, and a migration with the missing columns, tables, indexes, and owner/participant RLS policies is at [20261226_supabase_release_readiness.sql](backend/migrations/20261226_supabase_release_readiness.sql). It has **not** been applied. Review its ID types and existing foreign keys/policies in the Supabase SQL Editor, back up the project, apply it to staging first, then verify `messages.receiver_id` backfill and authenticated access rules. Existing permissive policies must be reviewed because policies combine with OR semantics.

No profile-image upload to Supabase Storage is implemented. The mobile profile setup accepts a URL, and the current photo picker is web-only. No storage bucket or policy was verified.

## Existing CSV accounts

An account in `backend/data/users.csv` exists only in local CSV authentication unless it was separately created in Supabase Auth. Its bcrypt hash cannot be reversed. The configured backend uses Supabase Auth, so a CSV-only account cannot log in there. Do not run `backend/scripts/migrate_auth_users_to_supabase.py` as-is; it attempts to pass a password hash to Supabase Auth. Use a deliberate reset/recovery and ID-mapping plan, or register a new account and confirm its email.

## Deployment and mobile configuration

- The mobile `.env.local` points at a private laptop LAN address over HTTP. It cannot serve an installed APK when the laptop is off.
- Mobile release builds now require `EXPO_PUBLIC_API_URL` to be a public HTTPS origin. The preview profile builds an internal APK and reads Expo’s `preview` environment. The URL is not configured yet because no public API deployment exists.
- Backend production startup now requires Supabase and a server-side key and fails instead of falling back to CSV. The Dockerfile no longer copies local data. `/health/ready` checks Supabase connectivity.
- The Dockerfile is the current deployment artifact. Deploy it from `DatingAppRoot/backend` and set `APP_ENV=production`, `USE_SUPABASE=true`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SECRET_KEY`, a deployment-managed `JWT_SECRET_KEY` of at least 32 characters, and an explicit `CORS_ALLOWED_ORIGINS` list for any hosted web client.
- After the host provides an HTTPS URL, set `EXPO_PUBLIC_API_URL` in Expo’s `preview` environment. That value is public and is compiled into the app; all Supabase secret keys remain server-only.

## Verification status

The local backend suite passed 48 tests with one Supabase integration test skipped by local test isolation. The configured project was separately queried read-only. Mobile TypeScript and lint checks passed, and Expo reported the installed dependencies match the SDK. Full Supabase registration, profile, discovery, matching, messaging, refresh, and authenticated RLS journeys have not been run because the schema migration and public backend deployment remain pending.
