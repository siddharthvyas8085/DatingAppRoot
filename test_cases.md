# DatingApp — Complete Implementation, Test Data, Admin Access & Manual QA

You are working inside my consolidated DatingApp project. The project has a backend and mobile app. First inspect the actual codebase, existing cleanup/test report, documentation, and project structure. Then implement the tasks below in a controlled, test-driven way.

## CRITICAL RULES

1. Preserve all currently working features and existing business logic.
2. Do not perform a large rewrite or introduce unnecessary architecture.
3. Do not claim a feature is implemented without verifying its code and behavior.
4. Do not delete or overwrite existing user data, CSV files, environment configuration, or project history.
5. Keep the current persistence architecture unless a change is absolutely necessary and approved. Do not migrate to Supabase as part of this task.
6. Do not weaken or delete existing tests to make them pass.
7. Do not hardcode real credentials, API keys, payment secrets, or production passwords.
8. Use the existing framework, package versions, naming conventions, and architecture wherever practical.
9. Work in small stages. After each stage, run relevant tests and review the changed files.
10. Do not stop after creating a plan. Implement safe, necessary changes and document anything blocked or requiring my manual action.


# TASK 1 — CREATE 50 SYNTHETIcd C:\Users\SISHAA\Desktop\Azure-DevOps-Learning\DatingApp_Organized\DatingAppRoot\backend
python scripts/seed_test_profiles.py --dry-run --count 50C TEST PROFILES

Create a safe, repeatable development-only seeding utility to generate approximately 50 synthetic dating profiles.

Inspect the actual profile schema, validation rules, repository interfaces, and CSV format first. Generate records that comply with the existing implementation.

Requirements:

- Generate exactly 50 test profiles when run in a fresh test dataset.
- Use clearly synthetic names, bios, interests, occupations, cities, profile prompts, and preferences.
- Include diverse but respectful Indian contexts, cities, languages/interests, and realistic profile completeness.
- Generate appropriate dates of birth for adult profiles only. Never create profiles representing minors.
- Generate a useful mixture of profile completion levels and preference configurations to exercise discovery, matching, filtering, empty states, and validation.
- Avoid real people's personal information and never scrape dating-app users or personal social media.
- Use reserved example emails or clearly fake test addresses. Ensure no messages can accidentally be sent to real people.
- Mark every generated record unmistakably as test data, using an existing test-data field if one exists or a safe, documented mechanism that does not break the schema.
- Do not overwrite existing profiles, reuse real user IDs, reset the database, or delete existing CSV rows.
- Ensure the seeder is idempotent: running it again must not create duplicate test accounts or duplicate profile records.
- Provide a dry-run/preview option and a clear summary of records to be created.
- Store or derive test-data ownership so generated records can be removed selectively without affecting real data.
- Hash test passwords using the application's existing password-hashing service. Never store plaintext passwords in user records.
- Use the existing repository/service layer rather than bypassing application validation.
- Keep the seeder development/test-only, with an explicit safety guard that refuses to run against a production environment.

## Profile images

Use one of these options, in order of preference:

1. Existing local sample assets with suitable licenses.
2. Public-domain or permissively licensed profile-like images with verifiable usage terms.
3. Generated abstract avatars or initials-based placeholders created locally.

Do not download random real people's photos and represent them as consenting dating-app users. Do not rely on TensorFlow datasets unless their licensing, intended use, and contents are suitable for this purpose. Do not scrape third-party websites.

If suitable images cannot be obtained or licensing cannot be verified, use locally generated initials-based avatars or neutral placeholders. Keep the image setup deterministic and reliable offline.

Use unique avatar assignments where possible, and ensure missing or unavailable images never break profile rendering.

## Seeding deliverables

Create or update:

- A seeding script in an appropriate existing development/scripts directory.
- A short guide at `test-data.md`.
- A documented command to preview and seed 50 profiles.
- A documented command to remove only the generated test records.
- Tests verifying the profile count, schema validity, idempotency, and protection of existing records.

Do not print passwords or secrets in logs. If test login credentials must be provided, use documented development-only credentials stored outside source control or a safe local test configuration.

# TASK 2 — DEVELOPMENT ADMIN ACCOUNT

Inspect the current authentication and authorization implementation before making changes.

Create a secure, repeatable way to provision one development-only administrator account.

Requirements:

1. Use the existing authentication system, password hashing, and JWT/session mechanism.
2. Provision the account through an explicit local development command or seeding utility.
3. Do not hardcode a reusable admin password in source code, documentation, tests, or committed environment files.
4. Read credentials from local environment variables or use an interactive secure password prompt supported by the project's tooling.
5. Fail closed if the application environment is production or cannot be determined safely.
6. Ensure repeated execution does not create duplicate admin users.
7. Clearly distinguish the admin role from ordinary users using server-side authorization.
8. Protect administrative API routes with backend authorization checks. Hiding admin screens in the mobile app is not sufficient.
9. Do not grant admin privileges based only on a user-supplied request field, email address, username, or client-side flag.
10. Add tests proving that ordinary users cannot access administrative operations and that unauthenticated requests are rejected.
11. Keep the development admin separate from production account provisioning.
12. Never bypass authentication, password verification, token validation, or authorization for convenience.

The development admin should have unrestricted access to supported administrative/testing operations within the isolated development environment, such as inspecting test data, managing synthetic profiles, and reviewing moderation test records.

This does not mean bypassing security checks, exposing passwords or tokens, or automatically granting access to production data. Preserve audit logging for sensitive administrative actions where appropriate.

If there is no role/permission system, implement the smallest compatible server-side role mechanism needed. Avoid a large permissions framework.

Do not add payment bypasses to ordinary accounts. For testing premium features, use a separate development-only entitlement fixture or test helper that cannot be activated in production.

Document how to provision, log in as, and safely disable the development admin account in `development-admin.md`.

# TASK 3 — COMPLETE PARTIALLY IMPLEMENTED OR MISSING FEATURES

Inspect the actual codebase, prior execution plans, and current regression reports. Build a feature matrix for all promised DatingApp features.

Include, where applicable:

- Authentication and account/session management.
- Strong profiles, photos, prompts, and interests.
- Preferences and discovery.
- Like/pass and duplicate-like handling.
- Mutual matching and unmatching.
- Chat and message authorization.
- Daily free-like limits.
- Premium entitlements and subscription status.
- Super Like, Who Liked You, rewind, and advanced filters.
- Notifications.
- Block, report, moderation, and verification.
- AI profile helper, icebreakers, compatibility, and smart discovery.
- Subscription and payment integration.
- Admin access and account/data controls.

Classify each feature as:

- Implemented and verified.
- Implemented but failing tests.
- Partially implemented.
- Not implemented.
- Blocked by external credentials or services.
- Requires manual verification.

For each incomplete feature, record the evidence, missing behavior, dependencies, and acceptance criteria.

Then complete missing or partial features in priority order:

**Priority 1 — Core app reliability**
- Registration, login, logout, session restoration.
- Profile CRUD and validation.
- Preferences and discovery.
- Like/pass and unique mutual matches.
- Chat and server-side authorization, if in scope.
- Correct daily limits and server-side premium entitlements.
- Data persistence and error handling.

**Priority 2 — Safety and integrity**
- Block/report/unmatch.
- Access-control checks and input validation.
- Notification ownership and privacy.
- Account-data controls where supported.
- Safe handling of test data and admin permissions.

**Priority 3 — Premium and advanced features**
- Super Like, rewind, Who Liked You, and advanced filters.
- Subscription state and payment verification.
- AI features, compatibility, and smart discovery.
- Verification and moderation workflows.

Implementation rules:

- Follow the existing architecture and keep changes focused.
- Use existing dependencies when possible.
- Add or update automated tests for every changed feature.
- Validate authorization and business rules on the backend, not just in the mobile UI.
- Handle loading, empty, error, and success states in the mobile UI.
- Ensure retries, duplicate requests, and failures do not corrupt data.
- Do not pretend an external payment, push-notification, storage, or AI service is operational when credentials or configuration are missing.
- For payments, never grant production premium entitlements based solely on a client success message; validate payment status through the appropriate trusted server-side flow.
- Do not invent payment-provider behavior or ignore current platform requirements. If official provider/platform documentation or credentials are required, document the blocker and provide a safe integration boundary.
- If a feature cannot be safely completed without a product decision, external credential, or significant architecture change, implement what can be verified and document the precise decision required rather than guessing.
- Do not mark a feature complete just because its UI exists.

# TASK 4 — AUTOMATED REGRESSION TESTING

After implementation, run the tests supported by the current project.

Backend:
- Run `python -m pytest -v` from the correct backend directory.
- Run applicable syntax/import checks and existing lint/type checks.
- Verify registration, login, profile operations, preferences, discovery, likes, matching, chat authorization, limits, entitlements, and safety controls where implemented.
- Test invalid inputs, unauthorized access, duplicate requests, and failure cases.
- Verify the seeder and admin provisioning safety guards.

Mobile:
- Inspect `package.json` before selecting commands.
- Run the existing TypeScript, lint, unit-test, and build/start checks that are supported.
- Verify navigation, API integration, login/session restoration, loading states, empty states, and error states.
- Identify device-specific behavior that cannot be verified in the current environment.

End-to-end:
- Use synthetic test accounts.
- Exercise registration → profile → preferences → discovery → mutual like → match → chat, where implemented.
- Exercise free-limit exhaustion and development-only premium entitlements.
- Verify an ordinary user cannot access admin functions.
- Verify the test data can be seeded and selectively removed without touching existing data.
- Confirm that the app remains usable after restarting the backend.

Do not delete, weaken, skip, or silently alter tests just to obtain a passing result.


# TASK 5 — MANUAL TESTING GUIDE

Review the actual application and all automated test results. Identify every meaningful check that cannot be completed automatically in this environment.

Create `manual-testing-guide.md` with clear, beginner-friendly, step-by-step instructions.

For every manual test, include:

- Test ID and feature name.
- Purpose.
- Preconditions and test accounts/data required.
- Exact commands to start the backend and mobile app, using the actual scripts and paths in this repository.
- Exact screen, button, field, or API action to use.
- Sample test input.
- Expected result.
- How to verify the result.
- Negative/error case to test.
- Actual result and pass/fail field for me to fill in.
- Troubleshooting guidance.

Cover applicable areas:

1. Environment setup and application startup.
2. Registration, login, logout, token persistence, and session restoration.
3. Profile creation, editing, validation, prompts, interests, and photo uploads.
4. Preferences and discovery.
5. Like/pass behavior, duplicate likes, matching, and unmatching.
6. Daily like limits, premium entitlements, Super Like, rewind, and advanced filters.
7. Chat, message delivery, unauthorized access, and conversation membership.
8. Notifications and notification permissions.
9. Block, report, moderation, and verification.
10. AI profile assistance, icebreakers, compatibility, and smart discovery.
11. Subscription and payment flows, including failed, cancelled, and pending payments where implemented.
12. Admin access and administrative actions.
13. Responsive mobile UI, keyboard behavior, empty states, loading indicators, and network failures.
14. Data persistence after restarting the backend.
15. Security checks for unauthorized API requests and access to another user's data.
16. CSV data integrity and any external service integration.

Do not invent screen names, endpoints, credentials, or buttons. Derive them from the actual repository. Mark missing features as not implemented and explain the manual check that will become available once they are implemented.

Clearly distinguish automated tests, tests I must perform manually, and tests requiring external credentials or devices.


# TASK 6 — REPORTS AND FINAL HANDOFF

Create or update:

- `manual-testing-guide.md`
- `test-data.md`
- `development-admin.md`
- `feature-completion-report.md`
- `implementation-and-test-report.md`

The final report must include:

1. Final project structure.
2. Feature matrix with actual implementation status.
3. Files changed and the purpose of each change.
4. Features completed and their acceptance-test results.
5. Features still blocked, including exact missing credentials, decisions, or external services.
6. Backend test command and exact pass/fail/skip counts.
7. Mobile check commands and exact results.
8. End-to-end scenarios actually performed.
9. Seeding command, expected number of synthetic profiles, and cleanup command.
10. Development admin provisioning instructions without exposing credentials.
11. Manual testing steps I must perform, in execution order.
12. Data backup and recovery precautions.
13. Security findings and unresolved risks.
14. Final verdict: READY FOR MANUAL VERIFICATION or NOT READY.

## EXECUTION ORDER

1. Inspect the codebase and existing reports.
2. Create the feature matrix and implementation plan.
3. Implement the manual testing guide.
4. Implement safe synthetic test-data seeding.
5. Implement the development-only admin provisioning and authorization.
6. Complete the highest-priority missing features in small increments.
7. Run automated regression tests after each meaningful change.
8. Produce the final reports and manual handoff instructions.

Begin by auditing the real repository. Do not assume that a feature exists merely because it appears in a previous plan. Implement and test as much as safely possible, but never risk existing user data or production security to complete the checklist.