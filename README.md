# Dating App

A FastAPI backend plus Expo React Native mobile app for a dating-app MVP focused on local development and test-data workflows.

## Repository Layout

```text
DatingApp_Organized/
  .venv/                         # working Python environment for backend commands
  DatingAppRoot/
    backend/
      app/
        api/
        core/
        repositories/
        schemas/
        services/
        main.py
      data/                      # local CSV persistence
      scripts/
        provision_dev_admin.py
        seed_test_profiles.py
      tests/
      requirements.txt
    README.md
      chat-messaging.md
      development-admin.md
      phase2-regression-report.md
      supabase-readiness.md
      test-data.md
    test_cases.md
  DatingApp/                     # Expo mobile app
    src/
      app/
      components/
      constants/
      services/
    package.json
```

Note: `DatingApp` is the mobile application folder. The package name inside `DatingApp/package.json` is currently `"mobile"`, but there is no separate folder named `mobile`.

## Current Implementation

- Backend: FastAPI, Pydantic, JWT protected routes, local password hashing.
- Mobile: Expo Router with registration, login, profile setup, preferences, discovery, matches, chat, account, block/report/unmatch UI paths, and a visible Home / Discover / Matches / Account tab bar on web.
- Persistence: CSV when `USE_SUPABASE` is false or unset. The current local `.env` selects Supabase, but the live schema has known blockers; see [supabase-readiness.md](supabase-readiness.md).
- Supabase: optional repository and Supabase Auth paths are selected by `USE_SUPABASE`. Enabling it switches both persistence and authentication; CSV accounts are not automatically migrated. Current schema/repository blockers are recorded in [supabase-readiness.md](supabase-readiness.md).
- Auth: email/password registration, login, access tokens, `/auth/me`. With Supabase enabled, signup/login are handled by Supabase Auth, not `users.csv`.
- Profiles: basic and extended profile fields, including interests, languages, prompts, and other fields sent by the mobile profile form.
- Preferences/discovery: preference CRUD, discovery filtering, support for `Any` gender preference, dynamic age calculation.
- Matching: like users, prevent self-like/duplicate likes, create mutual matches.
- Chat: authenticated one-to-one conversations scoped to active matches, with paged history, unread counts, read receipts, and five-second mobile polling. See [chat messaging setup](chat-messaging.md) for API, CSV limits, and Supabase schema requirements.
- Safety: block, report, and unmatch in the CSV-backed local flow.
- Development admin: local-only provisioning script and protected admin routes.
- Test data: local-only synthetic profile seeding and cleanup script.

## Backend Setup

From the repository root:

```powershell
cd C:\Users\SISHAA\Desktop\Azure-DevOps-Learning\DatingApp_Organized
.venv\Scripts\activate
cd DatingAppRoot\backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health check:

```text
GET http://127.0.0.1:8000/health
```

## Mobile Setup

In a second terminal:

```powershell
cd C:\Users\SISHAA\Desktop\Azure-DevOps-Learning\DatingApp_Organized\DatingApp
npm install
npm run web
```

The mobile API base URL is currently set in `DatingApp/src/constants/config.ts`:

```text
http://127.0.0.1:8000
```

## Environment Notes

- Keep real secrets out of source control.
- `DatingAppRoot/backend/.env.example` documents supported variables. The local `backend/.env` is ignored by Git and must never be shared or committed.
- `APP_ENV=development` is required for development-only admin provisioning.
- Production requires an explicitly configured `JWT_SECRET_KEY` with at least 32 characters and a comma-separated `CORS_ALLOWED_ORIGINS` allowlist. The development JWT fallback and local Expo CORS origins are not for production.
- `USE_SUPABASE=false` or an unset value keeps the backend on CSV persistence and local password auth. `USE_SUPABASE=true` switches both to Supabase; verify the live schema and repository support first.
- Existing `users.csv` password hashes cannot be used directly by Supabase Auth. The current auth migration script is not safe to run as-is; see [supabase-readiness.md](supabase-readiness.md).
- `DATINGAPP_DATA_DIR` can override the CSV data directory; tests use this to avoid touching real `backend/data` files.
- Do not delete `DatingAppRoot/backend/data/*.csv` unless you intentionally want to remove local data.

## Synthetic Test Data

Preview seed:

```powershell
cd DatingAppRoot\backend
..\..\.venv\Scripts\python.exe scripts\seed_test_profiles.py --dry-run --count 50
```

Seed 50 profiles:

```powershell
$env:APP_ENV="development"
$env:USE_SUPABASE="false"
$env:DATINGAPP_SEED_PASSWORD="your_local_dev_password"
..\..\.venv\Scripts\python.exe scripts\seed_test_profiles.py --count 50
```

Clean only generated seed users/profiles/preferences:

```powershell
..\..\.venv\Scripts\python.exe scripts\seed_test_profiles.py --clean
```

## Development Admin

Provision a local development admin:

```powershell
cd DatingAppRoot\backend
$env:APP_ENV="development"
$env:DATINGAPP_ADMIN_EMAIL="admin@example.test"
$env:DATINGAPP_ADMIN_PASSWORD="your_secure_local_password"
..\..\.venv\Scripts\python.exe scripts\provision_dev_admin.py
```

If `DATINGAPP_ADMIN_PASSWORD` is not set, the script prompts securely. Admin provisioning refuses production-like environments and is idempotent.

Admin routes:

- `GET /admin/health`
- `GET /admin/users`

Ordinary authenticated users receive `403 Forbidden`. Missing/invalid authentication receives `401 Unauthorized`. `/admin/users` returns sanitized user metadata and does not return password hashes.

## Automated Checks

Last verified in this workspace:

```powershell
cd DatingAppRoot\backend
..\..\.venv\Scripts\python.exe -m compileall app scripts tests
..\..\.venv\Scripts\python.exe -m pytest -v
```

Current result (2026-12-26):

```text
46 passed, 1 skipped, 1 warning
```

Mobile lint:

```powershell
cd DatingApp
npm run lint
```

Result:

```text
passed
```

`npx tsc --noEmit` also passed. Mobile has no configured automated UI/e2e test script in `DatingApp/package.json`.

## Manual UI Testing Steps

Run the backend and mobile app first:

```powershell
# Terminal 1
cd DatingAppRoot\backend
..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

# Terminal 2
cd DatingApp
npm run web
```

Then test these flows from the browser/mobile UI:

1. Registration
   - Open the app.
   - Create a new account with an `@example.test` email and a strong password.
   - Expected: registration succeeds and the app moves into onboarding/profile setup.

2. Login and session restore
   - Log out or refresh the page, then log in with the same account.
   - Expected: token is stored and a completed account opens Discover; Home / Discover / Matches / Account navigation is visible, with no guest registration buttons.

3. Profile setup and edit
   - Fill name, date of birth, gender, city, occupation, bio, profile photo URL, education, languages, interests, and prompts.
   - Save the profile.
   - Return to account/profile screen.
   - Expected: extended fields such as interests, languages, and prompts are still visible after reload.

4. Preferences
   - Set preferred gender, age range, city, and distance.
   - Test invalid age range if the UI allows it.
   - Expected: valid preferences save; invalid inputs show an error.

5. Discovery
   - Seed test profiles first if there are no candidates.
   - Open Discover.
   - Expected: profiles exclude the current user and respect preferences; `Any` gender should still show candidates.
   - Like or pass until the candidate list is empty, open Filter, change the preferred gender, age range, or city, then apply.
   - Expected: the updated preferences are saved and Discover reloads with the refreshed matching profiles (or a clear empty state).

6. Like and match
   - Like a discovered profile.
   - With another test account, like the first account back.
   - Expected: mutual like creates a match and the match appears in Matches.

7. Chat
   - Open a match and send a message.
   - Refresh/reopen the chat.
   - Expected: messages remain visible and only match members can access the conversation.

8. Safety actions
   - From chat, use Report, Block, and Unmatch.
   - Expected: action succeeds; unmatch removes the match from the match list.

9. Admin route checks
   - Log in normally as a regular user and call `/admin/users` through an API client.
   - Expected: `403 Forbidden`.
   - Provision a development admin, log in as admin, call `/admin/users`.
   - Expected: `200 OK`, sanitized users, no `password_hash` field.

10. Persistence after restart
    - Stop and restart the backend.
    - Log in again and revisit profile, preferences, matches, and chat.
    - Expected: CSV-backed data remains available.

## Manual Checks

- A two-account browser smoke test covered Matches, opening Chat, sending a message, receiving a reply through polling, and read/unread state against an isolated CSV-backed backend.
- Full device-specific iOS/Android walkthrough and app-store builds were not performed.
- Push notifications and device permissions.
- Real payment/subscription flows.
- Supabase Auth and persistence are configured locally, but the live schema/repository audit found blockers; do not use it for friend testing yet. See [supabase-readiness.md](supabase-readiness.md).
- Any production admin process; only local development admin provisioning exists.

## Known Constraints

- Supabase migration and compatibility work are not complete. Enabling `USE_SUPABASE` does not migrate CSV users or data.
- Payment, subscription, Super Like, rewind, Who Liked You, push notifications, verification workflows, and production moderation tooling are not fully implemented.
- The local CSV repository is suitable for development/testing, not production.
- The mobile app has lint support but no configured automated unit/e2e test command.
