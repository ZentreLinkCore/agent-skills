# Implementation Plan — User Profile Basics

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00002 |
| Feature Name | User Profile Basics |
| Specification | `.agents/specs/kliq/T00002/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-28 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | kliq (resolved from `.agents/specs/kliq/`, `backend/`, and `webapp/`) |
| Backend | Laravel 13, Sanctum, PHP 8.3, PostgreSQL. Patterns: `app/Http/Controllers/Profile/`, `app/Queries/Profile/`, `app/Handlers/Profile/`, `app/Http/Requests/Profile/` |
| Frontend | React 19, TypeScript, Vite, Tailwind v4, React Router 7. Location: `webapp/src/module/profile/` |
| HTTP client | `webapp/app/axios/http.ts` — unwrapped response promise returning `data` |
| State | React component state and hooks; profile state in `SettingsView.tsx` and `HomePage.tsx` |
| Database conventions | PostgreSQL, real foreign keys `foreignId()->constrained()->cascadeOnDelete()`, unique indexes, snake_case columns |
| Design system | `webapp/src/components/ui/` (`Button`, `Input`, `Alert`), CSS variables with `light-dark()` tokens (`--color-kliq-surface`, etc.) |
| Reference implementation | `backend/app/Http/Controllers/Auth/AuthController.php`, `backend/app/Handlers/Auth/RegisterHandler.php`, `webapp/src/module/auth/` |
| Checks | `cd webapp && npm run typecheck && npm run lint`, `node .agents/scripts/check-changed.mjs` |
| Tests | Backend: `cd backend && php artisan test --filter=Profile` on `DisposableDatabaseTestCase` (PostgreSQL `kliq_test`); Frontend: `cd webapp && npm test src/module/profile` (Vitest + RTL) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `profiles` table | `backend/database/migrations` | NONE | CREATE — no profiles migration exists in codebase |
| `App\Models\Profile` | `backend/app/Models` | NONE | CREATE — no Profile Eloquent model exists |
| `App\Models\User` | `backend/app/Models/User.php` | `backend/app/Models/User.php` | EXTEND — add `profile(): HasOne` relation to existing User model |
| `RegisterHandler` | `backend/app/Handlers/Auth/RegisterHandler.php` | `backend/app/Handlers/Auth/RegisterHandler.php` | EXTEND — create linked `Profile` row within registration transaction |
| `ApiResponse` | `backend/app/Http/Responses/ApiResponse.php` | `backend/app/Http/Responses/ApiResponse.php` | REUSE — standard envelope for success and error formatting |
| `ApiException` | `backend/app/Exceptions/ApiException.php` | `backend/app/Exceptions/ApiException.php` | REUSE — standard domain exception rendered with request ID and error code |
| `ProfileController` | `backend/app/Http/Controllers` | NONE | CREATE — thin controller for profile and public user profile routes |
| `UpdateProfileRequest` | `backend/app/Http/Requests` | NONE | CREATE — FormRequest for PATCH validation rules |
| `GetProfileQuery` | `backend/app/Queries` | NONE | CREATE — Query class for retrieving authenticated profile |
| `GetPublicProfileQuery` | `backend/app/Queries` | NONE | CREATE — Query class for resolving active user public profile |
| `UpdateProfileHandler` | `backend/app/Handlers` | NONE | CREATE — Handler class for sanitizing inputs and updating profile |
| `http` client | `webapp/app/axios/http.ts` | `webapp/app/axios/http.ts` | REUSE — existing unwrapped Axios HTTP client |
| `Button`, `Input`, `Alert` | `webapp/src/components/ui/` | `webapp/src/components/ui/index.ts` | REUSE — existing UI design system components |
| `ProfileCard` | `webapp/src/module/profile/components/` | NONE | CREATE — profile display card component |
| `EditProfileModal` | `webapp/src/module/profile/components/` | NONE | CREATE — modal dialog for updating display name, bio, and status |
| `PublicProfileModal` | `webapp/src/module/profile/components/` | NONE | CREATE — modal dialog for displaying public profile of any user |
| `SettingsView` | `webapp/src/module/home/components/SettingsView.tsx` | `webapp/src/module/home/components/SettingsView.tsx` | EXTEND — replace mock profile card with live `ProfileCard` and edit trigger |
| `ProfileFooter` | `webapp/src/module/home/components/ProfileFooter.tsx` | `webapp/src/module/home/components/ProfileFooter.tsx` | EXTEND — display actual display name and add profile navigation |
| `HomePage` | `webapp/src/module/home/pages/HomePage.tsx` | `webapp/src/module/home/pages/HomePage.tsx` | EXTEND — mount `PublicProfileModal` on clicking chat author avatars/names |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/database/migrations/2026_10_28_160000_create_profiles_table.php` | Create | TASK-01 | FR-01, AC-01, AC-31 |
| 2 | `backend/tests/Feature/Profile/ProfilesSchemaTest.php` | Create | TASK-01 | AC-01, AC-31 |
| 3 | `backend/app/Models/Profile.php` | Create | TASK-02 | FR-01, AC-01 |
| 4 | `backend/app/Models/User.php` | Modify | TASK-02 | FR-01, AC-01 |
| 5 | `backend/tests/Unit/ProfileModelTest.php` | Create | TASK-02 | AC-01 |
| 6 | `backend/app/Handlers/Auth/RegisterHandler.php` | Modify | TASK-03 | FR-01, AC-01, AC-02 |
| 7 | `backend/tests/Feature/Profile/RegisterCreatesProfileTest.php` | Create | TASK-03 | FR-01, AC-01, AC-02 |
| 8 | `backend/app/Queries/Profile/GetProfileQuery.php` | Create | TASK-04 | FR-02, AC-03, AC-04, AC-07 |
| 9 | `backend/tests/Unit/GetProfileQueryTest.php` | Create | TASK-04 | AC-03, AC-04, AC-07 |
| 10 | `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` | Create | TASK-05 | FR-03, AC-11, AC-12, AC-13, AC-14 |
| 11 | `backend/app/Handlers/Profile/UpdateProfileHandler.php` | Create | TASK-06 | FR-03, AC-08, AC-09, AC-10, AC-15, AC-29 |
| 12 | `backend/tests/Unit/UpdateProfileHandlerTest.php` | Create | TASK-06 | AC-08, AC-09, AC-10, AC-15, AC-29 |
| 13 | `backend/app/Queries/Profile/GetPublicProfileQuery.php` | Create | TASK-07 | FR-04, AC-17, AC-18, AC-19, AC-20, AC-21, AC-22 |
| 14 | `backend/tests/Unit/GetPublicProfileQueryTest.php` | Create | TASK-07 | AC-17, AC-18, AC-19, AC-20, AC-21, AC-22 |
| 15 | `backend/app/Http/Controllers/Profile/ProfileController.php` | Create | TASK-08 | FR-02, FR-03, FR-04 |
| 16 | `backend/routes/api/profile.php` | Create | TASK-09 | FR-02, FR-03, AC-05, AC-06, AC-16 |
| 17 | `backend/routes/api/users.php` | Create | TASK-09 | FR-04, AC-23 |
| 18 | `backend/routes/api.php` | Modify | TASK-09 | FR-02, FR-03, FR-04 |
| 19 | `backend/tests/Feature/Profile/ProfileEndpointTest.php` | Create | TASK-10 | AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16 |
| 20 | `backend/tests/Feature/Profile/PublicProfileEndpointTest.php` | Create | TASK-10 | AC-17, AC-18, AC-19, AC-20, AC-21, AC-22, AC-23, AC-30 |
| 21 | `webapp/src/module/profile/types.ts` | Create | TASK-11 | FR-05 |
| 22 | `webapp/src/module/profile/api/profile.api.ts` | Create | TASK-11 | FR-05 |
| 23 | `webapp/src/module/profile/api/profile.api.test.ts` | Create | TASK-11 | FR-05 |
| 24 | `webapp/src/module/profile/components/ProfileCard.tsx` | Create | TASK-12 | FR-05, AC-24 |
| 25 | `webapp/src/module/profile/components/ProfileCard.test.tsx` | Create | TASK-12 | AC-24 |
| 26 | `webapp/src/module/profile/components/EditProfileModal.tsx` | Create | TASK-13 | FR-05, AC-25, AC-26, AC-27 |
| 27 | `webapp/src/module/profile/components/EditProfileModal.test.tsx` | Create | TASK-13 | AC-25, AC-26, AC-27 |
| 28 | `webapp/src/module/profile/components/PublicProfileModal.tsx` | Create | TASK-14 | FR-05, AC-28 |
| 29 | `webapp/src/module/profile/components/PublicProfileModal.test.tsx` | Create | TASK-14 | AC-28 |
| 30 | `webapp/src/module/home/components/SettingsView.tsx` | Modify | TASK-15 | FR-05, AC-24, AC-25, AC-26 |
| 31 | `webapp/src/module/home/components/SettingsView.test.tsx` | Create | TASK-15 | AC-24, AC-25, AC-26 |
| 32 | `webapp/src/module/home/pages/HomePage.tsx` | Modify | TASK-16 | FR-05, AC-28 |
| 33 | `webapp/src/module/home/pages/HomePageProfile.test.tsx` | Create | TASK-16 | AC-28 |
| 34 | `webapp/src/module/home/components/ProfileFooter.tsx` | Modify | TASK-17 | FR-05 |
| 35 | `webapp/src/module/home/components/ProfileFooter.test.tsx` | Create | TASK-17 | FR-05 |

---

## 4. Phase 1 — Preparation

- **Goal:** Create the `profiles` database table migration with proper constraints, foreign keys, and indexes, verified by schema tests.
- **Exit check:** `php artisan migrate` executes cleanly and `ProfilesSchemaTest` passes.

- [x] **TASK-01 — Create `profiles` table migration and schema test**
  - **Files:** `backend/database/migrations/2026_10_28_160000_create_profiles_table.php` (Create), `backend/tests/Feature/Profile/ProfilesSchemaTest.php` (Create)
  - **Change:** Define migration creating `profiles` table with columns: `id` (bigIncrements), `user_id` (`foreignId('user_id')->constrained('users')->cascadeOnDelete()->unique()`), `display_name` (varchar 100), `bio` (text nullable), `avatar_file_id` (unsignedBigInteger nullable index), `status_message` (varchar 255 nullable), and timestamps. Define down method `Schema::dropIfExists('profiles')`.
  - **Test:** `backend/tests/Feature/Profile/ProfilesSchemaTest.php` — asserts `profiles` table exists, contains expected columns with correct types, asserts unique constraint on `user_id`, and asserts deleting a user cascades to delete their profile.
  - **Covers:** FR-01, AC-01, AC-31
  - **Depends on:** None
  - **Done when:** Migration executes without error and `ProfilesSchemaTest` passes.

---

## 5. Phase 2 — Backend

- **Goal:** Implement Profile Eloquent model, update registration handler, implement queries, handlers, FormRequest validation, controller, and routes for own profile and public profiles, with complete unit and feature test coverage.
- **Exit check:** `php artisan test --filter=Profile` passes all tests; `php artisan route:list --path=api/v1` lists `GET /api/v1/profile`, `PATCH /api/v1/profile`, and `GET /api/v1/users/{user}`.

- [x] **TASK-02 — Create `Profile` model and configure `User` relationship**
  - **Files:** `backend/app/Models/Profile.php` (Create), `backend/app/Models/User.php` (Modify), `backend/tests/Unit/ProfileModelTest.php` (Create)
  - **Change:** Create `Profile` Eloquent model with `$fillable = ['user_id', 'display_name', 'bio', 'avatar_file_id', 'status_message']`, and relation `user(): BelongsTo`. Add `profile(): HasOne` relation to `User` model.
  - **Test:** `backend/tests/Unit/ProfileModelTest.php` — asserts `User::profile()` returns `HasOne` and `Profile::user()` returns `BelongsTo`, and fillables are guarded.
  - **Covers:** FR-01, AC-01
  - **Depends on:** TASK-01
  - **Done when:** Model methods exist and `ProfileModelTest` passes.

- [x] **TASK-03 — Extend `RegisterHandler` to create profile record inside transaction**
  - **Files:** `backend/app/Handlers/Auth/RegisterHandler.php` (Modify), `backend/tests/Feature/Profile/RegisterCreatesProfileTest.php` (Create)
  - **Change:** Within `RegisterHandler::execute`, inside `DB::transaction`, immediately after `User::create(...)`, execute `$user->profile()->create(['display_name' => $user->username, 'bio' => null, 'status_message' => null, 'avatar_file_id' => null])`.
  - **Test:** `backend/tests/Feature/Profile/RegisterCreatesProfileTest.php` — asserts that calling `RegisterHandler::execute` or `POST /api/v1/auth/register` inserts 1 `users` row and 1 `profiles` row with matching `user_id` and `display_name = username`. Asserts failure/conflict leaves 0 rows in either table.
  - **Covers:** FR-01, AC-01, AC-02
  - **Depends on:** TASK-02
  - **Done when:** Registration creates a profile record and all existing auth tests plus `RegisterCreatesProfileTest` pass.

- [x] **TASK-04 — Create `GetProfileQuery` with defensive lazy creation**
  - **Files:** `backend/app/Queries/Profile/GetProfileQuery.php` (Create), `backend/tests/Unit/GetProfileQueryTest.php` (Create)
  - **Change:** Implement `GetProfileQuery::execute(User $user): array`. Query `$user->profile()->firstOrCreate([], ['display_name' => $user->username])`. Return array with keys: `id`, `user_id`, `username`, `email`, `display_name`, `bio`, `avatar_url` (null), `status_message`, `created_at`, `updated_at`.
  - **Test:** `backend/tests/Unit/GetProfileQueryTest.php` — asserts return shape matches spec contract, asserts email is present, and asserts user without existing profile row gets lazily created.
  - **Covers:** FR-02, AC-03, AC-04, AC-07
  - **Depends on:** TASK-02
  - **Done when:** Query returns expected payload and `GetProfileQueryTest` passes.

- [x] **TASK-05 — Create `UpdateProfileRequest` validation rules**
  - **Files:** `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` (Create)
  - **Change:** Create FormRequest with rules: `'display_name' => ['sometimes', 'string', 'min:1', 'max:100']`, `'bio' => ['sometimes', 'nullable', 'string', 'max:500']`, `'status_message' => ['sometimes', 'nullable', 'string', 'max:255']`.
  - **Test:** Tested via endpoint tests in TASK-10 asserting 422 responses on invalid bounds.
  - **Covers:** FR-03, AC-11, AC-12, AC-13, AC-14
  - **Depends on:** TASK-02
  - **Done when:** FormRequest class validates input fields and returns 422 with field errors.

- [x] **TASK-06 — Create `UpdateProfileHandler` with XSS sanitization**
  - **Files:** `backend/app/Handlers/Profile/UpdateProfileHandler.php` (Create), `backend/tests/Unit/UpdateProfileHandlerTest.php` (Create)
  - **Change:** Implement `UpdateProfileHandler::execute(User $user, array $params): array`. Retrieve profile via `$user->profile()->firstOrCreate([], ['display_name' => $user->username])`. Sanitize strings using `strip_tags()` and `trim()`. Update only provided keys (`display_name`, `bio`, `status_message`). Save and return formatted array matching `GetProfileQuery`.
  - **Test:** `backend/tests/Unit/UpdateProfileHandlerTest.php` — asserts HTML tags are stripped, `null` values are allowed for bio and status, and unfillable attributes are rejected.
  - **Covers:** FR-03, AC-08, AC-09, AC-10, AC-15, AC-29
  - **Depends on:** TASK-04
  - **Done when:** Profile updates persist stripped data and `UpdateProfileHandlerTest` passes.

- [x] **TASK-07 — Create `GetPublicProfileQuery` supporting ID and username**
  - **Files:** `backend/app/Queries/Profile/GetPublicProfileQuery.php` (Create), `backend/tests/Unit/GetPublicProfileQueryTest.php` (Create)
  - **Change:** Implement `GetPublicProfileQuery::execute(string $identifier): array`. If `ctype_digit($identifier)`, query `User::where('id', (int) $identifier)->where('status', User::STATUS_ACTIVE)->first()`; else query `User::where('username', $identifier)->where('status', User::STATUS_ACTIVE)->first()`. If null, throw `ApiException('User not found.', 'USER_NOT_FOUND', 404)`. Query or lazily create `$user->profile`. Return array with keys: `id` (user's ID), `username`, `display_name`, `avatar_url` (null), `bio`, `status_message`, `created_at`. Strictly omit `email`, `password`, `role`, `is_admin`, `deleted_at`.
  - **Test:** `backend/tests/Unit/GetPublicProfileQueryTest.php` — asserts lookup works for both ID and username, verifies zero sensitive fields, and asserts 404 thrown for missing, suspended, or soft-deleted users.
  - **Covers:** FR-04, AC-17, AC-18, AC-19, AC-20, AC-21, AC-22
  - **Depends on:** TASK-04
  - **Done when:** Query resolves public profiles securely and `GetPublicProfileQueryTest` passes.

- [x] **TASK-08 — Create `ProfileController`**
  - **Files:** `backend/app/Http/Controllers/Profile/ProfileController.php` (Create)
  - **Change:** Create controller extending `App\Http\Controllers\Controller`. Methods:
    - `show(Request $request)`: returns `ApiResponse::success(GetProfileQuery::execute($request->user()))`.
    - `update(UpdateProfileRequest $request)`: returns `ApiResponse::success(UpdateProfileHandler::execute($request->user(), $request->validated()), 'Profile updated successfully.')`.
    - `showPublic(Request $request, string $user)`: returns `ApiResponse::success(GetPublicProfileQuery::execute($user))`.
  - **Test:** Tested via feature tests in TASK-10.
  - **Covers:** FR-02, FR-03, FR-04
  - **Depends on:** TASK-05, TASK-06, TASK-07
  - **Done when:** Controller methods dispatch to queries and handlers with standard `ApiResponse`.

- [x] **TASK-09 — Register profile and users routes**
  - **Files:** `backend/routes/api/profile.php` (Create), `backend/routes/api/users.php` (Create), `backend/routes/api.php` (Modify)
  - **Change:** In `backend/routes/api/profile.php`, define `Route::get('/', [ProfileController::class, 'show'])->name('show');` and `Route::patch('/', [ProfileController::class, 'update'])->name('update');`. In `backend/routes/api/users.php`, define `Route::get('/{user}', [ProfileController::class, 'showPublic'])->name('show');`. In `backend/routes/api.php`, inside `Route::prefix('v1')`, register both route files inside group with `middleware(['auth:sanctum', 'account.active'])`.
  - **Test:** Route tests in TASK-10 asserting routes exist and enforce `auth:sanctum` and `account.active`.
  - **Covers:** FR-02, FR-03, FR-04, AC-05, AC-06, AC-16, AC-23
  - **Depends on:** TASK-08
  - **Done when:** `php artisan route:list --path=api/v1` outputs all 3 routes with correct middleware.

- [x] **TASK-10 — Create feature test suites for profile endpoints**
  - **Files:** `backend/tests/Feature/Profile/ProfileEndpointTest.php` (Create), `backend/tests/Feature/Profile/PublicProfileEndpointTest.php` (Create)
  - **Change:** Add comprehensive integration tests verifying:
    - `GET /api/v1/profile`: 200 with full profile, 401 unauthenticated, 403 inactive account.
    - `PATCH /api/v1/profile`: 200 with updated fields, 422 for blank display name, bio > 500 chars, status > 255 chars, 401 unauthenticated, XSS tag stripping.
    - `GET /api/v1/users/{user}`: 200 for numeric ID, 200 for username, 0 sensitive fields returned, 404 for missing user, 404 for suspended user, 404 for soft-deleted user, 401 unauthenticated.
  - **Test:** Run `cd backend && php artisan test --filter=Profile` to assert all tests pass.
  - **Covers:** AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18, AC-19, AC-20, AC-21, AC-22, AC-23, AC-30
  - **Depends on:** TASK-09
  - **Done when:** `php artisan test --filter=Profile` runs green with 100% assertions passing.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Build the React profile module (`webapp/src/module/profile/`), create `ProfileCard`, `EditProfileModal`, and `PublicProfileModal` components, and integrate them into `SettingsView.tsx`, `ProfileFooter.tsx`, and `HomePage.tsx`.
- **Exit check:** All Vitest frontend tests pass; `npm run typecheck` and `npm run lint` pass without errors.

- [x] **TASK-11 — Create profile module types and API client**
  - **Files:** `webapp/src/module/profile/types.ts` (Create), `webapp/src/module/profile/api/profile.api.ts` (Create), `webapp/src/module/profile/api/profile.api.test.ts` (Create)
  - **Change:** Define `Profile`, `PublicProfile`, and `UpdateProfilePayload` TypeScript interfaces. Implement `profileApi.getProfile()`, `profileApi.updateProfile(payload)`, and `profileApi.getPublicProfile(identifier)` using `http.get` and `http.patch`.
  - **Test:** `webapp/src/module/profile/api/profile.api.test.ts` — asserts API functions invoke correct endpoints with expected payloads and return unwrapped responses.
  - **Covers:** FR-05
  - **Depends on:** None
  - **Done when:** Typed API client methods exist and `profile.api.test.ts` passes.

- [x] **TASK-12 — Create `ProfileCard` component**
  - **Files:** `webapp/src/module/profile/components/ProfileCard.tsx` (Create), `webapp/src/module/profile/components/ProfileCard.test.tsx` (Create)
  - **Change:** Build `ProfileCard` component displaying avatar gradient with uppercase initial letter, display name, `@username`, status message badge, bio text, email, member join date, and an "Edit Profile" button with callback prop. Supports loading skeleton state.
  - **Test:** `webapp/src/module/profile/components/ProfileCard.test.tsx` — asserts display name, bio, status, and email are rendered, and edit button triggers callback.
  - **Covers:** FR-05, AC-24
  - **Depends on:** TASK-11
  - **Done when:** Component renders correctly in dark and light modes, and tests pass.

- [x] **TASK-13 — Create `EditProfileModal` component**
  - **Files:** `webapp/src/module/profile/components/EditProfileModal.tsx` (Create), `webapp/src/module/profile/components/EditProfileModal.test.tsx` (Create)
  - **Change:** Build accessible modal dialog with inputs for `display_name` (max 100), `status_message` (max 255), and `bio` (textarea, max 500) using design system `Input` and `Button`. Include remaining character counters, inline field error rendering, submit handling calling `profileApi.updateProfile`, and cancel/close actions.
  - **Test:** `webapp/src/module/profile/components/EditProfileModal.test.tsx` — asserts form inputs pre-populate, submits modified payload, renders 422 validation errors, and disables submit button during flight.
  - **Covers:** FR-05, AC-25, AC-26, AC-27
  - **Depends on:** TASK-11
  - **Done when:** Modal renders, validates inputs, submits, and tests pass.

- [x] **TASK-14 — Create `PublicProfileModal` component**
  - **Files:** `webapp/src/module/profile/components/PublicProfileModal.tsx` (Create), `webapp/src/module/profile/components/PublicProfileModal.test.tsx` (Create)
  - **Change:** Build modal dialog accepting `identifier: string | number | null`, `isOpen: boolean`, and `onClose: () => void`. Fetches public profile via `profileApi.getPublicProfile(identifier)` on open. Displays skeleton loading state, target user's avatar initial gradient, display name, `@username`, status message, bio, joined date, and close button. If user not found, renders "User not found" alert.
  - **Test:** `webapp/src/module/profile/components/PublicProfileModal.test.tsx` — asserts skeleton appears while loading, asserts public fields render, asserts email is NOT displayed, and asserts 404 displays error alert.
  - **Covers:** FR-05, AC-28
  - **Depends on:** TASK-11
  - **Done when:** Modal fetches and displays public user data with proper error states, and tests pass.

- [x] **TASK-15 — Integrate `ProfileCard` and `EditProfileModal` into `SettingsView.tsx`**
  - **Files:** `webapp/src/module/home/components/SettingsView.tsx` (Modify), `webapp/src/module/home/components/SettingsView.test.tsx` (Create)
  - **Change:** In `SettingsView.tsx`, fetch authenticated user profile on mount via `profileApi.getProfile()`. Replace the static mock User Profile card with `ProfileCard`. Wire the "Edit Profile" button to open `EditProfileModal`. On successful save, update local profile state so changes appear immediately.
  - **Test:** `webapp/src/module/home/components/SettingsView.test.tsx` — asserts profile is fetched on mount, rendered in card, and editing updates the displayed values.
  - **Covers:** FR-05, AC-24, AC-25, AC-26
  - **Depends on:** TASK-12, TASK-13
  - **Done when:** Settings view displays real profile data and opens the edit modal, and tests pass.

- [x] **TASK-16 — Integrate `PublicProfileModal` into `HomePage.tsx`**
  - **Files:** `webapp/src/module/home/pages/HomePage.tsx` (Modify), `webapp/src/module/home/pages/HomePageProfile.test.tsx` (Create)
  - **Change:** Add `selectedProfileUser: string | number | null` state in `HomePage.tsx`. Render `PublicProfileModal`. Attach click handlers to chat author usernames and avatars in `HomePage.tsx` (`alex_dev`, `sarah_m`, `kliq_lead`) to set `selectedProfileUser` and open the modal.
  - **Test:** `webapp/src/module/home/pages/HomePageProfile.test.tsx` — asserts clicking on a chat message author opens `PublicProfileModal` with that username.
  - **Covers:** FR-05, AC-28
  - **Depends on:** TASK-14
  - **Done when:** Chat authors trigger public profile modal on click, and tests pass.

- [x] **TASK-17 — Update `ProfileFooter.tsx` with real display name**
  - **Files:** `webapp/src/module/home/components/ProfileFooter.tsx` (Modify), `webapp/src/module/home/components/ProfileFooter.test.tsx` (Create)
  - **Change:** Update `ProfileFooter` to accept optional `displayName?: string`. Render display name alongside `@username`. Add optional `onProfileClick` callback to allow jumping to settings or opening profile.
  - **Test:** `webapp/src/module/home/components/ProfileFooter.test.tsx` — asserts display name renders when provided.
  - **Covers:** FR-05
  - **Depends on:** None
  - **Done when:** Profile footer displays display name and tests pass.

---

## 7. Phase 4 — Validation

- **Goal:** Run all backend and frontend test suites and verify all acceptance criteria (AC-01 through AC-31) and manual testing scenarios (MT-01 through MT-05).
- **Exit check:** Backend suite passes (`php artisan test`); frontend suite passes (`npm test`); typecheck and lint pass without warnings.

- [x] **TASK-18 — Full test suite verification and acceptance walk**
  - **Files:** None — test execution and verification
  - **Change:** Run backend test suite `cd backend && php artisan test`, run frontend test suite `cd webapp && npm test`, run frontend typecheck `cd webapp && npm run typecheck`, and run lint `cd webapp && npm run lint`. Walk acceptance criteria in §8.
  - **Test:** All test commands exit with code 0.
  - **Covers:** AC-01 through AC-31, MT-01 through MT-05
  - **Depends on:** TASK-10, TASK-15, TASK-16, TASK-17
  - **Done when:** 100% of automated tests pass across both backend and frontend applications.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `cd backend && php artisan test --filter=RegisterCreatesProfileTest` | TASK-01, TASK-03 |
| AC-02 | Automated | `cd backend && php artisan test --filter=RegisterCreatesProfileTest` | TASK-03 |
| AC-03 | Automated | `cd backend && php artisan test --filter=GetProfileQueryTest` | TASK-04 |
| AC-04 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-04, TASK-10 |
| AC-05 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-09, TASK-10 |
| AC-06 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-09, TASK-10 |
| AC-07 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-04, TASK-10 |
| AC-08 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-06, TASK-10 |
| AC-09 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-06, TASK-10 |
| AC-10 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-06, TASK-10 |
| AC-11 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-05, TASK-10 |
| AC-12 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-05, TASK-10 |
| AC-13 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-05, TASK-10 |
| AC-14 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-05, TASK-10 |
| AC-15 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-06, TASK-10 |
| AC-16 | Automated | `cd backend && php artisan test --filter=ProfileEndpointTest` | TASK-09, TASK-10 |
| AC-17 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-18 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-19 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-20 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-21 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-22 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-07, TASK-10 |
| AC-23 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-09, TASK-10 |
| AC-24 | Automated | `cd webapp && npm test src/module/profile/components/ProfileCard.test.tsx` | TASK-12, TASK-15 |
| AC-25 | Automated | `cd webapp && npm test src/module/profile/components/EditProfileModal.test.tsx` | TASK-13, TASK-15 |
| AC-26 | Automated | `cd webapp && npm test src/module/home/components/SettingsView.test.tsx` | TASK-13, TASK-15 |
| AC-27 | Automated | `cd webapp && npm test src/module/profile/components/EditProfileModal.test.tsx` | TASK-13 |
| AC-28 | Automated | `cd webapp && npm test src/module/home/pages/HomePageProfile.test.tsx` | TASK-14, TASK-16 |
| AC-29 | Automated | `cd backend && php artisan test --filter=UpdateProfileHandlerTest` | TASK-06 |
| AC-30 | Automated | `cd backend && php artisan test --filter=PublicProfileEndpointTest` | TASK-10 |
| AC-31 | Automated | `cd backend && php artisan test --filter=ProfilesSchemaTest` | TASK-01 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `php artisan migrate` | After deploying code to run the `profiles` table migration | `php artisan migrate:rollback --step=1` |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-28 | 1.0 | Created plan | All |

