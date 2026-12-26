# DatingApp — executionPhase3.md

# Phase 3 — Regression Validation, Supabase Migration & Production Readiness

This plan begins **only after Phase 2 feature implementation**. Do not assume every feature listed in Phase 2 is complete simply because its prompt was executed. The repository is the source of truth.

## Phase 3 goals

1. Validate the complete Phase 2 implementation before changing architecture.
2. Migrate persistence from temporary CSV repositories to Supabase/PostgreSQL safely.
3. Decide and execute the authentication migration without accidentally locking users out.
4. Add production-grade media storage, realtime chat and push notifications where appropriate.
5. Harden privacy, security, moderation, operations and release readiness.
6. Run a documented end-to-end beta-readiness test.

## Important project constraints

- Existing project: Python/FastAPI backend, React Native/Expo TypeScript mobile app.
- Current implementation may still use CSV repositories and custom JWT authentication. Inspect the repository and confirm before changing anything.
- Supabase project, tables and RLS policies were created manually earlier, but their current correctness and use by the application must be verified.
- Do not assume Supabase is already the live database just because its URL is configured.
- Keep secrets on the backend. Never put Supabase service-role keys, payment secrets, or private API keys in the mobile app.
- Preserve the existing API contracts where practical.
- Do not delete CSV data or remove the CSV fallback until migration has been verified and a rollback/export plan exists.
- Do not combine multiple prompts into one Codex task. Run one prompt, review the diff, test, then commit.
- Never weaken/delete tests just to get a green test run.
- Avoid microservices, Kubernetes, Kafka, and unnecessary infrastructure at this stage.
- Payment-provider selection must account for India, the target mobile platforms, app-store rules, and the actual subscription model. Do not assume a provider before reviewing current official requirements.

---

# Prompt 00 — Phase 2 Full Regression Audit (Run This First)

## Goal

Test the features implemented during Phase 2 end-to-end and report the actual state before starting Phase 3. This is an **audit/testing task**, not a feature-development task.

## Strict instructions

- Inspect the real repository before testing.
- Do not assume the implementation matches `executionPhase2.md`.
- Do not add new features.
- Do not perform the Supabase migration.
- Do not change authentication architecture.
- Do not make broad refactors.
- Fix only small, clearly demonstrated regressions that prevent existing features from working. If a fix is risky or changes behavior, report it separately and ask before proceeding.
- Never delete or weaken tests.
- Never use real payment transactions, real users' personal data, or production data for tests.
- Use isolated test data and temporary directories where possible. Do not corrupt development CSV files.

## Step 1 — Inventory the actual implementation

Inspect:

```text
backend/app/
backend/tests/
backend/requirements.txt
mobile/src/
mobile/package.json
.env.example
.gitignore
README.md
Root-level Markdown guides and reports
executionPhase2.md
```

If a listed file does not exist, record that fact rather than inventing it.

Create a feature inventory with these statuses:

```text
Implemented and verified
Implemented but not fully verified
Partially implemented
Not implemented
Blocked by configuration/external service
```

Check each feature actually present in the repository:

- Registration, login, JWT and protected endpoints
- Expanded profile and profile editing
- Profile prompts and structured interests
- Dating preferences
- Discovery filtering and profile cards
- Like and Pass
- Mutual Like and Match
- Chat list, conversation and message sending
- Daily Like limit and daily reset
- Premium entitlement enforcement
- Super Like
- Who Liked You
- Rewind
- Advanced filters
- In-app notifications
- Block, Report and Unmatch
- Verification status
- AI profile assistant
- AI icebreakers/message suggestions
- Compatibility score and explanation
- Smart discovery ordering
- Profile completion
- Multiple photos
- Subscription UI and payment integration, if implemented
- Documentation and environment configuration

Do not mark a feature verified just because a screen, endpoint, model or CSV file exists.

## Step 2 — Backend tests

Run the existing test suite from the correct backend directory:

```bash
pytest -v
```

Record the exact totals for passed, failed, skipped and warnings.

Add or run tests for missing high-risk cases where practical, without changing application behavior just to satisfy tests.

Verify:

- API startup and `/health`
- Swagger `/docs`
- Authentication and token validation
- User ownership checks
- Input validation and consistent errors
- CSV test-data isolation
- Repository create/read/update behavior
- Discovery excludes the authenticated user
- Likes cannot be duplicated or self-directed
- Match creation is unique and requires mutual interest
- Only match participants can read/send chat messages
- Like limits are enforced by the backend, not just the UI
- Premium features cannot be unlocked with a client-supplied flag
- Blocked/unmatched users cannot bypass restrictions
- Notifications are only visible to their owner
- Verification state cannot be self-assigned by a client
- AI failures/timeouts do not crash core dating flows
- Payment state cannot be forged by the client, if payment exists

Use temporary test data. Do not erase existing developer data.

## Step 3 — Mobile validation

Inspect the actual Expo setup and run the project’s existing supported checks, for example:

```bash
npx tsc --noEmit
npm run lint
```

Only run commands that exist in `package.json`; report if a script is absent.

Verify each available screen and its API integration:

- Register/login/logout and session restoration
- Profile create/read/update
- Preferences save/load
- Discovery, Like and Pass
- Match list
- Chat and message sending
- Daily Like limit and premium states
- Super Like and other implemented premium screens
- Block/Report/Unmatch
- AI loading/error states
- Subscription/payment UI, if present

Check loading, empty, validation, network-error and unauthenticated states. If a visual/manual device check is impossible in the current environment, say so explicitly; do not claim it passed.

## Step 4 — End-to-end multi-user flow

Using isolated test users A and B, test as much as possible:

```text
Register A and B
→ Login A and B
→ Create profiles
→ Save preferences
→ Discover eligible profiles
→ A likes B
→ B likes A
→ One match is created
→ Both participants can read/send messages
→ Notification is generated/read
→ Block, report and unmatch rules are enforced
```

Also test free/premium entitlements and usage limits without charging real money.

## Step 5 — Security/configuration review

Inspect `.env`, `.env.example`, `.gitignore`, logs and mobile configuration.

- Do not print secrets in the report.
- Confirm secrets are not committed or bundled in the mobile app.
- Check CORS, authentication and authorization.
- Check that client-supplied user IDs cannot impersonate another user.
- Check that personal data is not unnecessarily exposed in discovery, chat or error messages.
- Confirm CSV is still the active persistence layer or clearly identify any actual alternative.

## Step 6 — Deliverables

Create/update `phase2-regression-report.md` with:

1. Feature inventory and status
2. Commands executed
3. Test counts and failures
4. End-to-end results
5. Mobile checks that could/could not be verified
6. Bugs fixed and files changed
7. Security/privacy findings
8. External-service/configuration blockers
9. A prioritized list of issues to resolve before migration

Finish with a concise report in the Codex response. **Do not begin Prompt 01 until this report has been reviewed.**

---

# Prompt 01 — Supabase Readiness and Schema Audit

## Goal

Compare the current application data model with the existing Supabase schema and RLS policies before migration.

## Requirements

Inspect the real code, SQL/migration files if present, Supabase tables, environment-variable names and repository interfaces. Do not expose secrets.

Compare the actual app models and relationships for:

```text
users/authentication
profiles
preferences
likes/interactions
matches
messages
subscriptions/entitlements
notifications
blocks/reports
photos
verification
```

Only include tables/features that actually exist or are planned in the codebase.

Check primary keys, foreign keys, unique constraints, indexes, timestamps, deletion behavior, enum/status values and RLS policies. Pay special attention to:

- One profile per user
- One preference record per user, if that is the chosen model
- Unique interaction per actor/target according to the app rules
- Unique match per user pair
- Messages tied to a match and sender
- Subscription ownership and server-controlled status
- Notifications visible only to their owner
- Reports and blocks protected from unauthorized access

Do not assume the current RLS policies are correct merely because RLS is enabled.

## Constraints

- Do not switch the app to Supabase yet.
- Do not drop/recreate tables.
- Do not modify production data.
- Do not print credentials.

## Deliverable

Create `supabase-migration-audit.md` containing:

- Current application persistence/auth architecture
- Actual Supabase schema findings
- Schema mismatches
- RLS/security gaps
- Required SQL changes
- Proposed migration order
- Rollback approach
- Open decisions

Run existing tests and report results. No feature implementation in this prompt.

---

# Prompt 02 — Supabase Schema and RLS Corrections

## Goal

Apply only the schema and RLS corrections approved from Prompt 01.

## Requirements

- Use versioned SQL migration files checked into the repository.
- Prefer additive, reversible changes.
- Add necessary constraints/indexes and correct RLS policies.
- Test access as an anonymous user, authenticated user A, authenticated user B, and a trusted backend role where relevant.
- Verify users cannot read or modify another user's private records.
- Verify only match participants can access match messages.
- Ensure premium status, payment status and verification status cannot be self-assigned.
- Do not put service-role credentials in mobile code.
- Do not delete or migrate CSV data in this prompt.

If a change could destroy data or the current Supabase environment is unclear, stop and document the exact required manual approval rather than guessing.

## Deliverable

List SQL files changed, policies/constraints added, tests/checks performed and remaining risks.

---

# Prompt 03 — Supabase Persistence Adapter

## Goal

Implement a Supabase/PostgreSQL repository adapter behind the existing repository interfaces, while keeping the current application behavior and API contracts.

## Requirements

- Inspect current repository interfaces and CSV implementations.
- Implement the Supabase adapter for the domain entities that actually exist.
- Keep business rules in services, not duplicated in routes or repositories.
- Do not mix CSV and Supabase writes silently.
- Do not change the default persistence mode yet unless explicitly approved.
- Add repository contract tests that can run against isolated test data.
- Handle database errors safely without returning SQL details/secrets to clients.
- Use transactions or database constraints for operations requiring atomicity, especially match creation and entitlement usage.
- Avoid assuming CSV-style operations map directly to safe concurrent database writes.

## Deliverable

Document the adapter, configuration flags, test coverage and any unsupported operations. Existing CSV tests and API behavior must remain working.

---

# Prompt 04 — Data Migration and Reconciliation Tool

## Goal

Build a repeatable, safe tool to migrate existing CSV data to Supabase without losing relationships.

## Requirements

- Inspect real CSV headers and sample structure without exposing personal data.
- Support a dry-run mode by default.
- Validate required columns, identifiers, timestamps, duplicates and foreign-key relationships.
- Migrate in dependency order, such as users/auth identities first if applicable, then profiles/preferences/interactions/matches/messages and other implemented entities.
- Do not assume custom user IDs automatically correspond to Supabase Auth user IDs.
- Produce counts and a reconciliation report for every entity.
- Make reruns safe through idempotency/upsert strategy where appropriate.
- Never delete or overwrite the original CSV files.
- Do not log passwords, tokens, message bodies or other sensitive values.
- Stop safely on unresolved identity mapping or schema mismatch.

## Deliverable

A documented migration command, dry-run report format, recovery/rollback instructions and tests using synthetic data.

---

# Prompt 05 — Authentication Migration Decision and Plan

## Goal

Decide how to migrate the existing custom JWT authentication to Supabase Auth without locking users out.

## Requirements

Inspect the actual registration/login/token flow and the target Supabase configuration.

Document:

- Whether current passwords can be safely migrated
- How current user IDs map to Supabase Auth user IDs
- Whether a password-reset/re-registration path is needed
- How JWT validation will work after migration
- How mobile sessions and logout will work
- How protected FastAPI endpoints will identify the current user
- How to handle existing users during a transition
- Rollback and support plan

Do not assume password hashes are compatible with Supabase Auth. Do not copy hashes into Supabase or reset passwords without confirming the supported process.

## Deliverable

Create `auth-migration-plan.md` with a recommended approach and explicit user-impact notes. Do not switch authentication in this prompt.

---

# Prompt 06 — Supabase Auth Integration

## Goal

Implement the approved authentication migration from Prompt 05.

## Requirements

- Follow the current official Supabase Auth documentation.
- Keep Supabase secrets on the backend.
- Use supported client-side configuration only for public/anon access.
- Validate access tokens correctly on the backend.
- Keep ownership derived from the validated token.
- Implement registration, login, session restoration, logout and current-user lookup consistently.
- Handle expired/revoked/invalid tokens.
- Do not trust a user ID supplied by the client.
- Do not leave two competing authentication systems active without a documented transition strategy.
- Update mobile session storage using the existing Expo-compatible approach.
- Preserve clear error messages without exposing internal details.

## Testing

Test new-user registration/login, existing-user migration path, invalid credentials, token expiry, logout, protected routes and user-ID mapping. Use test accounts only.

---

# Prompt 07 — Switch Persistence to Supabase

## Goal

Switch the application to the verified Supabase repository after schema, adapter, data reconciliation and authentication requirements are satisfied.

## Preconditions

Do not proceed unless:

- Prompt 01 audit is reviewed
- Schema/RLS corrections are verified
- Repository adapter tests pass
- CSV migration/reconciliation has been tested
- Authentication/user-ID mapping is resolved
- A backup and rollback procedure exists

## Requirements

- Make the storage provider explicit in configuration.
- Fail clearly if Supabase is required but unavailable; do not silently fall back to CSV and split data between stores.
- Preserve API response contracts where practical.
- Use transactions/constraints for concurrency-sensitive operations.
- Keep CSV available for rollback until acceptance is complete, but do not perform uncontrolled dual writes.
- Add health diagnostics that do not reveal credentials.
- Update setup documentation.

## Verification

Run the full backend test suite, database integration tests and core mobile flows. Reconcile row counts and relationships. Document rollback steps.

---

# Prompt 08 — Cloud Photo Storage

## Goal

Implement reliable multiple-photo storage using an approved storage provider, preferably Supabase Storage if it fits the current project.

## Requirements

- Inspect the existing multiple-photo model and UI.
- Enforce file size, MIME type and image validation.
- Generate safe object paths; do not trust arbitrary client paths.
- Define public/private access intentionally.
- Use appropriate storage policies and authorization.
- Support upload, list, reorder, set primary and delete.
- Avoid exposing local filesystem paths.
- Do not store large image blobs in CSV or database rows.
- Handle upload failure and orphaned objects safely.
- Document image moderation and deletion implications.

Do not add face recognition or biometric verification.

---

# Prompt 09 — Real-Time Chat and Message Reliability

## Goal

Upgrade REST-based chat to real-time delivery only if the existing chat flow is already reliable.

## Requirements

- Inspect the current message API and data model first.
- Choose the simplest supported approach compatible with the current architecture, such as Supabase Realtime or a small backend-managed WebSocket layer.
- Continue to enforce match membership on every read/write/subscription path.
- Do not rely on channel names or client filtering as authorization.
- Handle reconnects, duplicate events, ordering, offline sends and stale sessions.
- Preserve REST history loading and provide a fallback if realtime disconnects.
- Avoid exposing private messages to non-participants.
- Do not introduce a third-party chat SDK without a clear need.

Test two authenticated users in one match and a third unrelated user attempting access.

---

# Prompt 10 — Push Notifications

## Goal

Add push notifications for important user-visible events.

Events may include:

```text
New match
New message
Super Like
Important account/security event
```

## Requirements

- Inspect the current in-app notification implementation first.
- Use the supported Expo push-notification approach for the project's actual Expo SDK.
- Store device tokens securely and support token refresh/removal.
- Send notifications from a trusted backend, not directly from an untrusted client.
- Do not include sensitive message content by default in lock-screen notifications.
- Handle permission denial, invalid tokens and provider errors.
- Avoid sending duplicate notifications for repeated events.
- Document local development and production setup.

---

# Prompt 11 — Payment/Subscription Production Readiness

## Goal

Audit the subscription implementation and prepare a compliant payment integration.

## Requirements

Before coding, verify current official requirements for the chosen provider and target distribution platforms. The correct payment mechanism may differ between web payments and digital subscriptions sold inside mobile apps.

Document:

- Target platforms and distribution model
- Provider choice and rationale
- Product/plan identifiers
- Trial, renewal, cancellation, refund and expiry behavior
- Server-side payment verification and webhook signature validation
- Idempotency and duplicate event handling
- Subscription entitlement lifecycle
- Tax/receipt and customer-support considerations relevant to launch

Never store card details. Never trust client-reported payment success. Never put payment secrets in mobile code. Do not execute real charges during tests.

Implement only after the provider and platform approach is approved.

---

# Prompt 12 — Privacy, Consent and Account Controls

## Goal

Add the account/privacy controls needed before external beta.

## Requirements

Review the actual data collected and add appropriate UI/API support for:

- Privacy notice and consent records where required
- Location permission explanation, an explicit in-context OS permission request, and opt-out
- Notification preferences
- Discovery visibility/pause profile
- Account deactivation
- Account deletion request and documented deletion/anonymization behavior
- Data retention and deletion across profiles, photos, messages, reports, logs and backups
- Blocking and reporting controls
- User-facing safety guidance

### Location access behavior

- Inspect the current Expo SDK and platform configuration, then use a location API supported by the project; do not assume a location library is already installed.
- Explain why location is useful (for example, showing nearby discovery profiles) before requesting foreground location permission. Request permission only after a clear user action or onboarding choice, not on app launch.
- Request foreground access only. Do not request background location or track location continuously.
- If permission is granted, obtain only the location data needed for the user-requested nearby discovery behavior. Do not expose precise coordinates to other users; prefer deriving or storing an appropriately coarse location on the trusted backend if persistence is required.
- If permission is denied, restricted, unavailable, or later revoked, keep the app usable and provide a manual city/distance option. Explain how the user can change permission in device settings without repeatedly prompting.
- Provide a persistent, understandable opt-out and document whether any previously stored location is cleared or retained when the user opts out.
- Handle web permission support and browser denial separately from iOS/Android. Never claim permission was granted unless the platform confirms it.

Test first-time grant, denial, later grant through settings, permission revocation, unsupported/browser-restricted environments, opt-out, and manual-location fallback. Verify the app does not make background location requests or leak precise coordinates through discovery responses, logs, or analytics.

Do not claim legal compliance merely because a screen exists. Flag jurisdiction-specific questions for qualified review.

---

# Prompt 13 — Admin and Moderation Foundation

## Goal

Create a minimal secure moderation workflow.

## Requirements

- Define a separate admin/moderator authorization model.
- Never grant admin access from a client-editable profile field.
- Provide protected access to user reports and moderation status.
- Support reviewing reports, taking documented actions and recording audit events.
- Restrict access to private user data to what moderation requires.
- Avoid exposing report authors to reported users.
- Do not create an unrestricted admin endpoint.
- Add tests proving ordinary users cannot access moderation APIs.

Start with the smallest functional admin workflow; do not build an elaborate analytics dashboard yet.

---

# Prompt 14 — Rate Limiting, Abuse Prevention and Observability

## Goal

Improve operational reliability and reduce abuse before beta.

## Requirements

Inspect hosting and architecture before choosing tools.

Add proportionate controls for:

- Login/register abuse
- Message spam
- Repeated likes and Super Likes
- AI endpoint abuse/cost
- Upload abuse
- Report spam
- Expensive discovery queries

Add structured logs, request IDs and basic health/readiness checks. Do not log passwords, access tokens, private message content or payment secrets.

Do not introduce Redis or other infrastructure unless the current deployment genuinely needs it. Document current limits and production recommendations.

---

# Prompt 15 — CI, Release and Environment Separation

## Goal

Prepare repeatable development, staging and production workflows.

## Requirements

- Inspect existing GitHub/Azure DevOps setup before choosing a workflow.
- Add CI checks for backend tests, mobile TypeScript/lint and applicable integration tests.
- Separate development/staging/production configuration.
- Keep secrets in the deployment platform's secret store.
- Add database migration instructions and a rollback/recovery checklist.
- Pin/document supported runtime versions.
- Ensure no real user data or secrets are in test fixtures.
- Document build and release steps for the actual deployment targets.

Do not introduce a new CI provider if an existing workflow can be improved.

---

# Prompt 16 — Beta Readiness and Load/Security Test

## Goal

Test the migrated application in a staging environment before inviting external beta users.

## Requirements

Run an end-to-end flow with multiple synthetic accounts:

```text
Register/login
→ Complete profile
→ Set preferences
→ Discover
→ Like/Pass/Super Like
→ Match
→ Chat
→ Notifications
→ Premium entitlement test
→ Block/report/unmatch
→ Account/privacy controls
```

Test concurrent likes/match creation and concurrent message sending where practical.

Verify authorization, RLS, rate limits, upload rules, webhook verification (with provider test mode), AI failure behavior and recovery from service outages.

Do not run load tests against production or use real payments without explicit authorization.

Record test environment, test data, exact commands, results, defects, severity and remaining risks. Do not claim a feature is verified if it was not exercised.

---

# Prompt 17 — Documentation and Final Phase 3 Audit

## Goal

Update the README and create a clear release checklist.

Document actual status for:

```text
Architecture
Supabase schema/RLS
Authentication
Repositories and persistence
Data migration
Media storage
Discovery and matching
Chat/realtime
Notifications
Subscriptions/payments
Privacy controls
Moderation
Monitoring
CI/CD
Environment variables
Testing
Deployment and rollback
```

Label every item:

```text
Verified complete
Implemented but not verified
In progress
Not implemented
Blocked
```

Run all relevant tests and report exact results. Inspect git diff for accidental changes, secrets and unrelated refactors.

Final report must include:

- Files changed
- Tests passed/failed/skipped
- Data migration reconciliation
- Security/privacy findings
- Known limitations
- Rollback readiness
- Whether CSV is still active
- Whether Supabase Auth and persistence are actually active
- Whether the app is safe for a limited internal beta, and why

Do not declare production-ready solely because tests pass.

---

# Recommended Execution Order

```text
00  Phase 2 regression audit (must run first)
01  Supabase readiness/schema audit
02  Correct schema and RLS
03  Supabase repository adapter
04  CSV data migration/reconciliation tool
05  Authentication migration plan
06  Supabase Auth integration
07  Switch persistence to Supabase
08  Cloud photo storage
09  Real-time chat
10  Push notifications
11  Payment/subscription production readiness
12  Privacy, consent and account controls
13  Admin/moderation
14  Rate limiting and observability
15  CI/release/environment separation
16  Beta readiness testing
17  Documentation and final audit
```

The order may be adjusted only when a documented technical dependency requires it. Do not skip the regression audit or migration safety gates.

## Phase 3 success criteria

Phase 3 is complete only when the application has:

- A verified Phase 2 regression report
- A tested and documented Supabase schema/RLS design
- A safe, reconciled persistence migration
- An explicit, tested authentication strategy
- No silent split between CSV and Supabase
- Protected photos, chats, notifications and premium entitlements
- Documented privacy, safety and account controls
- Repeatable tests and deployment instructions
- A tested rollback/recovery plan
- An honest beta-readiness report

Passing tests alone does not establish production readiness.
