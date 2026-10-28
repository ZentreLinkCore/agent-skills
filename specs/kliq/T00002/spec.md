# Feature Specification — User Profile Basics

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00002 |
| Feature Name | User Profile Basics |
| Created Date | 2026-10-28 |
| Specification Version | 1.0 |
| Status | Approved |

---

## 1. Overview

- **What is being built:** A `profiles` database table and Eloquent model, automatic profile creation upon registration, endpoints for fetching (`GET /api/v1/profile`) and updating (`PATCH /api/v1/profile`) own profile information, an endpoint for viewing another active user's public profile (`GET /api/v1/users/{user}`), and a complete web frontend profile management interface in `webapp/` (view own profile, edit display name / bio / custom status, and inspect other users' public profiles via modal).
- **Problem it solves:** T00001 provides user registration and authentication, but users cannot view or customize their public persona (display name, bio, custom status), and other users cannot view public profiles without exposing internal user table columns.
- **Why this feature exists:** Authenticated users gain ownership over their public presentation identity separate from account credentials, establishing the identity foundation required for direct messaging (T00003), presence (T00004), and communities (T00005).

---

## 2. Objective

### Main Goals

1. Automatically create a `profiles` record linked to the `users` record when an account is registered.
2. Provide an authenticated endpoint `GET /api/v1/profile` to retrieve the current user's full presentation profile.
3. Provide an authenticated endpoint `PATCH /api/v1/profile` allowing a user to update their display name, biography, and custom status message with strict validation and XSS sanitization.
4. Provide an authenticated endpoint `GET /api/v1/users/{user}` returning a sanitized public profile for any active user by either ID or username, strictly excluding sensitive account columns.
5. Provide web UI components in `webapp/src/module/profile/` integrated into the existing Settings view, ProfileFooter, and Home chat mock, allowing users to view and edit their profile and inspect public profiles.

### Expected Outcome

After release, every newly registered user has an associated profile record with `display_name` defaulting to their `username`. An authenticated user navigating to Settings sees their real profile details and can edit their display name, status message, and bio via an edit modal. Clicking any member's avatar or username in the application displays that member's public profile modal without revealing their email or administrative roles.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Successful account registration creates exactly 1 associated profile record | 100% of registrations | `RegisterCreatesProfileTest` |
| SC-02 | Unauthenticated access to profile endpoints is rejected | `401 Unauthorized` on 3 of 3 endpoints | `ProfileEndpointTest`, `PublicProfileEndpointTest` |
| SC-03 | Public profile response leaks sensitive columns (`email`, `password`, `role`, `is_admin`, `deleted_at`) | 0 leaked fields across all scenarios | `PublicProfileEndpointTest` |
| SC-04 | User profile update enforces field boundaries (display name 1–100 chars, bio ≤ 500 chars, status ≤ 255 chars) | `422 Unprocessable Entity` on out-of-bound inputs | `ProfileEndpointTest` |
| SC-05 | Inactive, suspended, or soft-deleted users requested via public profile endpoint | `404 Not Found` with `USER_NOT_FOUND` | `PublicProfileEndpointTest` |
| SC-06 | End-to-end web client profile update persists and updates the rendered UI without page reload | 100% pass | Vitest component tests |

---

## 3. Background and Motivation

- **Current limitation:** In `backend/`, only the `users` table exists. `GET /api/v1/auth/user` returns only authentication data (`id`, `username`, `email`, `role`, `is_admin`, `status`). There is no `profiles` table, no profile routes, and `webapp/` renders static placeholder profile details in `SettingsView.tsx`.
- **Business or technical reason:** Kliq separates authentication (`users`) from presentation (`profiles`) per SRS Architecture §4.6 and Database Design §5.6. Authentication credentials must never be coupled with presentation metadata.
- **Why this solution is needed:** Direct messaging (T00003), channels (T00005), and search (T00028) reference presentation identities. Establishing this contract in T00002 prevents downstream tickets from hacking presentation attributes directly onto the `users` table.

---

## 4. Scope

### Included

- Database migration creating the `profiles` table with foreign key `user_id` referencing `users.id` (cascade delete, unique index), `display_name`, `bio`, `avatar_file_id`, `status_message`, and timestamps.
- Eloquent model `App\Models\Profile` and the reciprocal `User::profile()` HasOne relationship.
- Updating `App\Handlers\Auth\RegisterHandler` to create the initial `Profile` record inside the registration database transaction.
- Defensive auto-creation fallback in profile queries: if a user lacks a profile record (e.g. registered before T00002), a profile row is created automatically on first access.
- Endpoint `GET /api/v1/profile` returning the authenticated user's complete profile.
- Endpoint `PATCH /api/v1/profile` with FormRequest validation `App\Http\Requests\Profile\UpdateProfileRequest` and handler `App\Handlers\Profile\UpdateProfileHandler`.
- Endpoint `GET /api/v1/users/{user}` accepting either user ID (integer) or username (string) and returning the public profile shape via `App\Queries\Profile\GetPublicProfileQuery`.
- Profile controller `App\Http\Controllers\Profile\ProfileController` and route definition files `backend/routes/api/profile.php` and `backend/routes/api/users.php`.
- Frontend profile module `webapp/src/module/profile/` containing API calls, TypeScript types, `ProfileCard`, `EditProfileModal`, and `PublicProfileModal`.
- Integration into `webapp/src/module/home/components/SettingsView.tsx`, `ProfileFooter.tsx`, and `HomePage.tsx`.
- Feature and unit test suites covering database schema, endpoints, authorization, validation, and React components.

### Not Included

- File storage pipeline, virus scanning, and binary avatar file uploads — deferred to roadmap row 17 (T00017); `avatar_file_id` is defined as a nullable integer foreign reference, and the frontend displays fallback gradient avatars with user initials.
- Account and credential updates (changing email, password, or username) — username changes are account-level credential modifications deferred to account settings (roadmap row 26).
- Privacy controls and field-level visibility filtering — deferred to roadmap row 27 (T00027); public profiles expose standard presentation fields for all active users.
- Realtime online presence states (`online`, `away`, `busy`, `offline`) and socket heartbeats — deferred to roadmap row 04 (T00004) and roadmap row 09.
- User search and discovery endpoint `GET /api/v1/users?search=...` — deferred to roadmap row 28.
- Mutual communities, shared friend lists, and friend requests — deferred to roadmap row 05 and roadmap row 28.

---

## 5. User Flow

### Flow 1 — Profile Auto-Creation at Registration (Visitor, Web / API)

**Entry point:** `/register` or `POST /api/v1/auth/register`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Submits valid registration details (`username`, `email`, `password`) | `RegisterHandler` executes in a database transaction: creates `User` record with `status = active`, then creates `Profile` record with `user_id = user.id` and `display_name = user.username` | Database contains both `users` and `profiles` rows; API returns `201 Created` |
| 2 | Logs in via `/login` and navigates to the application | Authenticated session established; client loads user profile | Profile is immediately accessible with display name matching the initial username |

**Failure paths:**
- Step 1, registration fails due to duplicate email or username: Transaction rolls back; neither user nor profile is created; returns `422` or `409 Conflict`.

### Flow 2 — View Own Profile (Authenticated User, Web)

**Entry point:** Settings view (`Settings` tab in leftmost navigation or clicking profile in `ProfileFooter`)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Clicks `Settings` navigation item or profile footer | Client mounts `SettingsView` and calls `GET /api/v1/profile` | Loading indicator displays while request is in flight |
| 2 | — | Server verifies `auth:sanctum` and `account.active`, executes `GetProfileQuery`, returns `200 OK` with full own profile payload | Profile card displays user avatar initials, display name, username (`@handle`), email, status message, bio, and member since date |

**Failure paths:**
- Step 2, session expired or unauthenticated: API returns `401 Unauthorized`; client clears auth state and redirects to `/login`.
- Step 2, account suspended or inactive: API returns `403 Forbidden` with `ACCOUNT_INACTIVE`; client redirects to `/login`.

### Flow 3 — Edit Own Profile (Authenticated User, Web)

**Entry point:** "Edit Profile" button inside `SettingsView`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Clicks "Edit Profile" button | Client opens `EditProfileModal` pre-populated with current `display_name`, `status_message`, and `bio` | Modal renders with form inputs and remaining character counters |
| 2 | Modifies `display_name`, `status_message`, or `bio`, and clicks "Save Changes" | Form disables inputs, submit button displays "Saving…", client dispatches `PATCH /api/v1/profile` with modified fields | Request in flight |
| 3 | — | Server validates fields (`display_name` 1–100 chars, `bio` ≤ 500 chars, `status_message` ≤ 255 chars), strips HTML tags, updates database, returns `200 OK` with updated profile payload | Modal closes; profile card updates immediately with new values; confirmation message appears |

**Failure paths:**
- Step 3, invalid input (e.g. display name blank, bio > 500 chars): Server returns `422 Unprocessable Entity` with field error messages; modal remains open; inputs highlight with error text.
- Step 3, unauthenticated: Server returns `401 Unauthorized`; modal closes; redirect to `/login`.
- Step 3, network error: Modal displays alert "Unable to reach server. Try again."; form inputs remain intact.

### Flow 4 — View Another User's Public Profile (Authenticated User, Web)

**Entry point:** Clicking any user's avatar or username in chat messages or community views

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Clicks a username or avatar (e.g. `alex_dev` or user ID `25`) | Client opens `PublicProfileModal` and calls `GET /api/v1/users/{user}` | Modal displays skeleton loading state |
| 2 | — | Server verifies authentication and active status, locates active user by ID or username, executes `GetPublicProfileQuery`, returns `200 OK` with public profile shape | Modal displays target user's avatar initials, display name, `@username`, status message, bio, and joined date |

**Failure paths:**
- Step 2, requested user does not exist: Server returns `404 Not Found` with `USER_NOT_FOUND`; modal displays "User not found".
- Step 2, requested user is suspended, deleted, or inactive: Server returns `404 Not Found` with `USER_NOT_FOUND` (no distinction leaked); modal displays "User not found".
- Step 2, caller is unauthenticated: Server returns `401 Unauthorized`; redirect to `/login`.

---

## 6. Functional Requirements

### FR-01 — Automatic Profile Creation on Registration

- **Requirement ID:** FR-01
- **Description:** The system must automatically instantiate and persist a `profiles` record whenever a new user account is successfully registered.
- **Expected Behavior:** Inside `RegisterHandler::execute`, within the database transaction, after the `User` record is created, a `Profile` record is created with `user_id = $user->id`, `display_name = $user->username`, `bio = null`, `status_message = null`, and `avatar_file_id = null`. If profile creation fails, the transaction rolls back completely.
- **Verified by:** AC-01, AC-02, AC-03

### FR-02 — Retrieve Authenticated User Profile

- **Requirement ID:** FR-02
- **Description:** An authenticated user can fetch their own complete presentation profile via `GET /api/v1/profile`.
- **Expected Behavior:** Requires `auth:sanctum` and `account.active` middleware. Returns `200 OK` with JSON envelope containing `id` (profile ID), `user_id`, `username`, `email`, `display_name`, `bio`, `avatar_url` (null), `status_message`, `created_at`, and `updated_at`. If the authenticated user record lacks an associated `profiles` row in the database, the query lazily creates one using `display_name = username`.
- **Verified by:** AC-04, AC-05, AC-06, AC-07

### FR-03 — Update Authenticated User Profile

- **Requirement ID:** FR-03
- **Description:** An authenticated user can partially or fully update their display name, bio, and custom status message via `PATCH /api/v1/profile`.
- **Expected Behavior:** Requires `auth:sanctum` and `account.active`. Validates optional fields: `display_name` (string, 1–100 characters), `bio` (nullable string, max 500 characters), `status_message` (nullable string, max 255 characters). Strips HTML markup from text inputs. Updates the authenticated user's `profiles` record. Returns `200 OK` with the updated profile payload. Rejects out-of-bounds or non-string inputs with `422 Unprocessable Entity`.
- **Verified by:** AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14

### FR-04 — Retrieve Public User Profile

- **Requirement ID:** FR-04
- **Description:** An authenticated caller can fetch the public presentation profile of any active user by their numeric user ID or exact username via `GET /api/v1/users/{user}`.
- **Expected Behavior:** Requires `auth:sanctum` and `account.active`. Resolves `{user}` as user ID if purely numeric, or username if alphanumeric string. Queries the user with condition `status = 'active'` and `deleted_at IS NULL`. Returns `200 OK` with payload containing: `id` (user's ID), `username`, `display_name`, `avatar_url`, `bio`, `status_message`, and `created_at`. Strictly excludes `email`, `password`, `role`, `is_admin`, `status`, and timestamps other than `created_at`. If user does not exist or status is not active, returns `404 Not Found` with `error_code: "USER_NOT_FOUND"`.
- **Verified by:** AC-15, AC-16, AC-17, AC-18, AC-19, AC-20, AC-21

### FR-05 — Web Client Profile View, Edit, and Inspection

- **Requirement ID:** FR-05
- **Description:** The React web client provides dedicated profile presentation components, an edit dialog, and public profile view modals.
- **Expected Behavior:**
  1. `SettingsView.tsx` renders the real authenticated user's profile card using `ProfileCard`, displaying avatar initials gradient, display name, username, email, custom status, and bio, with an "Edit Profile" button.
  2. Clicking "Edit Profile" opens `EditProfileModal` with live inputs for display name, status message, and bio, enforcing character counters and displaying inline validation errors.
  3. Clicking any member avatar or username in chat messages or elsewhere opens `PublicProfileModal` with public profile data and a loading skeleton.
  4. The web HTTP client dispatches typed requests to `/api/v1/profile` and `/api/v1/users/{user}`.
- **Verified by:** AC-22, AC-23, AC-24, AC-25, AC-26, AC-27

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Unauthenticated or inactive users cannot access profile endpoints; updates are restricted to the authenticated user's own profile; public profile never returns email or credentials; input strings are stripped of HTML tags to prevent stored XSS | 0 security leaks; `401` on unauthenticated; `403` on inactive; `404` on suspended target |
| NFR-02 | Performance | Profile queries (`GET /api/v1/profile`, `GET /api/v1/users/{user}`) execute single-digit queries using indexed columns (`profiles.user_id`, `users.username`, `users.id`) | Server response time p95 < 50 ms on local stack |
| NFR-03 | Scalability | Database relationships enforce 1:1 integrity with unique index on `profiles.user_id`; no Cartesian joins or N+1 queries | Max 2 DB queries per endpoint execution |
| NFR-04 | Maintainability | Follows Kliq architecture conventions: thin controller `ProfileController`, static `execute()` methods on `Query` and `Handler` classes, FormRequests for validation, React components in `module/profile/` | 0 direct Eloquent queries in controllers; lint and typecheck pass |
| NFR-05 | Reliability | Registration and profile creation occur in an atomic database transaction; profile lookups contain defensive `firstOrCreate` fallback for legacy or test users | 0 unhandled `null` profile exceptions; 100% database transaction consistency |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Backend: `backend/app/Http/Controllers/Profile/`, `backend/app/Queries/Profile/`, `backend/app/Handlers/Profile/`, `backend/routes/api/`. Frontend: `webapp/src/module/profile/` with components and API client.
- **Pattern followed:** Thin controllers calling static `execute()` methods on Query and Handler classes (`App\Queries\Profile\*`, `App\Handlers\Profile\*`), standard `ApiResponse` envelope, FormRequest validation. Reference: `App\Http\Controllers\Auth\AuthController.php` and `App\Handlers\Auth\RegisterHandler.php`.

| Component | Status | Path |
| --- | --- | --- |
| `ProfileMigration` | New | `backend/database/migrations/2026_10_28_160000_create_profiles_table.php` |
| `Profile` Model | New | `backend/app/Models/Profile.php` |
| `User` Model | Extended | `backend/app/Models/User.php` (adds `profile()` HasOne relation) |
| `ProfileController` | New | `backend/app/Http/Controllers/Profile/ProfileController.php` |
| `UpdateProfileRequest` | New | `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` |
| `GetProfileQuery` | New | `backend/app/Queries/Profile/GetProfileQuery.php` |
| `GetPublicProfileQuery` | New | `backend/app/Queries/Profile/GetPublicProfileQuery.php` |
| `UpdateProfileHandler` | New | `backend/app/Handlers/Profile/UpdateProfileHandler.php` |
| `RegisterHandler` | Extended | `backend/app/Handlers/Auth/RegisterHandler.php` (creates profile on register) |
| Profile Route File | New | `backend/routes/api/profile.php` |
| Users Route File | New | `backend/routes/api/users.php` |
| Root API Routes | Extended | `backend/routes/api.php` (loads `profile.php` and `users.php`) |
| Profile Types | New | `webapp/src/module/profile/types.ts` |
| Profile API Client | New | `webapp/src/module/profile/api/profile.api.ts` |
| `ProfileCard` Component | New | `webapp/src/module/profile/components/ProfileCard.tsx` |
| `EditProfileModal` Component | New | `webapp/src/module/profile/components/EditProfileModal.tsx` |
| `PublicProfileModal` Component | New | `webapp/src/module/profile/components/PublicProfileModal.tsx` |
| `SettingsView` | Extended | `webapp/src/module/home/components/SettingsView.tsx` |
| `ProfileFooter` | Extended | `webapp/src/module/home/components/ProfileFooter.tsx` |
| `HomePage` | Extended | `webapp/src/module/home/pages/HomePage.tsx` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ProfileCard` | `webapp/src/module/profile/components/ProfileCard.tsx` | New | Renders avatar, display name, username, email, custom status badge, bio, and member join date |
| `EditProfileModal` | `webapp/src/module/profile/components/EditProfileModal.tsx` | New | Modal dialog with inputs for `display_name`, `status_message`, and `bio`, character counters, validation errors, and submit handler |
| `PublicProfileModal` | `webapp/src/module/profile/components/PublicProfileModal.tsx` | New | Modal dialog displaying public user details fetched by ID or username with loading skeleton |
| `SettingsView` | `webapp/src/module/home/components/SettingsView.tsx` | Extended | Embeds `ProfileCard`, fetches authenticated profile data, and triggers `EditProfileModal` |
| `ProfileFooter` | `webapp/src/module/home/components/ProfileFooter.tsx` | Extended | Adds click interaction to avatar/name to navigate to Settings or open profile modal |
| `HomePage` | `webapp/src/module/home/pages/HomePage.tsx` | Extended | Mounts `PublicProfileModal` triggered when user clicks an author in chat messages |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `profile` | `SettingsView` / local or hook | `Profile \| null` | Fetched on mount via `profileApi.getProfile()`; updated after successful edit |
| `isEditModalOpen` | `SettingsView` | `boolean` | Toggled by clicking "Edit Profile" button or closing the modal |
| `publicUserProfile` | `HomePage` / modal state | `{ isOpen: boolean, identifier: string \| number \| null }` | Set when clicking any user avatar or username in the interface |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| `SettingsView` mount | `GET /api/v1/profile` | Card renders skeleton pulse | Renders full profile details in `ProfileCard` | Renders error alert with retry button |
| Form submit in `EditProfileModal` | `PATCH /api/v1/profile` | Submit button disabled with spinner ("Saving…") | Closes modal, updates local profile state, shows success feedback | Displays field errors on `422`, error banner on other errors |
| User clicks author in chat / list | `GET /api/v1/users/{user}` | Modal opens with skeleton placeholder | Displays public profile fields | Displays "User not found" or error alert in modal |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/profile` | `v1.profile.show` | `ProfileController@show` | Authenticated (`auth:sanctum`), Active account (`account.active`) |
| `PATCH` | `/api/v1/profile` | `v1.profile.update` | `ProfileController@update` | Authenticated (`auth:sanctum`), Active account (`account.active`) |
| `GET` | `/api/v1/users/{user}` | `v1.users.show` | `ProfileController@showPublic` | Authenticated (`auth:sanctum`), Active account (`account.active`) |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ProfileController` | `backend/app/Http/Controllers/Profile/ProfileController.php` | New | Dispatches HTTP requests to queries and handlers, returns standard `ApiResponse` |
| `UpdateProfileRequest` | `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` | New | Validates incoming PATCH payload (`display_name`, `bio`, `status_message`) |
| `GetProfileQuery` | `backend/app/Queries/Profile/GetProfileQuery.php` | New | Fetches own profile data with lazy creation fallback; formats response array |
| `GetPublicProfileQuery` | `backend/app/Queries/Profile/GetPublicProfileQuery.php` | New | Resolves user by ID or username; verifies active status; formats public profile response |
| `UpdateProfileHandler` | `backend/app/Handlers/Profile/UpdateProfileHandler.php` | New | Sanitizes strings; updates or creates `profiles` record; returns formatted profile |
| `RegisterHandler` | `backend/app/Handlers/Auth/RegisterHandler.php` | Extended | Creates initial `Profile` record inside registration transaction |

**Request / response contract — `GET /api/v1/profile`**

```jsonc
// Request
// Headers: Authorization: Bearer <token> (or cookie session)
```

```jsonc
// 200 OK
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "id": 1,
    "user_id": 25,
    "username": "johnlloyd",
    "email": "john@example.com",
    "display_name": "John Lloyd",
    "bio": "Music and technology enthusiast.",
    "avatar_url": null,
    "status_message": "Exploring Kliq!",
    "created_at": "2026-10-28T16:00:00.000000Z",
    "updated_at": "2026-10-28T16:15:00.000000Z"
  }
}
```

```jsonc
// 401 Unauthorized
{
  "success": false,
  "message": "Unauthenticated.",
  "error_code": "UNAUTHENTICATED",
  "request_id": "req_01jba0..."
}
```

**Request / response contract — `PATCH /api/v1/profile`**

```jsonc
// Request Body (all fields optional, min 1 provided)
{
  "display_name": "John L.",
  "bio": "Updated bio describing my passions.",
  "status_message": "Working remotely"
}
```

```jsonc
// 200 OK
{
  "success": true,
  "message": "Profile updated successfully.",
  "data": {
    "id": 1,
    "user_id": 25,
    "username": "johnlloyd",
    "email": "john@example.com",
    "display_name": "John L.",
    "bio": "Updated bio describing my passions.",
    "avatar_url": null,
    "status_message": "Working remotely",
    "created_at": "2026-10-28T16:00:00.000000Z",
    "updated_at": "2026-10-28T16:20:00.000000Z"
  }
}
```

```jsonc
// 422 Unprocessable Entity
{
  "success": false,
  "message": "The given data was invalid.",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "display_name": [
      "The display name field must not be greater than 100 characters."
    ],
    "bio": [
      "The bio field must not be greater than 500 characters."
    ]
  },
  "request_id": "req_01jba0..."
}
```

**Request / response contract — `GET /api/v1/users/{user}`**

```jsonc
// Request: GET /api/v1/users/25 or GET /api/v1/users/johnlloyd
```

```jsonc
// 200 OK
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "id": 25,
    "username": "johnlloyd",
    "display_name": "John L.",
    "avatar_url": null,
    "bio": "Updated bio describing my passions.",
    "status_message": "Working remotely",
    "created_at": "2026-10-28T16:00:00.000000Z"
  }
}
```

```jsonc
// 404 Not Found
{
  "success": false,
  "message": "User not found.",
  "error_code": "USER_NOT_FOUND",
  "request_id": "req_01jba0..."
}
```

**Processing logic**

1. `ProfileController@show`: Call `GetProfileQuery::execute($request->user())` which returns formatted profile array; return `ApiResponse::success($data)`.
2. `ProfileController@update`: Validate request using `UpdateProfileRequest`; pass validated attributes to `UpdateProfileHandler::execute($request->user(), $validated)`; return `ApiResponse::success($data, 'Profile updated successfully.')`.
3. `ProfileController@showPublic`: Call `GetPublicProfileQuery::execute($user)`; return `ApiResponse::success($data)`.
4. `GetPublicProfileQuery::execute`: Inspect `$user` identifier; if purely digits (`ctype_digit`), query `User::where('id', (int) $user)->where('status', User::STATUS_ACTIVE)->first()`; otherwise query `User::where('username', (string) $user)->where('status', User::STATUS_ACTIVE)->first()`. If null, throw `ApiException('User not found.', 'USER_NOT_FOUND', 404)`. Query or lazily create `$user->profile` and return only public shape.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `profiles` | New | Stores user presentation metadata (display name, bio, avatar file reference, custom status message) |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `profiles.id` | bigint | No | autoincrement | PRIMARY KEY | New |
| `profiles.user_id` | bigint | No | None | FOREIGN KEY (`users.id`) ON DELETE CASCADE, UNIQUE, INDEX | New |
| `profiles.display_name` | varchar(100) | No | `''` | None | New |
| `profiles.bio` | text | Yes | NULL | None | New |
| `profiles.avatar_file_id` | bigint | Yes | NULL | INDEX | New (boundary for T00017) |
| `profiles.status_message` | varchar(255) | Yes | NULL | None | New |
| `profiles.created_at` | timestamp | Yes | NULL | None | New |
| `profiles.updated_at` | timestamp | Yes | NULL | None | New |

**Relationships:** `users` 1–1 `profiles` via `profiles.user_id = users.id`.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| `2026_10_28_160000_create_profiles_table.php` | Creates `profiles` table with foreign key `user_id` constrained to `users` with cascade delete, unique constraint on `user_id`, indexes on `user_id` and `avatar_file_id` | `Schema::dropIfExists('profiles');` |

**Data backfill / seed:** N/A — no demo accounts exist in database; queries implement defensive lazy creation so any existing account created during prior tests automatically receives a profile row on first access.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| N/A | None | N/A | N/A | N/A | N/A — all profile data is stored locally in PostgreSQL |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | Valid registration payload (`username: "newuser"`, `email: "new@example.com"`, `password: "Secret123!"`) | Client dispatches `POST /api/v1/auth/register` | Database contains 1 `profiles` row with `user_id` matching the new user, `display_name = "newuser"`, `bio = NULL`, `status_message = NULL` |
| AC-02 | FR-01 | Registration fails due to duplicate email `POST /api/v1/auth/register` | Registration endpoint rejects with `409 Conflict` or `422 Unprocessable Entity` | Database contains 0 new rows in `users` and 0 new rows in `profiles` (atomic transaction rollback) |
| AC-03 | FR-01 | An existing user created before T00002 has no `profiles` row in the database | The user calls `GET /api/v1/profile` | Server creates the missing `profiles` row on the fly and returns `200 OK` with `display_name` matching `username` |
| AC-04 | FR-02 | Authenticated user with an existing profile | User sends `GET /api/v1/profile` | Returns `200 OK` with JSON envelope containing `id`, `user_id`, `username`, `email`, `display_name`, `bio`, `avatar_url`, `status_message`, `created_at`, `updated_at` |
| AC-05 | FR-02 | Unauthenticated caller | Caller sends `GET /api/v1/profile` without credentials | Returns `401 Unauthorized` with `error_code: "UNAUTHENTICATED"` and request ID |
| AC-06 | FR-02 | Authenticated user whose account status is `suspended` | User sends `GET /api/v1/profile` | Returns `403 Forbidden` with `error_code: "ACCOUNT_INACTIVE"` |
| AC-07 | FR-02 | Authenticated user calls `GET /api/v1/profile` | User inspects payload | `data.email` matches the authenticated user's email |
| AC-08 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `{"display_name": "Cool Pilot"}` | Server processes update | Returns `200 OK` with `data.display_name = "Cool Pilot"`, and database record is updated |
| AC-09 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `{"bio": "Building things with code.", "status_message": "In the zone"}` | Server processes update | Returns `200 OK` with updated `bio` and `status_message` |
| AC-10 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `{"bio": null, "status_message": null}` | Server processes update | Returns `200 OK` with `data.bio = null` and `data.status_message = null` |
| AC-11 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `{"display_name": ""}` (empty string) | Server validates input | Returns `422 Unprocessable Entity` with `error_code: "VALIDATION_ERROR"` and error on `display_name` |
| AC-12 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `display_name` of 101 characters | Server validates input | Returns `422 Unprocessable Entity` with message stating display name must not exceed 100 characters |
| AC-13 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `bio` of 501 characters | Server validates input | Returns `422 Unprocessable Entity` with message stating bio must not exceed 500 characters |
| AC-14 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` with `status_message` of 256 characters | Server validates input | Returns `422 Unprocessable Entity` with message stating status message must not exceed 255 characters |
| AC-15 | FR-03 | Authenticated user sends `PATCH /api/v1/profile` containing HTML markup `{"display_name": "<b>BoldName</b><script>alert(1)</script>"}` | Server processes update | Stored and returned `display_name` is stripped of tags (`BoldNamealert(1)`) |
| AC-16 | FR-03 | Unauthenticated caller sends `PATCH /api/v1/profile` | Request reaches server | Returns `401 Unauthorized` with `error_code: "UNAUTHENTICATED"` |
| AC-17 | FR-04 | Authenticated user requests `GET /api/v1/users/{id}` where `{id}` is the numeric ID of active user "alex_dev" | Server processes request | Returns `200 OK` with `id`, `username`, `display_name`, `avatar_url`, `bio`, `status_message`, `created_at` |
| AC-18 | FR-04 | Authenticated user requests `GET /api/v1/users/{username}` with string "alex_dev" | Server processes request | Returns `200 OK` with identical public profile data as numeric lookup |
| AC-19 | FR-04 | Authenticated user inspects response from `GET /api/v1/users/{user}` | Server returns public profile | Payload contains 0 occurrences of `email`, `password`, `role`, `is_admin`, `status`, `deleted_at`, or internal tokens |
| AC-20 | FR-04 | Authenticated user requests `GET /api/v1/users/999999` (non-existent user ID) | Server processes request | Returns `404 Not Found` with `error_code: "USER_NOT_FOUND"` |
| AC-21 | FR-04 | Authenticated user requests `GET /api/v1/users/{user}` where target user exists but has `status = 'suspended'` or `status = 'deleted'` | Server processes request | Returns `404 Not Found` with `error_code: "USER_NOT_FOUND"` (does not leak that user is suspended) |
| AC-22 | FR-04 | Authenticated user requests `GET /api/v1/users/{user}` where target user is soft-deleted (`deleted_at IS NOT NULL`) | Server processes request | Returns `404 Not Found` with `error_code: "USER_NOT_FOUND"` |
| AC-23 | FR-04 | Unauthenticated caller requests `GET /api/v1/users/{user}` | Request reaches server | Returns `401 Unauthorized` with `error_code: "UNAUTHENTICATED"` |
| AC-24 | FR-05 | Authenticated user views Settings page in `webapp/` | Component mounts | Renders `ProfileCard` showing current user's display name, `@username`, email, status message, and bio |
| AC-25 | FR-05 | Authenticated user clicks "Edit Profile" in Settings | User clicks button | `EditProfileModal` opens with fields pre-filled with current profile values |
| AC-26 | FR-05 | User updates display name and clicks "Save Changes" in modal | Modal sends `PATCH /api/v1/profile` | Modal closes, `SettingsView` displays updated display name without full page refresh |
| AC-27 | FR-05 | User submits invalid values (e.g. bio > 500 chars) in `EditProfileModal` | API returns `422` | Modal displays error message under bio input; modal remains open |
| AC-28 | FR-05 | User clicks on a user handle in chat view in `HomePage.tsx` | User clicks author name | `PublicProfileModal` opens, calls `GET /api/v1/users/{user}`, and displays target user's public profile |
| AC-29 | NFR-01 | Authenticated user sends `PATCH /api/v1/profile` with extra unfillable parameters `{"user_id": 999, "role": "admin"}` | Server processes update | Parameters `user_id` and `role` are ignored; user identity and role remain unchanged |
| AC-30 | NFR-02 | Load test on `GET /api/v1/users/{user}` across 50 requests | Server executes query | Queries use indexes on `users.id` and `users.username`; average database execution time < 10 ms |
| AC-31 | NFR-05 | A user is deleted via cascading foreign key in database test | `User::find($id)->forceDelete()` | Corresponding row in `profiles` is deleted automatically by PostgreSQL cascade |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | `display_name` sent as empty string or whitespace only `{"display_name": "   "}` | Server trims string, validates `min:1`, rejects with `422 Unprocessable Entity` and `VALIDATION_ERROR` | AC-11 |
| EC-02 | Invalid input | `bio` exceeds 500 characters or `status_message` exceeds 255 characters | Rejects with `422 Unprocessable Entity` detailing the exceeded field limit | AC-13, AC-14 |
| EC-03 | Empty data | User leaves `bio` or `status_message` blank or sends `null` | Persists `null` in database column; returns `null` in JSON payload | AC-10 |
| EC-04 | Permission | Unauthenticated request sent to `GET /api/v1/profile`, `PATCH /api/v1/profile`, or `GET /api/v1/users/{user}` | Rejects with `401 Unauthorized` and `error_code: "UNAUTHENTICATED"` | AC-05, AC-16, AC-23 |
| EC-05 | Permission | Inactive or suspended user attempts to update or fetch profile | `EnsureAccountIsActive` middleware blocks request with `403 Forbidden` and `error_code: "ACCOUNT_INACTIVE"` | AC-06 |
| EC-06 | Failure | Target user for `GET /api/v1/users/{user}` is soft-deleted, suspended, or nonexistent | Returns `404 Not Found` with `error_code: "USER_NOT_FOUND"` without revealing whether user once existed | AC-20, AC-21, AC-22 |
| EC-07 | Unexpected behavior | User created before T00002 has no row in `profiles` table | `GetProfileQuery` and `UpdateProfileHandler` lazily instantiate profile with `display_name = username` via `firstOrCreate` | AC-03 |
| EC-08 | Unexpected behavior | Concurrent registration attempt with duplicate username | Handled by unique constraint transaction rollback in `RegisterHandler`; no orphaned `profiles` record created | AC-02 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `App\Models\Profile` | Fillable attributes, casts, `belongsTo(User::class)` relationship | AC-01, AC-31 |
| `App\Models\User` | `hasOne(Profile::class)` relationship | AC-01 |
| `App\Queries\Profile\GetProfileQuery` | Formats full profile array; defensive auto-creation when profile missing | AC-03, AC-04, AC-07 |
| `App\Queries\Profile\GetPublicProfileQuery` | Resolves by numeric ID and username; excludes sensitive fields; throws 404 for missing/inactive | AC-17, AC-18, AC-19, AC-20, AC-21 |
| `App\Handlers\Profile\UpdateProfileHandler` | Updates fields; sanitizes XSS tags; ignores unfillable parameters | AC-08, AC-09, AC-10, AC-15, AC-29 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `POST /api/v1/auth/register` | Register new user via API | Asserts `201 Created` and asserts row exists in `profiles` with `display_name` matching username | AC-01, AC-02 |
| `GET /api/v1/profile` | Authenticated Sanctum user | Asserts `200 OK`, validates JSON structure matches contract, checks `email` included | AC-04, AC-05, AC-06, AC-07 |
| `PATCH /api/v1/profile` | Authenticated user, valid payload | Asserts `200 OK`, asserts database updated, asserts XSS stripped | AC-08, AC-09, AC-10, AC-15 |
| `PATCH /api/v1/profile` | Authenticated user, out-of-bound inputs | Asserts `422 Unprocessable Entity` with expected validation error keys | AC-11, AC-12, AC-13, AC-14 |
| `GET /api/v1/users/{user}` | Active user exists | Asserts `200 OK` for ID and username; asserts 0 sensitive fields leaked | AC-17, AC-18, AC-19 |
| `GET /api/v1/users/{user}` | Suspended, soft-deleted, or missing user | Asserts `404 Not Found` with `USER_NOT_FOUND` | AC-20, AC-21, AC-22 |
| `webapp/` Profile Components | Mocked HTTP client with React Testing Library | Asserts `ProfileCard` renders data, `EditProfileModal` submits and updates UI, `PublicProfileModal` renders user details | AC-24, AC-25, AC-26, AC-27, AC-28 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Web app running on `:3010`, backend on `kliq.test` | Register a new user `/register` -> Navigate to Settings view | Profile card displays registered username as display name and `@username`, with email and default status | AC-01, AC-24 |
| MT-02 | Signed in user in Settings view | Click "Edit Profile" -> Enter new display name "Captain Kliq", bio "Testing bio", status "Online and active" -> Click Save | Modal closes; profile card immediately updates to show "Captain Kliq", "Testing bio", and "Online and active" | AC-08, AC-09, AC-25, AC-26 |
| MT-03 | Signed in user in Edit Profile modal | Enter bio exceeding 500 characters -> Click Save | Form displays validation error under bio; modal remains open with inputs intact | AC-13, AC-27 |
| MT-04 | Signed in user in Home chat view | Click on chat author "alex_dev" | Public profile modal opens, displaying Alex's public profile without email or role | AC-18, AC-19, AC-28 |
| MT-05 | Browser in incognito window | Send direct HTTP request `GET /api/v1/profile` without cookie or token | Receives `401 Unauthorized` with `UNAUTHENTICATED` | AC-05 |

**Test command:** `cd backend && php artisan test --filter=Profile` and `cd webapp && npm test src/module/profile`

---

## 13. Security Considerations

### Authentication

- Every profile endpoint (`GET /api/v1/profile`, `PATCH /api/v1/profile`, `GET /api/v1/users/{user}`) requires valid authentication via Laravel Sanctum (`auth:sanctum` middleware) and an active account (`account.active` middleware).
- Unauthenticated requests receive HTTP `401 Unauthorized` with JSON envelope and error code `UNAUTHENTICATED`.
- Suspended or inactive accounts receive HTTP `403 Forbidden` with error code `ACCOUNT_INACTIVE`.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Any Authenticated User | Read own profile (`GET /api/v1/profile`); update own profile (`PATCH /api/v1/profile`); read any active user's public profile (`GET /api/v1/users/{user}`) | `401 Unauthorized` if unauthenticated; `403 Forbidden` if account inactive |
| Unauthenticated / Guest | None of the profile endpoints | `401 Unauthorized` with `error_code: "UNAUTHENTICATED"` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `display_name` | `sometimes`, `string`, `min:1`, `max:100` | `422 Unprocessable Entity` with `VALIDATION_ERROR` |
| `bio` | `sometimes`, `nullable`, `string`, `max:500` | `422 Unprocessable Entity` with `VALIDATION_ERROR` |
| `status_message` | `sometimes`, `nullable`, `string`, `max:255` | `422 Unprocessable Entity` with `VALIDATION_ERROR` |

### Data Protection

- **Sensitive fields:** `email`, `password`, `remember_token`, `role`, `is_admin`, `deleted_at`.
- **Exposure rules:** `GET /api/v1/profile` exposes `email` to the profile owner only. `GET /api/v1/users/{user}` strictly excludes `email`, `password`, `role`, and `is_admin`, returning only presentation metadata (`id`, `username`, `display_name`, `avatar_url`, `bio`, `status_message`, `created_at`).
- **Write protection:** `user_id` cannot be modified via `PATCH /api/v1/profile`; the update is strictly bound to `$request->user()->id`.

### API Security

- **Object access (IDOR):** `PATCH /api/v1/profile` does not accept any user ID parameter in the URL or payload; it operates exclusively on the authenticated user instance resolved by Sanctum.
- **Mass assignment:** Eloquent `Profile::$fillable` permits only `user_id`, `display_name`, `bio`, `avatar_file_id`, and `status_message`. FormRequest validates only the allowed update fields.
- **Rate limits:** Throttled under standard API rate limiting (`throttle:60,1`).
- **XSS Prevention:** All user-supplied text fields (`display_name`, `bio`, `status_message`) have HTML tags stripped via `strip_tags()` before database persistence, neutralizing stored XSS vectors.

---

## 14. Implementation Notes

- **Conventions to follow:** Follows Kliq architecture established in T00001: Query/Handler pattern (`App\Queries\Profile\*`, `App\Handlers\Profile\*`), `ApiResponse` envelope, FormRequest validation, React component layout in `webapp/src/module/profile/`, Tailwind v4 design tokens (`light-dark()`, `kliq-surface`, `kliq-border`, `kliq-text`, `kliq-muted`).
- **Do not change:** Do not modify authentication logic, token handling, or session cookies in `AuthController` or Sanctum middleware. Do not alter `users` table migrations. Do not implement binary file upload pipelines (deferred to T00017).
- **Known pitfalls:**
  1. `users.status` vs `profiles.status_message`: `users.status` is account lifecycle status (`active`, `suspended`); `profiles.status_message` is the custom user status message (e.g. "Coding"). Never conflate them.
  2. Public profile query `{user}` ambiguity: Ensure the query checks if the input is integer digits (`ctype_digit`) before querying `id` to avoid PostgreSQL type cast errors when comparing strings with integers.
  3. XSS in user bio and status: Ensure input strings are stripped of HTML tags before saving, and rendered as standard text in React (no `dangerouslySetInnerHTML`).
- **Config / environment:** No new `.env` keys required; uses existing PostgreSQL and Sanctum configuration.
- **Deployment / rollback:**
  - Deploy: Run `php artisan migrate` to create `profiles` table; deploy backend and webapp code.
  - Rollback: `php artisan migrate:rollback --step=1` drops `profiles` table.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Display names have a maximum length of 100 characters | If business requires longer, migration and validation rule must be increased | Confirmed from standard database convention and UI layout |
| A-02 | Biographies are limited to 500 characters | Longer bios require column change to longtext and UI adjustments | Confirmed from SRS profile card dimensions |
| A-03 | Custom status messages have a maximum length of 255 characters | Longer status messages overflow badge and tooltip containers | Confirmed from DB spec `varchar(255)` |
| A-04 | Usernames are immutable through profile endpoints | If usernames must be editable here, uniqueness validation, collision handling, and frequency limits must be added | SRS FR 3.1 & 3.27 treat username as account-level credential |
| A-05 | Binary avatar image upload pipeline belongs to roadmap row 17 (T00017) | If avatar upload must ship in T00002, storage disks and file tables must be created | Confirmed from `ROADMAP.md` row 17 and `context.md` §1 |
| A-06 | Public profile lookup supports both numeric user ID and username string | If only ID is supported, username links fail; if only username, ID links fail | Confirmed from SRS API Spec sample response |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Separate `profiles` table with 1:1 relation to `users` | Adding profile columns directly to `users` table | Adheres to SRS Architecture §4.6 and Database Design §5.6 separating authentication from presentation |
| D-02 | Create `Profile` record automatically inside `RegisterHandler` transaction | Creating profile via Eloquent model event or lazy creation on first login | Ensures every registered account immediately has a valid profile; atomic rollback if either fails |
| D-03 | Defensive lazy profile creation in `GetProfileQuery` and `UpdateProfileHandler` | Throwing error or requiring manual migration for existing test accounts | Prevents null reference exceptions when accessing accounts created before T00002 |
| D-04 | Dedicated `GET /api/v1/profile` for own profile and `GET /api/v1/users/{user}` for public profiles | Single endpoint returning conditional fields based on caller identity | Clear separation between private profile contract and sanitized public profile shape |
| D-05 | Strip HTML tags on profile updates | Allowing raw HTML or markdown rendering | Prevents stored cross-site scripting (XSS) while keeping plain text safe across web, mobile, and desktop |
| D-06 | Defer binary avatar upload to T00017 and render initials-based gradient avatars | Building temporary local upload without file metadata table | Prevents throwaway file storage code that would be rewritten when T00017 implements the full S3/object storage foundation |
| D-07 | Polymorphic lookup in `GetPublicProfileQuery` (checks `ctype_digit` for ID vs username) | Two separate endpoints `/api/v1/users/id/{id}` and `/api/v1/users/name/{name}` | Matches SRS API Specification `GET /api/v1/users/{user}` while providing seamless UX for client links |
| D-08 | Integrate `ProfileCard` into existing `SettingsView.tsx` | Creating a separate standalone `/profile` route and navigation icon | Matches Kliq visual hierarchy where User Profile is managed under Account & App Settings (`SettingsView`) |

### Open Questions

None. All questions from `context.md` have been resolved as technical decisions D-01 through D-08 and assumptions A-01 through A-06.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-28 | Initial | Created specification | Initial specification for User Profile Basics | All |

