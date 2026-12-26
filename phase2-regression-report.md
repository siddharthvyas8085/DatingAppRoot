# Phase 2 Regression Audit

> Historical baseline: 2026-10-13. The dated update at the end records the current chat, Supabase, and test status as of 2026-12-26; older statements below describe the original audit snapshot.

**Audit date:** 2026-10-13  
**Scope:** Phase 3 Prompt 00. This report reflects code and checks available in this workspace. It is not a production security certification or a claim that manual mobile flows passed.

## 1. Feature inventory

Statuses used below:

- **Implemented and verified** — relevant automated test passed.
- **Implemented but not fully verified** — implementation exists, but end-to-end/platform coverage is incomplete.
- **Partially implemented** — only some required behavior is present.
- **Not implemented** — no relevant implementation was found.
- **Blocked by configuration/external service** — implementation or verification depends on an unavailable/disabled service.

| Feature | Status | Evidence and gaps |
|---|---|---|
| Registration, login, JWT and protected endpoints | Implemented but not fully verified | FastAPI auth routes and custom JWT authentication are present. Password validation, protected profile access, and admin authentication tests pass. Full register/login/restore/logout flow was not exercised in a browser. |
| Expanded profile and profile editing | Implemented but not fully verified | Profile schemas/services, setup and account screens include extended fields. A backend test verifies extended-field persistence; full mobile edit/reload flow was not manually exercised. |
| Profile prompts and structured interests | Implemented but not fully verified | Fields are present in the profile contract/setup form. No separate end-to-end prompt/interests mobile persistence test was run. |
| Dating preferences | Implemented and verified | Preferences create/read/update and invalid age-range tests pass. |
| Discovery filtering and profile cards | Partially implemented | Backend discovery tests verify self-exclusion, age/gender/city rules and `Any` gender. The app has a profile card and a filter form. Distance is saved by the preferences model but is not applied in the discovery service; the mobile filter flow was lint/type-checked, not manually exercised. |
| Like | Implemented but not fully verified | Backend service rejects self-likes and duplicate likes in code; mutual-like flow is tested. Dedicated self/duplicate-like tests and full UI flow were not run. |
| Pass | Partially implemented | The Discover UI removes a passed profile from local in-memory state. No persisted pass/skip endpoint or backend record was found. |
| Mutual Like and Match | Implemented but not fully verified | Mutual-like match creation is covered by a passing backend test. Concurrent uniqueness and duplicate pair behavior were not exercised. |
| Chat list, conversation and message sending | Implemented but not fully verified | Message send/read routes verify match membership; tests cover a match member and rejection of a non-member. A complete two-user UI conversation was not manually exercised. |
| Daily Like limit and daily reset | Not implemented | No daily usage tracking or server-side limit enforcement was found. |
| Premium entitlement enforcement | Not implemented | No entitlement model or server-side premium authorization was found. |
| Super Like | Not implemented | No route, service or mobile flow was found. |
| Who Liked You | Not implemented | No dedicated capability or route was found. |
| Rewind | Not implemented | No persisted interaction history/reversal flow was found. |
| Advanced filters | Partially implemented | Gender, age range and city filtering exist. Distance is stored but not used for discovery; no premium advanced-filter enforcement exists. |
| In-app notifications | Not implemented | No notification API/storage or mobile notification inbox was found. |
| Block, Report and Unmatch | Implemented but not fully verified | Protected backend operations and a combined service test exist. Full cross-account UI and restriction-bypass cases were not exercised. |
| Verification status | Not implemented | No verification workflow or status enforcement was found. |
| AI profile assistant | Not implemented | No profile-writing assistant UI or endpoint was found. |
| AI icebreakers/message suggestions | Partially implemented | An authenticated message-suggestions endpoint and local context-aware suggestions exist. The mobile source does not call the endpoint. Optional OpenAI mode requires external configuration and its package is not listed in backend requirements. |
| Compatibility score and explanation | Not implemented | No implementation was found. |
| Smart discovery ordering | Not implemented | Discovery returns filtered candidates without an observed ranking/recommendation layer. |
| Profile completion | Partially implemented | Setup form computes completion progress; no persisted completion enforcement or discovery gating was verified. |
| Multiple photos | Partially implemented | A single profile image URL/photo field and an account photo update action exist. Multiple-photo storage, ordering, primary selection and deletion were not found. |
| Subscription UI and payment integration | Not implemented | No subscription/payment route or mobile flow was found. This remains deferred for owner review as requested. |
| Documentation/environment configuration | Implemented but not fully verified | README, `.env.example`, admin/test-data guides and `.gitignore` exist. `.env.example` sets `USE_SUPABASE=false`; Supabase connectivity is deliberately skipped in that mode. Production readiness of environment values has not been verified. |

## 2. Commands and checks

Executed from the configured Python 3.14.3 environment:

```text
python -m pytest -v
27 passed, 1 skipped, 1 warning
```

The skipped test is `tests/test_supabase_connection.py::test_supabase_connection`, which skips when `USE_SUPABASE=false`. The warning is Starlette's deprecation warning about using `httpx` with `starlette.testclient`.

Executed for the mobile app:

```text
npm run lint
npx tsc --noEmit
```

Both commands completed without reported lint or TypeScript diagnostics.

The backend health route has a passing automated test. `/docs` rendered the Swagger UI in the local browser. A separate browser request to `/health` did not load successfully, so a live-server health check is not claimed.

## 3. End-to-end and mobile verification

- The pytest fixture redirects CSV data to a per-test temporary directory and sets `USE_SUPABASE=false`; the full suite therefore did not use or modify the real CSV dataset.
- Automated tests cover preference/discovery rules, mutual-like match creation, match-member chat authorization, block/report/unmatch service behavior, admin access controls, health, repository behavior and seeder safety/idempotency.
- A single full two-account journey (registration through chat, notifications and safety actions) was not executed. There is no automated mobile end-to-end test runner configured.
- The mobile app's TypeScript/lint checks are static checks only. Device-specific iOS/Android behavior, browser permission flows and the authenticated UI journey remain unverified.
- The local browser resolved an unauthenticated request to the login screen; no test user was signed in for a full visual walkthrough.
- Like limits, premium entitlements, notifications, verification, Super Like, rewind and payment flows could not be tested because their implementation was not found.

## 4. Security, privacy and configuration findings

These are audit findings, not fixes applied in this regression-only prompt:

1. **Production JWT configuration must fail closed.** `backend/app/core/security.py` supplies a development JWT secret when `JWT_SECRET_KEY` is absent. Do not expose this service publicly unless a strong secret is explicitly configured and the application rejects unsafe production configuration.
2. **CORS is unrestricted.** `backend/app/main.py` allows all origins, methods and headers with credentials enabled. Restrict origins and methods before deployment.
3. **Supabase fallback is silent.** `backend/app/repositories/factory.py` returns CSV when Supabase is requested but credentials are missing or adapter construction fails. This can make an operator believe data is going to Supabase when it is not. Keep `USE_SUPABASE=false` until the migration plan explicitly resolves this behavior; do not test migration by simply turning the flag on.
4. **Profile visibility needs privacy review.** The authenticated `GET /profiles/{user_id}` endpoint returns the full `ProfileResponse` for any existing user ID. Review which personal/extended fields should be visible to another user and enforce the intended visibility policy before external beta.
5. **AI provider failures are hidden by fallback.** `backend/app/services/ai_service.py` catches provider exceptions and returns local suggestions without reporting the provider failure. This preserves availability but weakens operational observability.
6. **Mobile API host is development-specific.** `DatingApp/src/constants/config.ts` points to `127.0.0.1:8000`; this is not reachable as the developer's machine from most physical devices and must be environment-configurable before device testing/release.
7. **Location permission is not implemented.** No location permission integration or `expo-location` dependency was found. Phase 3 Prompt 12 now specifies a foreground-only request, explanation, opt-out, denial handling and manual city/distance fallback. No location code was added during this audit.

No `.env` contents, credentials, tokens, or user data were included in this report. `.gitignore` excludes `.env`; only the safe `.env.example` was inspected.

## 5. Bugs fixed and files changed

No application code or tests were changed during Prompt 00. The only deliverable added is this report. Supabase migration, subscription/payment work and other feature implementation have not begun.

## 6. Prioritized work before migration or external beta

1. **Complete deployment security configuration:** provide actual deployment-managed JWT secrets and CORS origins, then verify production startup and browser access in the target environment.
2. **Review data exposure:** define a field-level profile visibility contract and enforce it on profile reads.
3. **Add missing server-enforced dating behavior:** daily limits/entitlements (only after product rules are approved), persisted pass/interaction state, and discovery distance semantics.
4. **Add multi-user integration coverage:** registration/login, profiles/preferences, likes/match uniqueness, participant-only chat, block/unmatch effects and notifications when implemented.
5. **Complete privacy/safety controls:** location permission/opt-out, notification preferences, profile pause, deletion/retention and moderation workflows.
6. **Make mobile API configuration deployable:** support development/staging/production API origins, and exercise physical-device connectivity.
7. **Do not begin Supabase migration until the regression report and the separate schema/auth/data migration decisions have been reviewed.** Do not enable subscription/payment processing until provider and platform choices are approved.

## 7. External-service blockers and persistence state

- CSV remains the default persistence layer; automated tests explicitly disable Supabase.
- Supabase connectivity is unverified and was not enabled. Its test was skipped.
- OpenAI behavior is not verified against an external provider; local suggestions are the tested/available fallback.
- No payment provider is configured, and no real payment was attempted.
- The mobile API currently targets localhost, so remote-device verification requires configuration changes.

## Follow-up — Phase 3 safe configuration hardening

After the regression report was reviewed, production runtime configuration was hardened without enabling Supabase or payment features:

- Production startup now rejects a missing, placeholder, or shorter-than-32-character JWT secret.
- CORS no longer allows all origins/methods/headers. Development defaults to local Expo origins; production requires an explicit `CORS_ALLOWED_ORIGINS` list and rejects `*`.
- `.env.example` and the README now document the production requirements.
- These guards do not change local development defaults. They intentionally make production startup fail until safe deployment values are configured.

The API now generates an `X-Request-ID` for each response and logs request ID, method, status and elapsed time as structured log record fields. It deliberately omits URL path, client address and request/response contents to avoid leaking identifiers or personal data.

Validation after these changes: **38 passed, 1 skipped, 1 warning**. The Supabase connection test remains skipped because `USE_SUPABASE=false`. Added coverage verifies the production JWT/CORS configuration and request ID/log fields; a full deployment startup check with real production values was not performed.

The silent Supabase-to-CSV fallback and profile-field visibility findings above remain unresolved and are intentionally deferred for owner review. No Supabase setting was enabled or changed.

## Update — Messaging and Supabase Readiness (2026-12-26)

The one-to-one chat feature is now implemented and verified on CSV persistence. Mutual-like matching was already present and remains the gate for conversation access. Chat APIs validate authentication and match membership, derive sender/receiver IDs from the JWT and match, enforce a 2,000-character limit, paginate history, count unread messages, and mark only recipient-addressed messages read. The mobile app uses five-second polling; the browser smoke test observed a second user's reply without manually refreshing.

The final backend run completed with **46 passed, 1 skipped, 1 warning**. The skipped test is live Supabase connectivity; the warning is Starlette's `httpx` test-client deprecation. Expo lint and `npx tsc --noEmit` passed. The two-account browser smoke test used a temporary, isolated CSV directory, not the configured Supabase project.

The local backend `.env` now has `USE_SUPABASE=true`, which switches both the repository and authentication to Supabase. A read-only schema check confirms the configured project has the tested `profiles`, `likes`, and `matches` columns, but `messages.receiver_id` and `preferences.gender` are missing. No data was written during the schema checks. Do not use this project for friend testing until its schema and adapter contracts are repaired and verified.

CSV users such as the account in `backend/data/users.csv` are not Supabase Auth users. They cannot sign in while Supabase Auth is enabled unless they are separately provisioned/reset in Supabase Auth. The existing `migrate_auth_users_to_supabase.py` passes `password_hash` instead of a plaintext password to the Auth admin API and must not be used as-is. The Supabase repository also lacks persisted pass/interacted-profile behavior and the block/report/unmatch methods still used by the CSV safety service.

The inbox projection returns only the other user's ID, name, city, image URL, and server-calculated age; it excludes bio and exact birth date. Chat authorization is tested for missing/invalid JWTs, unrelated users, unmatch revocation, spoofed sender fields, malformed records, pagination, and read receipts. Supabase RLS, real-time publication, mobile device behavior, and hosted friend testing remain unverified. See [chat-messaging.md](chat-messaging.md) and [supabase-readiness.md](supabase-readiness.md) for current setup steps.

An unrelated onboarding issue was observed during the browser smoke setup: an empty optional `distance_km` is stored as a CSV empty string, while `/preferences/me` expects an integer. Supply a distance for current CSV testing or fix the serialization before relying on that optional field.
