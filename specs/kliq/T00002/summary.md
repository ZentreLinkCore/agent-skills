# Ticket Summary — User Profile Basics

<!--
Skill: /webkit-summarize
Generated: 2026-10-29
Read FIRST by later sessions before task.md's sources and instead of old reports.
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (kliq) |
| Feature | User Profile Basics |
| Branch | `T00002` (base `origin/main`) |
| Spec | [spec.md](./spec.md) v1.0 — Done |
| Plan | [plan.md](./plan.md) rev 1 — Done (18/18 tasks) |
| Summary Run | v1.0 — 2026-10-29 — initial compression of ticket T00002 history |
| Sources | spec.md v1.0, plan.md rev 1, task.md, verify.md v1.0, code-review.md v1.1, design-review.md v1.1 |

---

## 1. Feature Purpose

Provides full user presentation profiles decoupled from authentication accounts. Newly registered users automatically receive a linked profile row with their display name initialized to their username, and existing accounts receive one lazily on access (spec §1–§2). Authenticated users can retrieve (`GET /api/v1/profile`), update (`PATCH /api/v1/profile`), upload (`POST /api/v1/profile/avatar`), and remove (`DELETE /api/v1/profile/avatar`) their display name, custom status message, bio, and avatar (spec §4). Any active member's sanitized public profile can be inspected (`GET /api/v1/users/{user}`) via ID or username without exposing private account credentials (spec §2, §4).

---

## 2. Status

- **Specify:** Spec v1.0 Approved · Plan rev 1, 18 tasks (spec.md, plan.md)
- **Implement:** 18/18 tasks completed (plan.md)
- **Verify:** ✅ PASS (31/31 ACs MET, 8/8 Edge Cases MET, 0 BLOCKER, 0 REQUIRED FIX) (verify.md v1.0)
- **Code Review:** APPROVED (after fix pass v1.1 — Findings #1 & #2 fixed with regression tests) (code-review.md v1.1)
- **Design Review:** APPROVED (after fix pass v1.1 — Findings #1–#4 fixed + MEI #1–#3 applied) (design-review.md v1.1)
- **Fix Passes:** All code-review and design-review findings resolved (task.md §1)
- **Ticket Status:** Done (spec.md, task.md §1)

---

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `backend/database/migrations/2026_10_28_160000_create_profiles_table.php` | A | database | Baseline profiles schema with user cascade, avatar path, and status message (plan TASK-01) | planned + changed |
| `backend/app/Models/Profile.php` | A | backend | Eloquent Profile model with fillable mass assignment protection (plan TASK-02) | planned + changed |
| `backend/app/Models/User.php` | M | backend | Added `profile(): HasOne` reciprocal relationship (plan TASK-02) | planned + changed |
| `backend/app/Handlers/Auth/RegisterHandler.php` | M | backend | Auto-creates profile record within registration transaction (plan TASK-03) | planned + changed |
| `backend/app/Queries/Profile/GetProfileQuery.php` | A | backend | Fetches authenticated profile with defensive lazy creation fallback (plan TASK-04) | planned + changed |
| `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` | A | backend | FormRequest validation for display name, bio, and status (plan TASK-05) | planned + changed |
| `backend/app/Handlers/Profile/UpdateProfileHandler.php` | A | backend | Updates profile attributes with XSS HTML tag stripping (plan TASK-06) | planned + changed |
| `backend/app/Queries/Profile/GetPublicProfileQuery.php` | A | backend | Resolves public profile by ID or username with PostgreSQL integer cast guard (plan TASK-07) | planned + changed |
| `backend/app/Http/Controllers/Profile/ProfileController.php` | A | backend | Thin controller mapping profile and avatar actions (plan TASK-08) | planned + changed |
| `backend/app/Handlers/Profile/UploadAvatarHandler.php` | A | backend | Handles avatar disk storage and failure rollback (code-review Finding #1) | changed, not planned |
| `backend/app/Handlers/Profile/DeleteAvatarHandler.php` | A | backend | Deletes avatar file from storage disk and resets profile path | changed, not planned |
| `backend/app/Http/Requests/Profile/UploadAvatarRequest.php` | A | backend | Validates avatar file format (PNG, JPG, WebP, GIF) and 2MB size cap | changed, not planned |
| `backend/routes/api/profile.php` | A | backend | Authenticated profile and avatar route definitions (plan TASK-09) | planned + changed |
| `backend/routes/api/users.php` | A | backend | Public user profile route definition (plan TASK-09) | planned + changed |
| `backend/routes/api.php` | M | backend | Route group mounting (plan TASK-09) | planned + changed |
| `backend/tests/Feature/Profile/ProfilesSchemaTest.php` | A | tests | Schema structure and foreign key cascade tests (plan TASK-01) | planned + changed |
| `backend/tests/Feature/Profile/RegisterCreatesProfileTest.php` | A | tests | Registration profile auto-creation tests (plan TASK-03) | planned + changed |
| `backend/tests/Feature/Profile/ProfileEndpointTest.php` | A | tests | Auth, validation, and update endpoint tests (plan TASK-10) | planned + changed |
| `backend/tests/Feature/Profile/PublicProfileEndpointTest.php` | A | tests | Public profile lookup, privacy leakage, and 404 tests (plan TASK-10) | planned + changed |
| `backend/tests/Feature/Profile/AvatarUploadTest.php` | A | tests | Avatar upload, delete, storage failure, and auth tests (code-review #1) | changed, not planned |
| `backend/tests/Unit/ProfileModelTest.php` | A | tests | Eloquent relationship and attribute tests (plan TASK-02) | planned + changed |
| `backend/tests/Unit/GetProfileQueryTest.php` | A | tests | Lazy profile creation query tests (plan TASK-04) | planned + changed |
| `backend/tests/Unit/UpdateProfileHandlerTest.php` | A | tests | XSS sanitization and profile update logic tests (plan TASK-06) | planned + changed |
| `backend/tests/Unit/GetPublicProfileQueryTest.php` | A | tests | Polymorphic lookup unit tests (plan TASK-07) | planned + changed |
| `webapp/src/components/ui/Modal.tsx` | A | frontend | Reusable accessible dialog with escape key and backdrop handling (code-review #2) | changed, not planned |
| `webapp/src/components/ui/Input.tsx` | M | frontend | Added non-floating label support and dark focus contrast (design-review #3) | changed, not planned |
| `webapp/src/components/ui/index.ts` | M | frontend | Exported Modal component from ui barrel (code-review #2) | changed, not planned |
| `webapp/src/components/ui/ui.test.tsx` | M | frontend | Unit tests for Modal, Input top-label, and dark focus (design-review #3) | changed, not planned |
| `webapp/src/index.css` | M | frontend | Added `--color-kliq-destructive` semantic tokens (design-review MEI #1) | changed, not planned |
| `webapp/src/module/auth/api/auth.api.ts` | M | frontend | Extended user profile typing for auth client | changed, not planned |
| `webapp/src/module/profile/types.ts` | A | frontend | Profile and PublicProfile TypeScript interfaces (plan TASK-11) | planned + changed |
| `webapp/src/module/profile/api/profile.api.ts` | A | frontend | Profile API client for fetch, update, avatar upload/delete (plan TASK-11) | planned + changed |
| `webapp/src/module/profile/api/profile.api.test.ts` | A | tests | Unit tests for profile API client (plan TASK-11) | planned + changed |
| `webapp/src/module/profile/components/ProfileCard.tsx` | A | frontend | Profile display card with avatar hover ring and micro-transition (plan TASK-12, design-review #4, MEI #2) | planned + changed |
| `webapp/src/module/profile/components/ProfileCard.test.tsx` | A | tests | ProfileCard rendering, skeleton, retry, and transition tests (plan TASK-12) | planned + changed |
| `webapp/src/module/profile/components/EditProfileModal.tsx` | A | frontend | Edit profile modal with dark-mode rose classes and counters (plan TASK-13, design-review #2) | planned + changed |
| `webapp/src/module/profile/components/EditProfileModal.test.tsx` | A | tests | EditProfileModal lifecycle, form submission, and error tests (plan TASK-13) | planned + changed |
| `webapp/src/module/profile/components/PublicProfileModal.tsx` | A | frontend | Public profile modal with member details and skeleton (plan TASK-14) | planned + changed |
| `webapp/src/module/profile/components/PublicProfileModal.test.tsx` | A | tests | PublicProfileModal fetch and render tests (plan TASK-14) | planned + changed |
| `webapp/src/module/home/components/SettingsView.tsx` | M | frontend | Integrated ProfileCard and accessible Open Admin Panel button (plan TASK-15, design-review #1) | planned + changed |
| `webapp/src/module/home/components/SettingsView.test.tsx` | A | tests | SettingsView profile mount and admin button tests (plan TASK-15) | planned + changed |
| `webapp/src/module/home/components/ProfileFooter.tsx` | M | frontend | Displays real display name and online indicator (plan TASK-17) | planned + changed |
| `webapp/src/module/home/components/ProfileFooter.test.tsx` | A | tests | ProfileFooter display name fallback tests (plan TASK-17) | planned + changed |
| `webapp/src/module/home/pages/HomePage.tsx` | M | frontend | Mounted PublicProfileModal on chat avatars and names (plan TASK-16) | planned + changed |
| `webapp/src/module/home/pages/HomePageProfile.test.tsx` | A | tests | HomePage public profile modal click interaction tests (plan TASK-16) | planned + changed |
| `webapp/vite.config.ts` | M | tooling | Proxied `/storage` to backend for local avatar image viewing | changed, not planned |

---

## 4. Architecture Decisions

- **1:1 Presentation Decoupling:** Separate `profiles` table linked via unique cascade foreign key on `user_id` rather than cluttering `users` table (spec §15 D-01).
- **Atomic Registration Profile Creation:** Instantiates initial profile inside `RegisterHandler` database transaction, rolling back both if either fails (spec §15 D-02).
- **Defensive Lazy Creation:** `GetProfileQuery` and `UpdateProfileHandler` automatically create missing profile rows for legacy or test users with `display_name = username` (spec §15 D-03).
- **Separate Own vs Public Contracts:** `GET /api/v1/profile` exposes private profile data while `GET /api/v1/users/{user}` strictly excludes email, password, and roles (spec §15 D-04).
- **Stored XSS Sanitization:** User bio and status inputs are sanitized using `strip_tags()` before database persistence, preventing stored XSS (spec §15 D-05).
- **PostgreSQL Cast Guard:** `GetPublicProfileQuery` uses `ctype_digit($trimmed) && strlen($trimmed) <= 18` before querying by ID to prevent PostgreSQL bigint cast errors when querying alphanumeric usernames (spec §14, code-review INFO).
- **Storage Write Error Guard:** `UploadAvatarHandler` explicitly validates `store()` result, throwing `ApiException` on disk write failure to abort transaction (code-review Finding #1).
- **Declarative Modal Lifecycle:** `<Modal>` receives explicit `isOpen` prop, maintaining clean unmount/keyboard event handling across views (code-review Finding #2).
- **Accessible Action Controls:** Interactive panel controls use native `<Button>` instead of presentation divs, preserving keyboard tab and screen-reader accessibility (design-review Finding #1).

---

## 5. Important Constraints

- **Zero Information Leakage:** Public profiles must NEVER return `email`, `password`, `remember_token`, `role`, `is_admin`, or `deleted_at` (spec §13 Data Protection, SC-03).
- **Status Field Separation:** `users.status` (account lifecycle: `active`, `suspended`) and `profiles.status_message` (custom text: "Exploring Kliq!") are distinct and must never be conflated (spec §14).
- **Safe HTML Sanitization:** User bio and display name fields must never be rendered using `dangerouslySetInnerHTML` in React components (spec §14).
- **Input Boundaries:** Display names are 1–100 chars, status messages are ≤ 255 chars, and bios are ≤ 500 chars (spec §13 Validation, SC-04).
- **Dark Mode Parity:** Color utilities must define explicit `dark:` counterparts or use CSS variable `light-dark()` tokens (`ui-design.md §1`, design-review #2 & #3).

---

## 6. Open Items

None. All 31 Acceptance Criteria are MET, all review findings are resolved, and both test suites are 100% green.

**Optional, not scheduled:** None.

---

## 7. Future Improvements

- **Roadmap T00017 (S3 & Object Storage):** Migrate local disk avatar storage to full S3/cloud object storage with dedicated file metadata table and virus scanning (spec §4 Not Included, A-05).
- **Roadmap T00026 (Account Settings):** Support changing username, email, and password in account management (spec §4 Not Included).
- **Roadmap T00027 (Privacy Controls):** Add field-level privacy filters (e.g. hide status or bio from non-friends) (spec §4 Not Included).
- **Roadmap T00004 & T00009 (Realtime Presence):** WebSocket-driven presence heartbeats (`online`, `idle`, `dnd`, `offline`) replacing static status indicator (spec §4 Not Included).
- **SVG Avatar Upload Spinner:** Replace Unicode emoji upload spinner (`⏳`) in `EditProfileModal.tsx` with reusable SVG spinner component (design-review INFO).
- **SVG Avatar Edit Overlay:** Replace Unicode camera emoji (`📷`) in `ProfileCard.tsx` with a standard SVG camera icon (design-review INFO).

---

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.0 | Done | Exact API contracts, acceptance criteria (AC-01 through AC-31), edge cases (EC-01 through EC-08) |
| [plan.md](./plan.md) | rev 1 | Done | Task breakdown (TASK-01 to TASK-18), dependency chain, test mapping |
| [task.md](./task.md) | current | Done | Timeline, run history, and stage checklist |
| [verify.md](./verify.md) | v1.0 | ✅ PASS | File:line evidence verifying all 31 acceptance criteria against implementation |
| [code-review.md](./code-review.md) | v1.1 | APPROVED | Senior developer code quality assessment and fix validation |
| [design-review.md](./design-review.md) | v1.1 | APPROVED | Visual fit, design system token adherence, WCAG contrast verification, and MEI implementations |

<!-- Run history -->
<!-- - v1.0 — 2026-10-29 — initial compression of ticket T00002 history (46 files, 9 decisions, 0 open items) — spec Done -->

