# Feature Specification — Account registration & login (Sanctum, cookie + token) and the /api/v1 base

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00001 |
| Feature Name | Account registration & login (Sanctum, cookie + token) and the /api/v1 base |
| Created Date | 2026-10-26 |
| Specification Version | 1.1 |
| Status | Done |

---

## 1. Overview

- **What is being built:** Four versioned endpoints (`register`, `login`, `logout`, `user` under `/api/v1/auth`), the response and error envelope and route layout every later endpoint inherits, a `users` table with a `user` / `admin` role, and a web client with Register, Login and a signed-in Home app shell (a preview on static mock data).
- **Problem it solves:** Kliq has no code yet, and every later feature (profiles, messaging, channels) needs an authenticated user, a fixed API base and one error shape.
- **Why this feature exists:** A visitor can create an account, sign in from the web or a native client, and be recognised as the current user; every later ticket builds on the same contract.

---

## 2. Objective

### Main Goals

1. A visitor registers an account and signs in from the web client.
2. The same login endpoint serves native clients with a bearer token.
3. Fix the `/api/v1` prefix, route layout, envelope, error codes, status codes, rate limits and CORS/Sanctum setup for all later tickets.
4. Create the `users` table, with the account status that login and every protected route check.
5. Give every account a `user` or `admin` role that clients can read and later admin routes can require.

### Expected Outcome

After release a visitor can open the web app, register, log in, stay signed in across a page refresh, see "Signed in as `<username>`", and log out. A native client can `POST /api/v1/auth/login` with a `device_name`, receive a token, call `GET /api/v1/auth/user` with it, and revoke it with `POST /api/v1/auth/logout`. Every `/api/v1` response, success or error, uses one envelope.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Register → log in → see username → refresh → log out completes in the web client | 7 of 7 steps pass on an empty database | MT-01 |
| SC-02 | `/api/v1` responses outside the envelope | 0 in `ApiEnvelopeTest` and the endpoint tests | `php artisan test` |
| SC-03 | Brute force on one email from one IP is stopped | 6th login attempt within 60 s returns `429` | AC-43 |
| SC-04 | Responses and logs expose a password or password hash | 0 occurrences | AC-21, AC-40 |
| SC-05 | Protected routes accept an unauthenticated request | 0 of 2 (`logout`, `user`) | AC-10, AC-38 |
| SC-06 | A token from login authenticates, then stops working after logout | `200` then `401` | AC-27, AC-36, MT-05 |

---

## 3. Background and Motivation

- **Current limitation:** No Kliq code exists: `backend/` and `webapp/` are absent, and `graphify-out/graph.json` has 0 Kliq nodes (it indexes another product). The SRS defines the auth endpoints but not login's response, and its three envelope variants disagree (`API SPECIFICATION.md` §6.32–6.33, `3.14 API and Cross-Platform Access.md`, the kit's `['message' => ...]` error).
- **Business or technical reason:** All five first tickets depend on an authenticated user and one API contract; deciding it later forces a rewrite of every client call.
- **Why this solution is needed:** Sanctum is the SRS's stated mechanism (`4.7`, `4.32`). Cookie sessions fit a first-party browser app without storing a token in browser storage; tokens fit native clients. Trade-offs are in D-01.

---

## 4. Scope

### Included

- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/user`.
- The `/api/v1` route layout, the response and error envelope, error codes, request ID, and central exception rendering.
- Sanctum stateful (cookie) and personal-access-token modes on one login endpoint; CORS and CSRF-cookie setup.
- Account status check at login and on every protected route (`account.active` middleware).
- Rate limits on login and register.
- `users` table, `User` model, factory.
- Role on `users` (`user`, `admin`), returned as `role` and `is_admin` in the user payload; the `admin` middleware (`EnsureUserIsAdmin`) for later admin routes; the web `AdminGuard` and an Admin badge (FR-16).
- Web app (`webapp/`): HTTP client, Button / Input / Alert components, Login page, Register page, auth state, route guards, and the Home app shell: navigation between Home, Explore, Messages, Parties and Settings views on static mock data, with "Signed in as", the Admin badge and Log out (FR-17).
- Local dev topology: Vite dev server on `:3010` proxying `/api` and `/sanctum` to the API (Herd `http://kliq.test`) (D-22).
- Test infrastructure for both apps: PostgreSQL disposable-database base class, Vitest + Testing Library.

### Not Included

- Forgot password, reset password, change password — deferred to roadmap row 06 (the SRS lists the routes at `API SPECIFICATION.md` §6.6; none is registered here).
- Email verification and any account created as `pending_verification` — deferred to roadmap row 07; every registered account is `active` (A-08).
- Profile rows, display name, avatar, and any profile endpoint — owned by T00002; registration creates no profile (A-09).
- Active-session / device list, revoke other sessions, log out everywhere — deferred to roadmap row 08.
- Changing an account's status (suspend, disable, delete) and the admin tools for it — deferred to roadmap row 38; this ticket only reads `status`.
- Assigning or changing a role (no endpoint, UI or seeder sets `admin`; promotion is a manual database change until roadmap row 38), any role beyond `user` / `admin`, permissions, and authorization policies or Gates — deferred to roadmap rows 05, 19 and 38.
- Admin endpoints and a working admin dashboard — no route uses `admin` in this ticket; the Home shell's admin dialog is a static preview (roadmap row 38).
- Real data, persistence or realtime in the Home views (explore listings, messages, parties, settings) — static mock data only (D-23); messaging and channels come with their tickets, realtime with T00004, settings with roadmap row 26.
- Seeded or demo accounts — `DatabaseSeeder` creates no row, and no credential appears in the repository or the web client (D-21).
- A keyboard and screen-reader pass on the Home shell's mock views — done with the real views in their tickets; NFR-10 covers the auth screens.
- Channel authorization for realtime (`/broadcasting/auth`) — T00004.
- Mobile and desktop clients — deferred to roadmap rows 46 and 62; the token mode they need ships here as API only.
- Refresh tokens, remember-me, login by username, two-factor, OAuth, CAPTCHA — not in the SRS for this slice.
- Welcome email, audit log of logins, login-failure monitoring — deferred to roadmap rows 39 and 42.
- Redis, cache tuning, scheduled pruning of expired tokens (`sanctum:prune-expired`) — deferred to roadmap rows 40 and 41.
- Theme toggle and settings — deferred to roadmap row 26; the pages follow `prefers-color-scheme`.
- `last_seen_at` and presence — deferred to roadmap row 09.

---

## 5. User Flow

### Flow 1 — Register (visitor, web)

**Entry point:** `/register`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens `/register` while signed out | `GuestGuard` sees status `unauthenticated` and renders the page | Form with Username, Email, Password, Confirm password |
| 2 | Fills the fields and clicks "Create account" | Button is disabled and reads "Creating account…"; client calls `GET /sanctum/csrf-cookie`, then `POST /api/v1/auth/register` | Request in flight |
| 3 | — | API validates, inserts the user with `status = active`, returns `201` | Browser goes to `/login` and shows "Account created. Log in to continue." |

**Failure paths:**

- Step 1, already signed in: `GuestGuard` redirects to `/` → Home page.
- Step 2, `422` (invalid or duplicate field): messages appear under the affected inputs, the button is enabled again, entered values stay in the fields.
- Step 2, `429`: an alert reads "Too many requests. Try again later."
- Step 2, no response from the server: an alert reads "Unable to reach the server. Check your connection and try again."

### Flow 2 — Log in (user, web)

**Entry point:** `/login`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens `/login` while signed out | `GuestGuard` renders the page | Form with Email, Password |
| 2 | Enters credentials and clicks "Log in" | Button reads "Logging in…" and is disabled; client calls `GET /sanctum/csrf-cookie`, then `POST /api/v1/auth/login` without `device_name` | Request in flight |
| 3 | — | API verifies credentials and status, sets `last_login_at`, starts a cookie session, returns `200` with `data.user` | `AuthContext` stores the user; browser goes to the page it came from, or `/` |

**Failure paths:**

- Step 3, unknown email or wrong password: `401` → alert "The provided credentials are incorrect."
- Step 3, correct password, account not `active`: `403` → alert "This account is not active."
- Step 3, `422`: messages appear under the affected inputs.
- Step 3, `429`: alert "Too many requests. Try again later."
- Step 3, no response: alert "Unable to reach the server. Check your connection and try again."

### Flow 3 — Open the app (returning user, web)

**Entry point:** any URL

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens or refreshes a page | `AuthContext` starts with status `loading` and calls `GET /api/v1/auth/user`; guards show "Loading…" | Loading text with `role="status"` |
| 2 | — | `200`: status `authenticated`. Any error: status `unauthenticated` | Protected page renders, or the browser goes to `/login` |

**Failure paths:**

- Step 2, `401` on a later request to a protected endpoint: the HTTP client dispatches `auth:unauthorized`, `AuthContext` clears the user, `AuthGuard` redirects to `/login`.
- Step 2, `403` `ACCOUNT_NOT_ACTIVE` from `GET /api/v1/auth/user`: treated as unauthenticated → `/login`.

### Flow 4 — Log out (user, web)

**Entry point:** "Log out" button on `/`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Clicks "Log out" | Button reads "Logging out…" and is disabled; client calls `POST /api/v1/auth/logout` | Request in flight |
| 2 | — | API invalidates the session; `AuthContext` clears the user whatever the response was | Browser goes to `/login` |

**Failure paths:**

- Step 2, no response or error: the client state is still cleared and the browser still goes to `/login` (D-14).

### Flow 5 — Native client signs in with a token (API client)

**Entry point:** `POST /api/v1/auth/login`

| Step | Client Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Sends `email`, `password`, `device_name` | Validates, verifies credentials and status, sets `last_login_at`, creates a personal access token named `device_name` | `200` with `data.user` and `data.token` |
| 2 | Sends `Authorization: Bearer <token>` to `GET /api/v1/auth/user` | Sanctum resolves the token, `account.active` checks the status | `200` with `data.user` |
| 3 | Sends `POST /api/v1/auth/logout` with the same header | Deletes that token | `200`; the token returns `401` afterwards |

**Failure paths:**

- Step 1, no `device_name` and the request is not from an allowed browser origin: `422` with `errors.device_name`.
- Step 2, token expired (older than 43,200 minutes), revoked or unknown: `401` `UNAUTHENTICATED`.
- Step 2, account status changed to a non-active value: `403` `ACCOUNT_NOT_ACTIVE`.

---

## 6. Functional Requirements

### FR-01 — API base and route layout

- **Requirement ID:** FR-01
- **Description:** Every Kliq API route lives under `/api/v1`. `routes/api.php` is an orchestrator that opens the `v1` group; the auth routes live in `routes/api/auth.php`, loaded with prefix `auth`. Public routes are `register` and `login`; `logout` and `user` sit in an `auth:sanctum` group.
- **Expected Behavior:** Routes are `POST /api/v1/auth/register` (`v1.auth.register`), `POST /api/v1/auth/login` (`v1.auth.login`), `POST /api/v1/auth/logout` (`v1.auth.logout`), `GET /api/v1/auth/user` (`v1.auth.user`). No unversioned `/api/...` route exists, including the sample `/api/user` route that `php artisan install:api` creates. Later domains add `routes/api/<domain>.php` inside the `v1` group (see §14).
- **Verified by:** AC-04, AC-05

### FR-02 — Response and error envelope

- **Requirement ID:** FR-02
- **Description:** Every response under `/api/*` uses one envelope. Controllers return it through `ApiResponse::success`; all failures are rendered centrally from exceptions.
- **Expected Behavior:** Success: `{"success": true, "message": <string>, "data": <object|null>}`. Error: `{"success": false, "message": <string>, "error_code": <string>, "request_id": <string>}`, plus `"errors": {<field>: [<message>]}` only when `error_code` is `VALIDATION_ERROR`. `request_id` is `req_` followed by a lower-case ULID (26 characters, `[0-9a-z]`), and the same value is sent in the `X-Request-Id` header. The error codes, statuses and messages are in §8 Backend (Error table). An unexpected exception returns `500` `SERVER_ERROR` with a fixed message and never exposes the exception message, class or trace.
- **Verified by:** AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14, AC-15

### FR-03 — Account registration

- **Requirement ID:** FR-03
- **Description:** A visitor creates an account with a username, email and password. Registration does not log the user in and creates no profile.
- **Expected Behavior:** `POST /api/v1/auth/register` validates the fields (§13 Validation), lower-cases and trims `username` and `email`, inserts one `users` row with `status = active` and a hashed password inside `DB::transaction`, and returns `201` with `data.user` holding only `id` and `username` and message "Account created successfully.". `status`, `id` and `email_verified_at` in the request body are ignored. A duplicate email or username returns `422` (messages in §13). A unique-index violation that passes validation (two simultaneous requests) returns `409` `CONFLICT` "The email or username is already registered.".
- **Verified by:** AC-16, AC-17, AC-18, AC-19, AC-20, AC-21, AC-22, AC-23, AC-24, AC-25

### FR-04 — Login (cookie session or token)

- **Requirement ID:** FR-04
- **Description:** A registered user authenticates with email and password. The client picks the mode: with `device_name` the API issues a personal access token; without it, a browser request from an allowed origin gets a cookie session.
- **Expected Behavior:** `POST /api/v1/auth/login` runs in this order: validate → find the user by lower-cased email (soft-deleted users are not found) → compare the password with `Hash::check` (a dummy hash is compared when no user is found) → check `status`. Unknown email, wrong password and soft-deleted user all return the same `401` `INVALID_CREDENTIALS` "The provided credentials are incorrect.". Correct password with `status` other than `active` returns `403` `ACCOUNT_NOT_ACTIVE` "This account is not active." and creates no session or token. On success it sets `last_login_at` to now, then: with `device_name`, creates a token (abilities `['*']`, expiry now + 43,200 minutes) and returns `data.user` and `data.token`; without `device_name`, calls `Auth::guard('web')->login($user)`, regenerates the session, and returns `data.user` only. Message: "Logged in successfully.". `device_name` is required when the request has no session (a request not from a stateful origin).
- **Verified by:** AC-26, AC-27, AC-28, AC-29, AC-30, AC-31, AC-32, AC-33, AC-34, AC-35

### FR-05 — Logout

- **Requirement ID:** FR-05
- **Description:** An authenticated user ends the current session or token. Logout is allowed for accounts that are not `active`.
- **Expected Behavior:** `POST /api/v1/auth/logout` (`auth:sanctum`). When the request authenticated with a personal access token, that one token row is deleted and the user's other tokens stay. When it authenticated with the cookie session, the web guard logs out, the session is invalidated and its CSRF token regenerated. Returns `200`, message "Logged out successfully.", `data` `null`. The same token or session cookie returns `401` afterwards.
- **Verified by:** AC-36, AC-37, AC-38, AC-39

### FR-06 — Current user

- **Requirement ID:** FR-06
- **Description:** An authenticated, active user reads their own account.
- **Expected Behavior:** `GET /api/v1/auth/user` returns `200`, message "Current user retrieved successfully.", `data.user` with exactly `id`, `username`, `email`, `role`, `is_admin`, `status`, `email_verified_at`, `created_at` (`is_admin` is `true` only when `role` is `admin`; timestamps as ISO-8601 strings or `null`; D-19). `GetCurrentUserQuery` builds this payload from the authenticated model with no database query; `LoginHandler` reuses it.
- **Verified by:** AC-10, AC-40, AC-41

### FR-07 — Account status enforcement on protected routes

- **Requirement ID:** FR-07
- **Description:** A valid token or session does not grant access to an account whose status is not `active`.
- **Expected Behavior:** The `account.active` middleware (alias for `EnsureAccountIsActive`) returns `403` `ACCOUNT_NOT_ACTIVE` "This account is not active." when `$request->user()->status !== 'active'`. It is applied to `GET /api/v1/auth/user` and is the required middleware, with `auth:sanctum`, for every later protected route. `logout` does not use it.
- **Verified by:** AC-39, AC-42

### FR-08 — Rate limiting on public auth routes

- **Requirement ID:** FR-08
- **Description:** Login and register are throttled with named limiters defined in `AppServiceProvider`.
- **Expected Behavior:** `auth-login`: 5 requests per minute keyed by lower-cased trimmed email + IP, and 20 requests per minute keyed by IP. `auth-register`: 5 requests per minute keyed by IP. Over the limit returns `429` `TOO_MANY_REQUESTS` "Too many requests. Try again later." with the `Retry-After` header.
- **Verified by:** AC-43, AC-44, AC-45, AC-46

### FR-09 — CORS and Sanctum stateful configuration

- **Requirement ID:** FR-09
- **Description:** The API accepts credentialed requests only from configured web origins and runs the cookie session for them.
- **Expected Behavior:** `config/cors.php`: paths `api/*` and `sanctum/csrf-cookie`; allowed origins from `CORS_ALLOWED_ORIGINS` (comma-separated, default `http://localhost:3010`); `supports_credentials` `true`; exposed headers `X-Request-Id`, `Retry-After`. `bootstrap/app.php` calls `statefulApi()`; `SANCTUM_STATEFUL_DOMAINS` is `localhost:3010` in `.env.example`, the dev web origin behind the Vite proxy (D-22). Session cookie is `HttpOnly`, `SameSite=Lax`, named by `SESSION_COOKIE` (`kliq_session`). Sanctum token expiry is `SANCTUM_TOKEN_EXPIRATION` minutes (default 43200). `.env.example` lists every key in §14.
- **Verified by:** AC-26, AC-47, AC-48, AC-49, AC-50, AC-51, AC-72

### FR-10 — Web HTTP client and error normalization

- **Requirement ID:** FR-10
- **Description:** The web app calls the API only through one `http` wrapper that returns the unwrapped body and rejects with a normalized `ApiError`.
- **Expected Behavior:** The axios instance uses `baseURL` `''` when `import.meta.env.MODE` is `development` (requests stay same-origin and go through the Vite proxy, D-22) and `import.meta.env.VITE_API_BASE_URL` in every other mode, `withCredentials: true`, `withXSRFToken: true`, header `Accept: application/json`. `http.get/post/put/patch/delete<T>` resolve to the response body (`response.data`). Every rejection is an `ApiError` `{status, message, fields, original}`: `status` from the response, `message` from the body's `message`, `fields` from the body's `errors` (`{}` when absent). With no response: `status 0`, `message` "Unable to reach the server. Check your connection and try again.". A `401` or `419` response, and a `403` whose body has `error_code` `ACCOUNT_NOT_ACTIVE`, dispatches `window` event `auth:unauthorized`, except for requests to `/api/v1/auth/login`, `/api/v1/auth/register` and `/api/v1/auth/user` (their errors belong to the form or to the start-up check).
- **Verified by:** AC-52, AC-53, AC-54, AC-55, AC-73

### FR-11 — Registration page

- **Requirement ID:** FR-11
- **Description:** The page at `/register` registers an account through `useAuthApi().register`.
- **Expected Behavior:** Heading "Create your Kliq account"; labelled fields Username, Email, Password, Confirm password; submit button "Create account" (while pending: "Creating account…", disabled); link "Already have an account? Log in" to `/login`. Server `fields` render under their inputs with `aria-invalid="true"`; a non-field error renders in an Alert (`role="alert"`). Values stay after an error. Success navigates to `/login` with router state `{registered: true}`.
- **Verified by:** AC-61

### FR-12 — Login page

- **Requirement ID:** FR-12
- **Description:** The page at `/login` signs the user in through `AuthContext.login`.
- **Expected Behavior:** Heading "Log in to Kliq"; labelled fields Email, Password; submit button "Log in" (while pending: "Logging in…", disabled); link "Create an account" to `/register`; banner "Account created. Log in to continue." when router state has `registered: true`. Errors render as in FR-11. Success navigates to `location.state.from.pathname` when present, otherwise `/`.
- **Verified by:** AC-60

### FR-13 — Authentication state, guards and Home page

- **Requirement ID:** FR-13
- **Description:** `AuthContext` holds the signed-in user for the whole app; guards protect routes; Home is the signed-in landing page.
- **Expected Behavior:** `AuthContext` exposes `{user, status}` (`status` is `loading`, `authenticated` or `unauthenticated`), `login`, `register`, `logout`. On mount it calls `getUser`; a failure sets `unauthenticated`. `auth:unauthorized` clears the user. `logout` clears the user even if the request fails. `AuthGuard` shows "Loading…" (`role="status"`) while `loading`, redirects `unauthenticated` to `/login` with `state.from`; `GuestGuard` redirects `authenticated` to `/`. Routes: `/login`, `/register` under `GuestGuard`; `/` under `AuthGuard` showing `HomePage`, the app shell of FR-17; any other path redirects to `/`.
- **Verified by:** AC-57, AC-58, AC-59, AC-62, AC-63

### FR-14 — `users` table and `User` model

- **Requirement ID:** FR-14
- **Description:** Accounts are stored in `users`, modelled by `App\Models\User`.
- **Expected Behavior:** Columns, indexes and types are in §8 Database. `User` uses `HasApiTokens`, `HasFactory`, `Notifiable` and `SoftDeletes`; hides `password`; casts `password` as `hashed`, `email_verified_at` and `last_login_at` as `datetime`; exposes the five status constants, `ROLE_USER` and `ROLE_ADMIN`; `role` is not mass-assignable (D-21).
- **Verified by:** AC-01, AC-02, AC-03

### FR-15 — Shared UI components

- **Requirement ID:** FR-15
- **Description:** `Button`, `Input` and `Alert` live in `webapp/src/components/ui/` and are imported from its barrel by every page.
- **Expected Behavior:** `Button` takes `loading` (disables the button and sets `aria-busy="true"`). `Input` takes `label`, `error`; it associates the label with the input, and when `error` is set it sets `aria-invalid="true"` and `aria-describedby` pointing to the error text. `Alert` renders with `role="alert"`.
- **Verified by:** AC-56

### FR-16 — Admin role

- **Requirement ID:** FR-16
- **Description:** Every account has a role, `user` or `admin`. Clients read it; later admin routes require it through one middleware.
- **Expected Behavior:** `users.role` (§8 Database) defaults to `user`. Registration always stores `user`; a `role` in the request body is ignored. `User::isAdmin()` is `true` only when `role` is `admin`. The `admin` middleware alias (`EnsureUserIsAdmin`) returns `403` `FORBIDDEN_ADMIN_ACCESS` "Access denied. Administrator privileges required." when the authenticated user is not an admin; an admin route lists it after `auth:sanctum` and `account.active` (§14). No route uses it in this ticket, and no Gate or policy is defined (D-20). On the web, `AdminGuard` shows "Loading…" (`role="status"`) while `loading`, redirects `unauthenticated` to `/login` with `state.from`, redirects an authenticated non-admin to `/`, and renders its child route for an admin; it is display logic, not authorization.
- **Verified by:** AC-03, AC-23, AC-41, AC-67, AC-71

### FR-17 — Home app shell

- **Requirement ID:** FR-17
- **Description:** The signed-in landing page at `/` is an app-shell preview of the product on static mock data (D-23).
- **Expected Behavior:** A sidebar with navigation items titled Home, Explore, Messages, Parties and Settings switches the main view client-side. The views' headings are "Home Dashboard", "Explore & Discover Hangouts", "watch-party-chat" (the default channel), "Cyberpunk 2077: Phantom Liberty 4K" and "Account & App Settings". All view content (rooms, messages, parties, settings) is static mock data in component state: no network request is made other than the auth calls of FR-13, nothing is persisted, and a message typed in Messages appears only in local state. The profile block shows "Signed in as `<username>`", an "Admin" badge (`data-testid="admin-badge"`) only when `user.is_admin` is `true`, and a "Log out" `Button` ("Logging out…", disabled while pending) that calls `logout()` and then navigates to `/login`. The simulated player starts paused and runs its 1-second timer only while playing. The shield control opens the "Kliq Administrator Control Center" dialog only for an admin; the dialog shows static text and no hostname, URL, port, database name or other environment detail.
- **Verified by:** AC-62, AC-69, AC-70, AC-74

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Passwords are hashed with the Laravel hasher; the plaintext and the hash are never returned or logged (§13) | `users.password` starts with `$2y$`; no response key `password` |
| NFR-02 | Security | Login does not reveal whether an email is registered | Same status and body (except `request_id`) for unknown email and wrong password; one `Hash::check` per attempt |
| NFR-03 | Security | Cookie and token protections | Session cookie `HttpOnly`, `SameSite=Lax`; token expiry 43,200 minutes; no token in browser storage |
| NFR-04 | Performance | Query impact of login and the current-user payload | Login: exactly 1 SELECT and 1 UPDATE on `users`; `GetCurrentUserQuery`: 0 queries |
| NFR-05 | Performance | Database optimization, large data, caching | Lookups use the unique indexes on `users.email` and `users.username`; no list endpoint exists, so no pagination or N+1; caching N/A — one row per request |
| NFR-06 | Scalability | No in-process state | Rate-limit counters live in the configured cache store; sessions in the `sessions` table; tokens in `personal_access_tokens` |
| NFR-07 | Maintainability | Follows the kit's Laravel and React patterns | `backend.md` §1, §4 and `frontend-react.md` §2–§3; the one deviation is D-03 |
| NFR-08 | Maintainability | Both apps have a runnable test suite | `php artisan test` and `npm test` exit `0` |
| NFR-09 | Reliability | Double submit and concurrent registration | One `users` row per email; second request `422` (sequential) or `409` (simultaneous); the web submit button is disabled while pending |
| NFR-10 | Usability | Auth screens are keyboard and screen-reader usable (SRS 3.24.40, 3.24.51, 3.24.54) | Every input has an associated label; errors have `role="alert"` or `aria-describedby`; focus ring visible; submit disabled while pending |
| NFR-11 | Performance | The Home shell does no periodic work while idle (D-23) | 0 timer-driven re-renders until the user presses play |

---

## 8. Technical Design

### Architecture

- **Where it fits:** API-first modular monolith. Backend domain `Auth` (`app/Queries/Auth/`, `app/Handlers/Auth/`, `app/Http/Controllers/Auth/`); frontend module `auth` (plus a one-page `home` module). Laravel is the only authority for identity; the web client holds no credential in browser storage.
- **Pattern followed:** the kit's (React) set: thin controller → static Handler / Query, FormRequests, routes by domain, `http` wrapper, Context + hooks — reference: `.agents/rules/conditional/backend.md` §1–§2, §4 and `frontend-react.md` §2–§3. No Kliq code exists to copy; the paths below are all **New** unless the row says scaffold.

| Component | Status | Path |
| --- | --- | --- |
| Laravel API app (created by the user, §9) | New | `backend/` |
| Laravel Sanctum | New (installed by `php artisan install:api`) | `backend/config/sanctum.php`, `personal_access_tokens` migration |
| Vite + React + TypeScript app (created by the user, §9) | New | `webapp/` |
| `users` migration | Extended (scaffold) | `backend/database/migrations/0001_01_01_000000_create_users_table.php` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| LoginPage | `webapp/src/module/auth/pages/LoginPage.tsx` | New | Email + password form, field errors, alert, registered banner |
| RegisterPage | `webapp/src/module/auth/pages/RegisterPage.tsx` | New | Username, email, password, confirmation form |
| HomePage | `webapp/src/module/home/pages/HomePage.tsx` | New | App shell (FR-17): navigation, five mock views, profile block with "Signed in as `<username>`", Admin badge and Log out, admin dialog for admins |
| AuthGuard, GuestGuard, AdminGuard, LoadingScreen | `webapp/src/module/auth/guards/AuthGuard.tsx`, `GuestGuard.tsx`, `AdminGuard.tsx`, `LoadingScreen.tsx`, barrel `index.ts` | New | Redirects by auth status (FR-13) and by role (FR-16); the shared "Loading…" status |
| AuthProvider, `useAuth` | `webapp/src/module/auth/context/AuthContext.tsx` | New | Auth state and actions |
| `useAuthApi` | `webapp/src/module/auth/api/auth.api.ts` | New | The only caller of `http` for auth |
| Route modules | `webapp/src/module/auth/route/auth.routes.tsx`, `webapp/src/module/home/route/home.routes.tsx`, `webapp/app/routes.tsx` | New | Route objects and the master router |
| Button, Input, Alert, barrel | `webapp/src/components/ui/` | New | Design-system subset (FR-15) |
| HTTP client | `webapp/app/axios/http.ts`, `axiosInstance.ts`, `axiosInterceptors.ts`, `axiosApiErrors.ts` | New | FR-10 |
| Shared types | `webapp/src/types/index.ts` | New | `ApiResponse<T>`, `ApiError`, `isApiError`, `User` |
| App root | `webapp/src/App.tsx` | Extended (scaffold) | Mounts `AuthProvider` and the router |
| Theme tokens | `webapp/src/index.css` | Extended (scaffold) | Tailwind 4 import and brand tokens |
| Dev server | `webapp/vite.config.ts` | Extended (scaffold) | Port `3010` with `strictPort`; proxies `/api` and `/sanctum` to `VITE_API_BASE_URL` (default `http://localhost:8000`) with `changeOrigin` (D-22) |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| auth | `AuthContext` | `{ user: User \| null, status: 'loading' \| 'authenticated' \| 'unauthenticated' }` | mount (`getUser`), login success, logout, `auth:unauthorized` |
| form values, field errors, form error, pending | local `useState` in each page | `Record<string,string>`, `Record<string,string[]>`, `string \| null`, `boolean` | typing, submit start, submit end |
| Home shell state | local `useState` in `HomePage` | active view (`home` \| `explore` \| `messages` \| `parties` \| `settings`), mock lists and messages, player `isPlaying` (initially `false`) and position, dialog open flags | navigation clicks, typing, play / pause |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| App mount | `GET /api/v1/auth/user` | Guards show "Loading…" | `authenticated`, user stored | `unauthenticated` |
| Register submit | `GET /sanctum/csrf-cookie`, then `POST /api/v1/auth/register` | Button "Creating account…", disabled | Navigate to `/login` with `{registered: true}` | Field errors, or Alert with `ApiError.message` |
| Login submit | `GET /sanctum/csrf-cookie`, then `POST /api/v1/auth/login` | Button "Logging in…", disabled | Store `data.user`, navigate to `from` or `/` | Field errors, or Alert with `ApiError.message` |
| Log out click | `POST /api/v1/auth/logout` | Button "Logging out…", disabled | Clear user, navigate to `/login` | Clear user, navigate to `/login` |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| GET | `/sanctum/csrf-cookie` | `sanctum.csrf-cookie` | Sanctum (package route) | Public |
| POST | `/api/v1/auth/register` | `v1.auth.register` | `AuthController@register` | Public, `throttle:auth-register` |
| POST | `/api/v1/auth/login` | `v1.auth.login` | `AuthController@login` | Public, `throttle:auth-login` |
| POST | `/api/v1/auth/logout` | `v1.auth.logout` | `AuthController@logout` | `auth:sanctum` |
| GET | `/api/v1/auth/user` | `v1.auth.user` | `AuthController@user` | `auth:sanctum` + `account.active` |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `AuthController` | `backend/app/Http/Controllers/Auth/AuthController.php` | New | Thin: calls the Handler or Query and returns `ApiResponse::success` |
| `RegisterRequest`, `LoginRequest` | `backend/app/Http/Requests/RegisterRequest.php`, `LoginRequest.php` | New | Normalize and validate input (§13) |
| `Handler` | `backend/app/Handlers/Handler.php` | New | Empty abstract base, as `backend.md` §1 requires |
| `RegisterHandler` | `backend/app/Handlers/Auth/RegisterHandler.php` | New | Insert the user in `DB::transaction`; map a unique violation to `ApiException` 409 |
| `LoginHandler` | `backend/app/Handlers/Auth/LoginHandler.php` | New | Credential and status checks, `last_login_at`, session or token |
| `LogoutHandler` | `backend/app/Handlers/Auth/LogoutHandler.php` | New | Delete the current token or invalidate the session |
| `Query` | `backend/app/Queries/Query.php` | New | Empty abstract base |
| `GetCurrentUserQuery` | `backend/app/Queries/Auth/GetCurrentUserQuery.php` | New | Account payload from the model |
| `ApiResponse` | `backend/app/Http/Responses/ApiResponse.php` | New | `success()`, `error()`, `fromThrowable()`: the one source of the envelope |
| `ApiException` | `backend/app/Exceptions/ApiException.php` | New | Carries `status`, `errorCode`, message |
| `AssignRequestId` | `backend/app/Http/Middleware/AssignRequestId.php` | New | Sets the request ID attribute and `X-Request-Id` header |
| `EnsureAccountIsActive` | `backend/app/Http/Middleware/EnsureAccountIsActive.php` | New | FR-07 |
| `EnsureUserIsAdmin` | `backend/app/Http/Middleware/EnsureUserIsAdmin.php` | New | FR-16 (`admin` alias) |
| `User` | `backend/app/Models/User.php` | Extended (scaffold) | FR-14 |
| `UserFactory`, `DatabaseSeeder` | `backend/database/factories/UserFactory.php`, `backend/database/seeders/DatabaseSeeder.php` | Extended (scaffold) | Use the new columns (factory state `admin()` sets `role` `admin`); the seeder creates no row (D-21) |
| `AppServiceProvider` | `backend/app/Providers/AppServiceProvider.php` | Extended (scaffold) | Defines `auth-login`, `auth-register`; no Gate (D-20) |
| `bootstrap/app.php` | `backend/bootstrap/app.php` | Extended (scaffold) | `statefulApi()`, middleware aliases `account.active` and `admin`, the `AssignRequestId` prepend, one exception renderer |

**Error table** (rendered by `ApiResponse::fromThrowable` for every request whose path matches `api/*`)

| Exception | Status | `error_code` | `message` |
| --- | --- | --- | --- |
| `ApiException` | its own | its own | its own |
| `ValidationException` | 422 | `VALIDATION_ERROR` | "Validation failed." (+ `errors`) |
| `AuthenticationException` | 401 | `UNAUTHENTICATED` | "Unauthenticated." |
| HTTP exception 403 | 403 | `FORBIDDEN` | "This action is unauthorized." |
| HTTP exception 404 | 404 | `NOT_FOUND` | "Resource not found." |
| HTTP exception 405 | 405 | `METHOD_NOT_ALLOWED` | "Method not allowed." |
| HTTP exception 419 | 419 | `CSRF_TOKEN_MISMATCH` | "CSRF token mismatch." |
| HTTP exception 429 | 429 | `TOO_MANY_REQUESTS` | "Too many requests. Try again later." (headers kept, including `Retry-After`) |
| Any other HTTP exception below 500 | its own | `HTTP_ERROR` | "The request could not be completed." |
| Any other `Throwable` | 500 | `SERVER_ERROR` | "Something went wrong. Please try again." |

Codes raised by this ticket's own code: `INVALID_CREDENTIALS` (401), `ACCOUNT_NOT_ACTIVE` (403), `CONFLICT` (409), `FORBIDDEN_ADMIN_ACCESS` (403, "Access denied. Administrator privileges required.", FR-16).

**Request / response contract** — `POST /api/v1/auth/register`

```jsonc
// Request
{ "username": "johnlloyd", "email": "user@example.com", "password": "password123", "password_confirmation": "password123" }
```

```jsonc
// 201 Success
{ "success": true, "message": "Account created successfully.", "data": { "user": { "id": 1, "username": "johnlloyd" } } }
```

```jsonc
// 422 Error
{ "success": false, "message": "Validation failed.", "error_code": "VALIDATION_ERROR",
  "errors": { "email": ["This email is already registered."] }, "request_id": "req_01j9z8k3m5x7q2w4e6r8t0y1u3" }
```

**Request / response contract** — `POST /api/v1/auth/login`

```jsonc
// Request, web (cookie session): headers Origin: http://localhost:3010 (dev, via the proxy), X-XSRF-TOKEN from the cookie
{ "email": "user@example.com", "password": "password123" }
// Request, native (token)
{ "email": "user@example.com", "password": "password123", "device_name": "Pixel 8" }
```

```jsonc
// 200 Success, web: also sets the kliq_session cookie (HttpOnly, SameSite=Lax)
{ "success": true, "message": "Logged in successfully.",
  "data": { "user": { "id": 1, "username": "johnlloyd", "email": "user@example.com", "role": "user", "is_admin": false,
                      "status": "active", "email_verified_at": null, "created_at": "2026-10-26T09:30:00+00:00" } } }
// 200 Success, token mode: the same data.user, plus
{ "data": { "user": { "...": "..." }, "token": "7|<plain text token>" } }
```

```jsonc
// 401 Error
{ "success": false, "message": "The provided credentials are incorrect.", "error_code": "INVALID_CREDENTIALS", "request_id": "req_01j9z8k3m5x7q2w4e6r8t0y1u3" }
// 403 Error
{ "success": false, "message": "This account is not active.", "error_code": "ACCOUNT_NOT_ACTIVE", "request_id": "req_01j9z8k3m5x7q2w4e6r8t0y1u3" }
// 429 Error (header Retry-After: <seconds>)
{ "success": false, "message": "Too many requests. Try again later.", "error_code": "TOO_MANY_REQUESTS", "request_id": "req_01j9z8k3m5x7q2w4e6r8t0y1u3" }
```

**Request / response contract** — `POST /api/v1/auth/logout` and `GET /api/v1/auth/user`

```jsonc
// POST /api/v1/auth/logout — 200 Success
{ "success": true, "message": "Logged out successfully.", "data": null }
// GET /api/v1/auth/user — 200 Success (same user shape as login)
{ "success": true, "message": "Current user retrieved successfully.", "data": { "user": { "id": 1, "username": "johnlloyd", "email": "user@example.com", "role": "user", "is_admin": false, "status": "active", "email_verified_at": null, "created_at": "2026-10-26T09:30:00+00:00" } } }
// Either, unauthenticated — 401
{ "success": false, "message": "Unauthenticated.", "error_code": "UNAUTHENTICATED", "request_id": "req_01j9z8k3m5x7q2w4e6r8t0y1u3" }
```

**Processing logic**

1. Register: `RegisterRequest` trims and lower-cases `username` and `email` in `prepareForValidation`, then validates; `RegisterHandler` runs `DB::transaction` → `User::create(['username', 'email', 'password', 'status' => 'active'])` (the model's `hashed` cast hashes `password`; the Handler does not call `Hash::make`); a `UniqueConstraintViolationException` becomes `ApiException` 409 `CONFLICT`; the controller returns 201 with `id` and `username`.
2. Login: `LoginRequest` normalizes `email`, validates, makes `device_name` required when `! $this->hasSession()`. `LoginHandler`: find `User` by `email` → `Hash::check` against the user's hash, or against a dummy hash made once per process with the app hasher when no user is found → throw `ApiException` 401 on failure → throw `ApiException` 403 when `status !== 'active'` → set `last_login_at` → token mode (`device_name` present): `$user->createToken($deviceName, ['*'], now()->addMinutes(config('sanctum.expiration')))->plainTextToken`; session mode: `Auth::guard('web')->login($user)` and `session()->regenerate()` → return `['user' => GetCurrentUserQuery::execute($user), 'token' => <string|absent>]`.
3. Logout: `LogoutHandler`: if `$user->currentAccessToken()` is a `PersonalAccessToken`, delete it; otherwise `Auth::guard('web')->logout()`, `session()->invalidate()`, `session()->regenerateToken()`.
4. Current user: `account.active` passes → `GetCurrentUserQuery::execute($request->user())` → 200.
5. Errors: controllers have no `try/catch`; `bootstrap/app.php` registers one `render` callback that returns `ApiResponse::fromThrowable($e, $request)` for `api/*` requests and `null` otherwise (D-03).

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `users` | Extended (scaffold definition replaced) | Accounts |
| `personal_access_tokens` | New (Sanctum migration from `install:api`) | Token mode credentials |
| `sessions` | Reused (scaffold, unchanged) | Cookie session store (`SESSION_DRIVER=database`) |
| `password_reset_tokens` | Reused (scaffold, unchanged) | Left for roadmap row 06 |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `users.id` | bigint, auto-increment | No | — | Primary key | New |
| `users.username` | varchar(30) | No | — | Unique | New; stored lower-case |
| `users.email` | varchar(255) | No | — | Unique | Reused name from scaffold; stored lower-case |
| `users.password` | varchar(255) | No | — | — | Reused name from scaffold; hash |
| `users.role` | varchar(30) | No | `user` | Index | Values `user`, `admin` (constants `User::ROLE_USER`, `ROLE_ADMIN`); not mass-assignable (D-21) |
| `users.status` | varchar(30) | No | `active` | Index | New; values below |
| `users.email_verified_at` | timestamp | Yes | `null` | — | Reused name from scaffold |
| `users.last_login_at` | timestamp | Yes | `null` | — | New |
| `users.created_at`, `users.updated_at` | timestamp | Yes | `null` | — | `timestamps()` |
| `users.deleted_at` | timestamp | Yes | `null` | — | `softDeletes()` |

`status` values: `active`, `inactive`, `pending_verification`, `suspended`, `deleted` (constants `User::STATUS_ACTIVE`, `STATUS_INACTIVE`, `STATUS_PENDING_VERIFICATION`, `STATUS_SUSPENDED`, `STATUS_DELETED`). The scaffold columns `name` and `remember_token` are removed.

**Relationships:** None in this ticket. `profiles` 1–1 `users` via `profiles.user_id` is added by T00002 with a real foreign key.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| `0001_01_01_000000_create_users_table.php` (scaffold file, `users` block replaced) | Creates `users` with the columns above; the `password_reset_tokens` and `sessions` blocks stay as scaffolded | Drops `sessions`, `password_reset_tokens`, `users` (the scaffold's own `down`) |
| Sanctum `create_personal_access_tokens_table` (from `install:api`) | Creates `personal_access_tokens` | Drops it |
| `2026_10_26_100000_add_role_to_users_table.php` | Adds `users.role` varchar(30), not null, default `user`, indexed (PostgreSQL ignores `->after()`; column order is not part of the contract) | Drops the `role` index, then the column |

**Data backfill / seed:** N/A — no existing data; `DatabaseSeeder` creates no row (D-21, AC-68).

### External Services

N/A — this ticket calls no external service. Redis, Pusher and mail arrive in later tickets.

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-14 | Migrations have run on an empty database | `Schema::getColumnListing('users')` and `Schema::getColumns('users')` are read | Columns are exactly `id, username, email, password, role, status, email_verified_at, last_login_at, created_at, updated_at, deleted_at`; `email_verified_at`, `last_login_at`, `created_at`, `updated_at`, `deleted_at` are nullable, the rest are not; `status` default is `active`; `role` default is `user`; no `name` or `remember_token` column |
| AC-02 | FR-14, NFR-05 | Same | `Schema::getIndexes('users')` is read; `Schema::hasTable` is called for the scaffold tables | A unique index on `email`, a unique index on `username`, a non-unique index on `status`, a non-unique index on `role`; tables `sessions`, `password_reset_tokens` and `personal_access_tokens` exist |
| AC-03 | FR-14, FR-16 | The `User` class | Its reflection is read; `isAdmin()` is called on unsaved models with `role` `user` and `admin` | `getHidden()` contains `password`; `getCasts()` maps `password` to `hashed`, `email_verified_at` and `last_login_at` to `datetime`; `getFillable()` sorted equals `['email','password','status','username']` (no `role`); `SoftDeletes` is used; the five `STATUS_*` constants equal `active`, `inactive`, `pending_verification`, `suspended`, `deleted`; `ROLE_USER` is `user`, `ROLE_ADMIN` is `admin`; `isAdmin()` is `false` for `user` and `true` for `admin` |
| AC-04 | FR-01 | The application is booted | The router's route collection is read | Routes `v1.auth.register` (POST `api/v1/auth/register`), `v1.auth.login` (POST `api/v1/auth/login`), `v1.auth.logout` (POST `api/v1/auth/logout`), `v1.auth.user` (GET `api/v1/auth/user`) exist; `logout` and `user` carry `auth:sanctum`; `user` also carries `account.active`; `login` carries `throttle:auth-login`; `register` carries `throttle:auth-register` |
| AC-05 | FR-01 | The application is booted | `GET /api/auth/user` and `GET /api/user` are sent | Both return `404` with `error_code` `NOT_FOUND` |
| AC-06 | FR-02 | A valid register payload | `POST /api/v1/auth/register` is sent | Status `201`; body keys are exactly `success`, `message`, `data`; `success` is `true` |
| AC-07 | FR-02 | The application is booted | `GET /api/v1/nope` is sent | Status `404`; body keys are exactly `success`, `message`, `error_code`, `request_id`; `success` `false`; `error_code` `NOT_FOUND`; `message` "Resource not found." |
| AC-08 | FR-02 | The application is booted | `PUT /api/v1/auth/login` is sent | Status `405`; `error_code` `METHOD_NOT_ALLOWED`; `message` "Method not allowed." |
| AC-09 | FR-02 | The application is booted | `POST /api/v1/auth/register` is sent with an empty body | Status `422`; `error_code` `VALIDATION_ERROR`; `message` "Validation failed."; `errors` has the keys `username`, `email`, `password`, each a non-empty array |
| AC-10 | FR-02, FR-06 | No credentials | `GET /api/v1/auth/user` is sent | Status `401`; `error_code` `UNAUTHENTICATED`; `message` "Unauthenticated." |
| AC-11 | FR-02 | A test route under `api/*` throws `AuthorizationException` | The route is requested | Status `403`; `error_code` `FORBIDDEN`; `message` "This action is unauthorized." |
| AC-12 | FR-02 | A test route under `api/*` throws `TokenMismatchException` | The route is requested | Status `419`; `error_code` `CSRF_TOKEN_MISMATCH`; `message` "CSRF token mismatch." |
| AC-13 | FR-02 | A test route under `api/*` throws `RuntimeException('secret detail')`, with `app.debug` `true`, then `false` | The route is requested | Both times: status `500`; `error_code` `SERVER_ERROR`; `message` "Something went wrong. Please try again."; the response body does not contain `secret detail` or `RuntimeException` |
| AC-14 | FR-02 | Any error response from AC-07 to AC-13 | The body and headers are read | `request_id` matches `^req_[0-9a-z]{26}$` and equals the `X-Request-Id` header |
| AC-15 | FR-02 | A test route under `api/*` throws `ApiException('x', 'CONFLICT', 409)` | The route is requested | Status `409`; `error_code` `CONFLICT`; `message` `x`; no `errors` key |
| AC-16 | FR-03 | No user with `user@example.com` or `johnlloyd` | `POST /api/v1/auth/register` with `username` `johnlloyd`, `email` `user@example.com`, `password` and `password_confirmation` `password123` | Status `201`; `message` "Account created successfully."; `data.user` keys are exactly `id`, `username`; `users` has 1 row with `status` `active` and `last_login_at` null; no `profiles` table is written |
| AC-17 | FR-03 | No users | Register with `username` ` JohnLloyd ` and `email` ` User@Example.COM ` | `201`; stored `username` is `johnlloyd`, stored `email` is `user@example.com` |
| AC-18 | FR-03 | A user with `user@example.com` | Register with `user@example.com` and `USER@example.com` | Both: `422`; `errors.email[0]` is "This email is already registered."; `users` still has 1 row |
| AC-19 | FR-03 | A user with `username` `johnlloyd` | Register with `johnlloyd` and with `JohnLloyd` | Both: `422`; `errors.username[0]` is "This username is already taken."; `users` still has 1 row |
| AC-20 | FR-03 | No users | Register with, one case each: `username` of 2 characters; of 31 characters; `john lloyd`; `email` `not-an-email`; `password` of 7 characters; of 73 characters; `password_confirmation` different; each field missing | Every case: `422`, `error_code` `VALIDATION_ERROR`, and `errors` contains the invalid field's key; `users` has 0 rows |
| AC-21 | FR-03, NFR-01 | A successful registration with `password` `password123` | The response JSON and the `users` row are read | The response has no key `password` at any depth and does not contain `password123`; `users.password` starts with `$2y$`, `Hash::check('password123', …)` is `true` |
| AC-22 | FR-03 | A successful registration | The response is read | `data` has no `token` key; `GET /api/v1/auth/user` with the same cookies returns `401` |
| AC-23 | FR-03, FR-16 | No users | Register with the valid payload plus `status` `suspended`, `id` `99`, `email_verified_at` `2020-01-01`, `role` `admin` | `201`; the row has `status` `active`, an `id` other than `99`, `email_verified_at` null, `role` `user` |
| AC-24 | FR-03, NFR-09 | A user with `user@example.com` | `RegisterHandler::execute` is called directly with the same email (validation bypassed) | It throws `ApiException` with status `409` and code `CONFLICT`; `users` still has 1 row |
| AC-25 | FR-03, NFR-09 | No users | The same valid register request is sent twice in a row | First `201`, second `422` `errors.email`; `users` has 1 row |
| AC-26 | FR-04, FR-09, NFR-03 | An active user (`user@example.com`, `password`) and a request with header `Origin: http://localhost:5173` | `POST /api/v1/auth/login` with `email` and `password` | Status `200`; `message` "Logged in successfully."; `data.user` keys are exactly `id, username, email, role, is_admin, status, email_verified_at, created_at`; `data` has no `token` key; the response sets cookie `kliq_session` with `HttpOnly` and `SameSite=Lax`; `users.last_login_at` is not null; replaying the cookie, `GET /api/v1/auth/user` returns `200` |
| AC-27 | FR-04, NFR-03 | An active user and a request without `Origin` | `POST /api/v1/auth/login` with `email`, `password`, `device_name` `Pixel 8` | `200`; `data.token` is a non-empty string; `PersonalAccessToken::findToken(data.token)` returns a token with `name` `Pixel 8` and the user as tokenable; `expires_at` is within 1 minute of now + 43,200 minutes; `Authorization: Bearer <token>` on `GET /api/v1/auth/user` returns `200` |
| AC-28 | FR-04, NFR-02 | An active user | Login with an unknown email, then with the right email and a wrong password | Both: `401`, `error_code` `INVALID_CREDENTIALS`, `message` "The provided credentials are incorrect."; the two bodies are equal except `request_id` |
| AC-29 | FR-04 | Users with `status` `suspended`, `inactive`, `pending_verification` and a known password | Login with the correct password; then login as the suspended user with a wrong password | Correct password: `403`, `error_code` `ACCOUNT_NOT_ACTIVE`, `message` "This account is not active."; no `personal_access_tokens` row; `last_login_at` unchanged. Wrong password: `401` `INVALID_CREDENTIALS` |
| AC-30 | FR-04 | A soft-deleted user (`deleted_at` set) with a known password | Login with the correct password | `401`, `error_code` `INVALID_CREDENTIALS` |
| AC-31 | FR-04 | An active user | Login with: `email` missing; `password` missing; `email` `not-an-email`; no `Origin` header and no `device_name`; `device_name` of 101 characters | Every case: `422`, `VALIDATION_ERROR`; `errors` contains `email`, `password`, `email`, `device_name`, `device_name` respectively |
| AC-32 | FR-04 | An active user and a request with `Origin: http://localhost:5173` | Login with `device_name` `Browser` | `200`; `data.token` is present; no `kliq_session` cookie is set |
| AC-33 | FR-04 | An active user with `user@example.com` | Login with `email` ` USER@Example.COM ` and the right password and a `device_name` | `200` |
| AC-34 | FR-04, NFR-02 | No user with `ghost@example.com`; `Hash::check` is spied | Login with `ghost@example.com` | `401`; `Hash::check` was called exactly once |
| AC-35 | FR-04, NFR-04 | An active user; the query log is on | A successful login in token mode, then in session mode | Each: exactly 1 SELECT and 1 UPDATE against `users` |
| AC-36 | FR-05 | A user with two tokens, A and B | `POST /api/v1/auth/logout` with token A | `200`; `message` "Logged out successfully."; `data` is `null`; token A's row is gone; token B's row remains; `GET /api/v1/auth/user` with token A returns `401` `UNAUTHENTICATED`; with token B returns `200` |
| AC-37 | FR-05 | A web login has produced a session cookie | `POST /api/v1/auth/logout` with the cookie and `Origin` | `200`; replaying the old cookie on `GET /api/v1/auth/user` returns `401` |
| AC-38 | FR-05 | No credentials, and an already revoked token | `POST /api/v1/auth/logout` | Both: `401` `UNAUTHENTICATED` |
| AC-39 | FR-05, FR-07 | A `suspended` user with a token | `POST /api/v1/auth/logout` | `200`; the token row is deleted |
| AC-40 | FR-06, NFR-01 | An active user with a token | `GET /api/v1/auth/user` | `200`; `message` "Current user retrieved successfully."; `data.user` keys are exactly the eight from AC-26 with values equal to the row (`is_admin` `false` for `role` `user`); no `password` key |
| AC-41 | FR-06, FR-16, NFR-04 | `User` models with set attributes (no database), `role` `user` and `role` `admin` | `GetCurrentUserQuery::execute($user)` | Returns an array with exactly the eight keys of AC-26; `role` is `user` with `is_admin` `false`, and `admin` with `is_admin` `true`; `created_at` is an ISO-8601 string; `email_verified_at` is `null` when unset; no database query ran |
| AC-42 | FR-07 | A test route behind `auth:sanctum` and `account.active`; users with each status | Request with each user's token | `active`: `200`; `inactive`, `pending_verification`, `suspended`, `deleted`: `403`, `error_code` `ACCOUNT_NOT_ACTIVE`, `message` "This account is not active." |
| AC-43 | FR-08 | An active user; limiter state cleared | 5 logins with `user@example.com` and a wrong password from one IP, then a 6th; then a login for `other@example.com` from the same IP | First 5: `401`. 6th: `429`, `error_code` `TOO_MANY_REQUESTS`, header `Retry-After` is a positive integer. `other@example.com`: `401` |
| AC-44 | FR-08 | Limiter state cleared | 20 logins with 20 different emails from one IP, then a 21st | First 20: `401`. 21st: `429` |
| AC-45 | FR-08 | A user with `user@example.com`; limiter state cleared | 5 registrations with that email from one IP, then a 6th | First 5: `422`. 6th: `429` with `Retry-After` |
| AC-46 | FR-08, NFR-06 | The application is booted | `RateLimiter::limiter('auth-login')` and `('auth-register')` are called with a request | `auth-login` returns two limits (5 per minute keyed by the lower-cased, trimmed email joined to the IP with a vertical bar, so a request with email ` User@Example.com ` and IP `127.0.0.1` is keyed `user@example.com`, bar, `127.0.0.1`; 20 per minute keyed by the IP alone); `auth-register` returns one limit (5 per minute keyed by the IP) |
| AC-47 | FR-09 | The application is booted | `OPTIONS /api/v1/auth/login` with `Origin: http://localhost:5173`, `Access-Control-Request-Method: POST`, `Access-Control-Request-Headers: content-type,x-xsrf-token` | Header `Access-Control-Allow-Origin` is `http://localhost:5173`; `Access-Control-Allow-Credentials` is `true` |
| AC-48 | FR-09 | The application is booted | The same preflight with `Origin: http://evil.example` | No `Access-Control-Allow-Origin` header |
| AC-49 | FR-09 | The application is booted | `GET /sanctum/csrf-cookie` with `Origin: http://localhost:5173` | Status `204`; a `XSRF-TOKEN` cookie is set; `Access-Control-Allow-Origin` is `http://localhost:5173` |
| AC-50 | FR-09, NFR-03 | The test environment | `config()` is read | `session.http_only` is `true`; `session.same_site` is `lax`; `session.cookie` is `kliq_session`; `sanctum.expiration` is `43200`; `cors.supports_credentials` is `true` |
| AC-51 | FR-09 | The finished `backend/.env.example` | The file is read | It contains the keys `APP_URL`, `FRONTEND_URL`, `DB_CONNECTION`, `DB_DATABASE`, `SESSION_DRIVER`, `SESSION_LIFETIME`, `SESSION_COOKIE`, `SESSION_DOMAIN`, `SESSION_SAME_SITE`, `SESSION_SECURE_COOKIE`, `SANCTUM_STATEFUL_DOMAINS`, `SANCTUM_TOKEN_EXPIRATION`, `CORS_ALLOWED_ORIGINS` |
| AC-52 | FR-10 | The axios instance, created in mode `test`, and again with `MODE` stubbed to `development` and the module re-imported | Its `defaults` are read | `baseURL` equals `import.meta.env.VITE_API_BASE_URL` in `test` and `''` in `development`; `withCredentials` is `true`; `withXSRFToken` is `true`; `headers.Accept` is `application/json` |
| AC-53 | FR-10 | A mocked adapter returns `200` with body `{success:true,message:"ok",data:{a:1}}`, then `422` with `{success:false,message:"Validation failed.",error_code:"VALIDATION_ERROR",errors:{email:["x"]},request_id:"req_1"}` | `http.post('/api/v1/auth/register', {})` is awaited each time | First resolves to the body (not an AxiosResponse). Second rejects with an object where `isApiError` is `true`, `status` `422`, `message` "Validation failed.", `fields` `{email:["x"]}` |
| AC-54 | FR-10 | A mocked adapter fails with no response | A request is made | Rejects with `status` `0`, `message` "Unable to reach the server. Check your connection and try again.", `fields` `{}` |
| AC-55 | FR-10 | A listener on `auth:unauthorized` | `401` on `/api/v1/profile`, `419` on `/api/v1/profile`, `403` with `error_code` `ACCOUNT_NOT_ACTIVE` on `/api/v1/profile`, `403` `ACCOUNT_NOT_ACTIVE` on `/api/v1/auth/login`, `401` on `/api/v1/auth/login`, `401` on `/api/v1/auth/register`, `401` on `/api/v1/auth/user`, `403` with `error_code` `FORBIDDEN` on `/api/v1/profile` | The listener runs once each for the first three requests and not for the other five |
| AC-56 | FR-15, NFR-10 | The components are rendered | `Button loading`, `Input label="Email" error="Required"`, `Alert` | The button is disabled with `aria-busy="true"`; the input is found by label text "Email", has `aria-invalid="true"` and `aria-describedby` equal to the id of an element with text "Required"; the alert has role `alert` |
| AC-57 | FR-13 | `http` is mocked | `register`, `login`, `logout`, `getUser` of `useAuthApi()` are called | `register` and `login` call `GET /sanctum/csrf-cookie` first, then `POST /api/v1/auth/register` or `/api/v1/auth/login` with the payload (login payload has no `device_name`); `logout` calls `POST /api/v1/auth/logout`; `getUser` calls `GET /api/v1/auth/user`; each resolves to the mocked body |
| AC-58 | FR-13 | `AuthProvider` with a mocked `useAuthApi` | `getUser` resolves a user; `getUser` rejects; `auth:unauthorized` is dispatched; `logout` rejects | Status becomes `authenticated`; `unauthenticated`; `unauthenticated` with `user` null; `unauthenticated` with `user` null |
| AC-59 | FR-13 | Guards inside a memory router with a mocked `useAuth` | Status `loading`; status `unauthenticated` at `/`; status `authenticated` at `/login` | "Loading…" with role `status`; the location becomes `/login` with `state.from.pathname` `/`; the location becomes `/` |
| AC-60 | FR-12, NFR-09, NFR-10 | `LoginPage` with a mocked `useAuth().login` | Email and password are typed and "Log in" is clicked, with `login` pending, then rejecting `ApiError` `401` "The provided credentials are incorrect.", then `ApiError` `422` with `fields.email` | `login` is called with the typed values; while pending the button reads "Logging in…" and is disabled; the alert shows the 401 message; the field error shows under Email with `aria-invalid="true"`; entered values remain; with router state `registered: true` the text "Account created. Log in to continue." shows; success navigates to `/` |
| AC-61 | FR-11, NFR-09, NFR-10 | `RegisterPage` with a mocked `useAuth().register` | The four fields are filled and "Create account" is clicked, pending, then rejecting `ApiError` `422` with `fields.email`, then resolving | `register` is called with `username`, `email`, `password`, `password_confirmation`; pending: button "Creating account…", disabled; the email error shows under Email; success navigates to `/login` with state `{registered: true}` |
| AC-62 | FR-13, FR-17 | `HomePage` with a mocked `useAuth` (`user.username` `johnlloyd`, `is_admin` `false`, then `true`) | The page renders and "Log out" is clicked | Text "Signed in as johnlloyd"; no `admin-badge` element while `is_admin` is `false`, and one with text "Admin" when it is `true`; `logout` is called; navigation goes to `/login` |
| AC-63 | FR-13 | The route table in a memory router, status `unauthenticated` | `/` and `/unknown` are visited; then status `authenticated` and `/login` is visited | `/` lands on `/login`; `/unknown` lands on `/login` (via `/`); with status `authenticated`, `/login` lands on `/` |
| AC-64 | NFR-06, NFR-07 | The finished `backend/` tree | `test ! -d backend/app/Domain`, `test ! -d backend/app/Http/Resources`, `grep -rl JsonResource backend/app`, and listing the Auth classes | No `app/Domain` or `Http/Resources` directory; `grep` finds nothing; Handlers are in `app/Handlers/Auth/`, the Query in `app/Queries/Auth/`, FormRequests directly in `app/Http/Requests/` |
| AC-65 | NFR-08 | Both apps installed | `cd backend && php artisan test`; `cd webapp && npm test` | Both exit `0`; `webapp/src/test/runner.test.ts` is among the passing tests |
| AC-66 | NFR-10 | The two pages in a browser | MT-07 is run | Every step in MT-07 passes |
| AC-67 | FR-16 | A test route under `api/*` behind `auth:sanctum`, `account.active` and `admin`; an active user with `role` `user` and one with `role` `admin`, each with a token | The route is requested with each token, then with no credentials | `user`: `403`, `error_code` `FORBIDDEN_ADMIN_ACCESS`, `message` "Access denied. Administrator privileges required."; `admin`: `200`; no credentials: `401` `UNAUTHENTICATED` |
| AC-68 | FR-16, NFR-01 | Migrations have run on an empty database | `DatabaseSeeder` runs (`$this->seed()`); then `grep -rniE "softdev\|admin123" backend/app backend/database backend/routes webapp/src webapp/app` | `users` has 0 rows; the `grep` prints nothing |
| AC-69 | FR-17, NFR-11 | `HomePage` with a mocked `useAuth` (`is_admin` `false`), `http` mocked, fake timers | The page renders; the items titled Explore, Messages, Parties, Settings and Home are clicked in turn; with Parties open, 3 seconds pass | No `http` method was called; each click shows its heading: "Explore & Discover Hangouts", "watch-party-chat", "Cyberpunk 2077: Phantom Liberty 4K", "Account & App Settings", "Home Dashboard"; the Parties position text `04:18` is unchanged after the 3 seconds |
| AC-70 | FR-17 | `HomePage` with a mocked `useAuth`: `is_admin` `true`, then `false` | The control titled "Admin Control Center" (admin) or "Shield Security" (non-admin) is clicked | Admin: an element with `role="dialog"` and heading "Kliq Administrator Control Center" opens, and its text contains none of `kliq.test`, `localhost`, `http`, `5432`, `PostgreSQL`; non-admin: no `role="dialog"` element exists |
| AC-71 | FR-16 | `AdminGuard` as a layout route inside a memory router, with a mocked `useAuth` | Status `loading`; `unauthenticated` at the guarded path; `authenticated` with `is_admin` `false`; `authenticated` with `is_admin` `true` | "Loading…" with role `status`; the location becomes `/login` with `state.from.pathname` equal to the guarded path; the location becomes `/`; the child route renders |
| AC-72 | FR-09 | The finished `backend/.env.example`; the application booted with `sanctum.stateful` set to `['localhost:3010']`; an active user | The file is read; `POST /api/v1/auth/login` with `email` and `password`, no `device_name`, header `Origin: http://localhost:3010` | The file has `APP_URL=http://kliq.test`, `FRONTEND_URL=http://localhost:3010`, `SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `CORS_ALLOWED_ORIGINS=http://localhost:3010`; the login returns `200` and sets `kliq_session` (not `422` with `errors.device_name`) |
| AC-73 | FR-10 | `webapp/vite.config.ts` evaluated for mode `development`; the finished `webapp/.env.example` | Its `server` block is read; the file is read | `server.port` is `3010`, `server.strictPort` is `true`, `server.proxy` has the keys `/api` and `/sanctum`; the file sets a non-empty `VITE_API_BASE_URL` and has no `VITE_BACKEND_URL` |
| AC-74 | §4 Scope (theme note) | The web app in a browser | MT-08 is run | Every step in MT-08 passes |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Register with a short, long, malformed or mismatched field | `422` with the field's key in `errors` | AC-20 |
| EC-02 | Invalid input | Login with a malformed email, or `device_name` of 101 characters | `422` | AC-31 |
| EC-03 | Invalid input | Email or username in a different case or with surrounding spaces | Trimmed and lower-cased before validation, storage and lookup | AC-17, AC-18, AC-19, AC-33 |
| EC-04 | Empty data | Register or login with an empty body | `422` with every required field in `errors` | AC-09, AC-31 |
| EC-05 | Empty data | Login `device_name` absent and no allowed origin | `422` `errors.device_name` | AC-31 |
| EC-06 | Permission | Protected route with no credentials, a revoked token, or an expired token | `401` `UNAUTHENTICATED` | AC-10, AC-36, AC-38 |
| EC-07 | Permission | Account becomes `suspended` while holding a token or a web session | `403` `ACCOUNT_NOT_ACTIVE` on protected routes; logout still works; the web client treats the `403` as a sign-out | AC-39, AC-42, AC-55 |
| EC-08 | Permission | Browser request from an origin that is not allowed | No CORS allow headers; the browser blocks it | AC-48 |
| EC-09 | Failure | Unexpected server exception | `500` `SERVER_ERROR` with a fixed message, no detail | AC-13 |
| EC-10 | Failure | CSRF token missing or wrong on a stateful `POST` | `419` `CSRF_TOKEN_MISMATCH` | AC-12 |
| EC-11 | Failure | Server unreachable from the web client | Alert "Unable to reach the server. Check your connection and try again." | AC-54, AC-60, AC-61 |
| EC-12 | Failure | Two simultaneous registrations with the same email | One succeeds; the other gets `409` `CONFLICT` from the unique index | AC-24 |
| EC-13 | Unexpected behavior | Register submitted twice | First `201`, second `422`; one row; the web button is disabled while pending | AC-25, AC-61 |
| EC-14 | Unexpected behavior | Token reused after logout | `401` | AC-36 |
| EC-15 | Unexpected behavior | Browser request carries `device_name` | Token mode is used and no cookie session is started | AC-32 |
| EC-16 | Unexpected behavior | Cookie session expires or is invalidated while the app is open | The next protected call returns `401`; the client dispatches `auth:unauthorized`; the guard redirects to `/login` | AC-55, AC-58, AC-59 |
| EC-17 | Unexpected behavior | Soft-deleted account tries to log in | Same `401` as an unknown email | AC-30 |
| EC-18 | Permission | A `user` calls a route behind `admin` | `403` `FORBIDDEN_ADMIN_ACCESS`; the web client does not sign out (only `ACCOUNT_NOT_ACTIVE` dispatches `auth:unauthorized`) | AC-67, AC-55 |
| EC-19 | Permission | A register body carries `role` `admin` | Ignored; the account is stored with `role` `user` | AC-23 |
| EC-20 | Permission | A non-admin opens a page behind `AdminGuard` | Redirected to `/` | AC-71 |
| EC-21 | Failure | Web dev origin missing from `SANCTUM_STATEFUL_DOMAINS` | Login is not stateful and fails with `422` `errors.device_name`; the committed `.env.example` lists `localhost:3010` so a fresh checkout works | AC-72 |

---

## 12. Testing Strategy

### Unit Testing

All unit tests extend `Tests\TestCase` (application booted) and touch no database.

| Target | Cases | Covers |
| --- | --- | --- |
| `backend/tests/Unit/UserModelTest.php` — `User` | hidden, casts, fillable without `role`, soft deletes, status and role constants, `isAdmin()` | AC-03 |
| `backend/tests/Unit/ApiResponseTest.php` — `ApiResponse::success`, `error` | key sets, `request_id` format and header | AC-06, AC-14 |
| `backend/tests/Unit/GetCurrentUserQueryTest.php` — `GetCurrentUserQuery::execute` | eight keys, `role` / `is_admin` for both roles, ISO-8601, null verification, zero queries | AC-41 |
| `webapp/src/test/runner.test.ts` | jsdom environment and jest-dom matchers work | AC-65 |
| `webapp/app/axios/http.test.ts`, `axiosApiErrors.test.ts` | instance config in `test` and `development` mode, body unwrapping, `ApiError` normalization, network error, `auth:unauthorized` rules | AC-52, AC-53, AC-54, AC-55 |
| `webapp/app/devTopology.test.ts` | `vite.config.ts` server block; `.env.example` keys | AC-73 |
| `webapp/src/components/ui/ui.test.tsx` | Button loading, Input error wiring, Alert role | AC-56 |
| `webapp/src/module/auth/api/auth.api.test.ts` | call order and payloads with `http` mocked | AC-57 |
| `webapp/src/module/auth/context/AuthContext.test.tsx` | four status transitions | AC-58 |
| `webapp/src/module/auth/guards/guards.test.tsx` | loading, redirect both ways, admin redirect | AC-59, AC-71 |
| `webapp/src/module/auth/pages/LoginPage.test.tsx`, `RegisterPage.test.tsx`, `webapp/src/module/home/pages/HomePage.test.tsx`, `webapp/app/routes.test.tsx` | page states, field and form errors, navigation, route table; Home shell views, badge, idle timer, admin dialog | AC-60, AC-61, AC-62, AC-63, AC-69, AC-70 |

### Integration Testing

Feature tests extend `Tests\Feature\DisposableDatabaseTestCase` (PostgreSQL `*_test` database, `RefreshDatabase`) unless the row says no database. The test environment's own allowed origin is `http://localhost:5173` (`phpunit.xml`: `SANCTUM_STATEFUL_DOMAINS`, `CORS_ALLOWED_ORIGINS`), which the ACs' `Origin` headers use; the dev origin `:3010` is checked by AC-72.

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `backend/tests/Feature/Auth/UsersSchemaTest.php` | migrations run | columns, nullability, default, unique and status indexes, scaffold tables | AC-01, AC-02 |
| `backend/tests/Feature/Api/RouteMapTest.php` (no database) | booted app | route names, methods, middleware; unversioned routes `404` | AC-04, AC-05 |
| `backend/tests/Feature/Api/ApiEnvelopeTest.php` (no database) | test routes registered in the test | `404`, `403`, `419`, `500` (debug on and off), `ApiException`, `request_id` | AC-07, AC-11 to AC-15 |
| `backend/tests/Feature/Api/CorsTest.php` (no database) | booted app | preflights, csrf-cookie, config values | AC-47, AC-48, AC-49, AC-50 |
| `backend/tests/Feature/Auth/AccountActiveMiddlewareTest.php` | users per status, a test route | `200` and `403` | AC-42 |
| `backend/tests/Feature/Auth/AuthRateLimitersTest.php` (no database) | booted app | limiter definitions | AC-46 |
| `POST /api/v1/auth/register` — `RegisterEndpointTest.php`, `RegisterHandlerTest.php` | empty `users` | `201`, empty body `422`, normalization, duplicates, validation matrix, hash, no token, mass assignment, race, double submit, `429` | AC-06, AC-09, AC-16 to AC-25, AC-45 |
| `GET /api/v1/auth/user` — `CurrentUserEndpointTest.php` | active user with token | `200` payload, `401` | AC-10, AC-40 |
| `POST /api/v1/auth/login` — `LoginEndpointTest.php` | active, non-active and soft-deleted users; `Origin` header; query log; `Hash` spy; cleared limiter | `405` on `PUT`, session and token modes, `401`, `403`, `422`, `429`, query counts, cookie flags | AC-08, AC-26 to AC-35, AC-43, AC-44 |
| `POST /api/v1/auth/logout` — `LogoutEndpointTest.php` | tokens A and B; session cookie replay | revoke one token, session invalidation, `401`, non-active allowed | AC-36 to AC-39 |
| `backend/tests/Feature/Auth/AuthFlowTest.php` | empty `users` | register → login (token) → user → logout → user `401`; register → cookie replay `401` → login (session) → user → logout → user `401` | AC-22, AC-27, AC-36, AC-37 (end to end) |
| `backend/tests/Feature/Auth/AdminAccessTest.php` | `user` and `admin` users with tokens; a test route behind `auth:sanctum`, `account.active`, `admin` | `403` `FORBIDDEN_ADMIN_ACCESS`, `200`, `401` | AC-67 |
| `backend/tests/Feature/Auth/DatabaseSeederTest.php` | migrations run | `$this->seed()` leaves `users` empty | AC-68 |
| `backend/tests/Feature/Api/DevTopologyTest.php` | `.env.example` read; `sanctum.stateful` set to `['localhost:3010']`; active user | env values; stateful login from `:3010` | AC-72 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Empty `kliq` database migrated; the API served by Herd at `http://kliq.test` (or `php artisan serve` on `:8000` with `VITE_API_BASE_URL=http://localhost:8000`); `npm run dev` on `:3010` | 1. Open `http://localhost:3010/`. 2. Click "Create an account"; register `johnlloyd`, `user@example.com`, `password123`. 3. Log in. 4. Refresh. 5. Click "Log out". 6. Open `/` again | 1: lands on `/login`. 2: lands on `/login` with the banner. 3: Home shows "Signed in as johnlloyd". 4: still signed in. 5: lands on `/login`. 6: lands on `/login` | SC-01, AC-26, AC-58 to AC-63 |
| MT-02 | MT-01 step 3 done | Browser devtools → Application → Cookies for `localhost` | `kliq_session` is `HttpOnly` and `SameSite=Lax`; `XSRF-TOKEN` is present and not `HttpOnly`; local and session storage hold no token | AC-26, AC-49, NFR-03 |
| MT-03 | The `johnlloyd` account exists | Register again with `user@example.com`; throttle the network to "Slow 3G" and click "Create account" | "This email is already registered." under Email; the button is disabled and reads "Creating account…" until the response | AC-18, AC-25, AC-61 |
| MT-04 | The account exists | Log in with a wrong password 6 times in one minute | Attempts 1 to 5 show "The provided credentials are incorrect."; the 6th shows "Too many requests. Try again later." | AC-28, AC-43, AC-60 |
| MT-05 | The account exists | `curl -s -X POST http://kliq.test/api/v1/auth/login -H 'Accept: application/json' -H 'Content-Type: application/json' -d '{"email":"user@example.com","password":"password123","device_name":"curl"}'`; then `curl -s -H 'Accept: application/json' -H 'Authorization: Bearer <token>' http://kliq.test/api/v1/auth/user`; then `POST …/logout` with the same header; then the user call again | Login `200` with `data.token`; user `200`; logout `200`; the last call `401` | SC-06, AC-27, AC-36 |
| MT-06 | The account exists; in `php artisan tinker` run `App\Models\User::first()->update(['status' => 'suspended'])` | Log in on the web; call the user endpoint with a token obtained before the change | Login shows "This account is not active."; the old token returns `403` `ACCOUNT_NOT_ACTIVE` | AC-29, AC-42 |
| MT-07 | The web app is running | Use only the keyboard on `/login` and `/register`; submit with errors; repeat with a screen reader or the browser's accessibility tree | Tab order follows the visual order; the focus ring is visible on every control; each input is announced with its label; an error is announced (alert or described by the input) | AC-66, NFR-10 |
| MT-08 | The web app is running; MT-01 step 3 done | Set the OS or browser to light, open `/login`, `/register` (logged out) and `/` (logged in); switch to dark and repeat | Light: each page renders a light background with dark text, and alerts and the Admin badge stay readable. Dark: each page renders the dark palette. No page keeps the other scheme | AC-74 |

**Test command:** `cd backend && php artisan test` · `cd webapp && npm test && npm run typecheck`

---

## 13. Security Considerations

### Authentication

- Protected routes use `auth:sanctum`. It resolves the cookie session for a request from a stateful origin (`SANCTUM_STATEFUL_DOMAINS`) and a bearer token otherwise. Unauthenticated: `401` `UNAUTHENTICATED`.
- Public: `POST register`, `POST login`, `GET /sanctum/csrf-cookie`. Stateful `POST` requests (including register and login) require the CSRF token; a missing or wrong token returns `419`.
- Session cookie: `HttpOnly`, `SameSite=Lax`, `Secure` in production (`SESSION_SECURE_COOKIE=true`), session id regenerated at login, session invalidated at logout. Tokens: expire after 43,200 minutes; only the hash is stored (Sanctum); the plain text is returned once, at login.

### Authorization

Roles are `user` (default) and `admin` (FR-16). No route requires `admin` in this ticket; the `admin` middleware is the only authorization for admin routes. The web `AdminGuard`, the Admin badge and the admin dialog are display logic only.

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Guest | `register`, `login`, `GET /sanctum/csrf-cookie` | `logout`, `user`: `401` `UNAUTHENTICATED` |
| Authenticated, `status` `active`, `role` `user` | `logout`, `user` | A route behind `admin`: `403` `FORBIDDEN_ADMIN_ACCESS` |
| Authenticated, `status` `active`, `role` `admin` | `logout`, `user`, routes behind `admin` | — |
| Authenticated, `status` not `active` (any role) | `logout` | `user` and every later protected route: `403` `ACCOUNT_NOT_ACTIVE` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `register.username` | required, string, trimmed and lower-cased, 3–30 characters, matches `^[a-z0-9_]+$`, unique in `users.username` | `422`; duplicate: "This username is already taken." |
| `register.email` | required, string, trimmed and lower-cased, valid email (`email:rfc`), max 255, unique in `users.email` | `422`; duplicate: "This email is already registered." |
| `register.password` | required, string, 8–72 characters, `confirmed` | `422` |
| `login.email` | required, string, trimmed and lower-cased, valid email (`email:rfc`), max 255 | `422` |
| `login.password` | required, string, max 255 | `422` |
| `login.device_name` | required when the request has no session; otherwise nullable; string, max 100 | `422` |

Other validation messages are Laravel's defaults; the acceptance criteria assert the `errors` keys for them.

### Data Protection

- **Sensitive fields:** `users.password` (hash), `personal_access_tokens.token` (hash, Sanctum), the plain token (shown once), `users.email` (PII; D-07).
- **Exposure rules:** `password` is in `$hidden` and in no response; `register` returns only `id` and `username`; `email`, `role` and `is_admin` appear only in the owner's `user` payload; request bodies are not logged and `password`, `password_confirmation` stay in Laravel's `dontFlash` list; the error renderer returns no input and no exception detail. No account, password or other credential is seeded, committed, or shown in the web client, and the web client renders no hostname, port, database name or other environment detail (D-21, D-23).
- **Write protection:** `$fillable` is `username, email, password, status`; `role` is not mass-assignable and only a deliberate `forceFill` can change it (D-21); handlers receive `validated()` data only, and `RegisterHandler` sets `status` itself and never sets `role`.

### API Security

- **Object access (IDOR):** N/A — no endpoint takes a record ID; `user` and `logout` act only on the authenticated principal.
- **Mass assignment:** `status`, `id`, `email_verified_at`, `role` in a register body are ignored (AC-23).
- **Rate limits:** `auth-login` 5 per minute per email + IP and 20 per minute per IP; `auth-register` 5 per minute per IP; `429` with `Retry-After`.
- **Account enumeration:** login returns one body for unknown email, wrong password and soft-deleted user, and always runs one hash comparison. Registration reveals that an email or username is taken because the SRS requires rejecting duplicates (`3.1 Authentication…` §3.1.1 item 3); the register rate limit bounds the probing (D-13).
- **CORS:** only the origins in `CORS_ALLOWED_ORIGINS`, credentials allowed, no wildcard.

---

## 14. Implementation Notes

- **Conventions to follow:** `.agents/rules/conditional/backend.md` §1, §2, §4, `database.md` §1, §3, `frontend.md`, `frontend-react.md`, `testing.md`, `ui-design.md`, and the product docs `.agents/workspace/guides/kliq/` (read-only). No reference implementation exists in this repo.
- **Do not change:** `.agents/workspace/guides/kliq/**` and every kit file in `.agents/rules/`, `.agents/config/`, `.agents/resources/templates/`, `.agents/skills/`; `graphify-out/`; any other ticket's folder; the profile table and endpoints (T00002); forgot / reset password and email verification routes; any `mobapp/` or desktop client.
- **Known pitfalls:**
  - The scaffold's `users` migration, `UserFactory` and `DatabaseSeeder` use a `name` column that this spec removes; the seeder fails until TASK-05 fixes it.
  - Do not call `Hash::make` for `users.password`: the `hashed` cast hashes it, and hashing twice makes every login fail.
  - `php artisan install:api` creates a sample `GET /api/user` route; `routes/api.php` is replaced, which removes it (AC-05).
  - Laravel passes prepared exceptions to render callbacks: `TokenMismatchException` arrives as an HTTP exception with status 419, `AuthorizationException` as one with status 403, `ModelNotFoundException` as one with status 404. Map by status, and check against the installed Laravel version.
  - The Laravel HTTP test client does not keep cookies: feature tests replay the `kliq_session` cookie by hand. The auth guard also caches the resolved user inside one test, so call `$this->app['auth']->forgetGuards()` between a logout and the next request.
  - `statefulApi()` treats a request as stateful only when `Origin` or `Referer` matches `SANCTUM_STATEFUL_DOMAINS`; tests send `Origin: http://localhost:5173` (the `phpunit.xml` origin).
  - Through the Vite proxy the browser's `Origin` and `Referer` stay `http://localhost:3010` (`changeOrigin` rewrites only `Host`): `localhost:3010` must be in `SANCTUM_STATEFUL_DOMAINS`, or web login fails with `422` `errors.device_name` (EC-21; found by verify v2, Finding #6).
  - Herd's `http://kliq.test` and `http://localhost` are different sites, so `SameSite=Lax` cookies would not flow if the web app called the API directly in dev; the proxy keeps every dev request same-origin (D-22). Production builds call `VITE_API_BASE_URL` directly and still need a shared registrable domain (A-16).
  - Never seed or hard-code an account: the 2026-10-26 build shipped a demo admin credential in the login page (verify v2, Finding #1). `role` changes only through `forceFill` (D-21).
  - axios sends the `X-XSRF-TOKEN` header cross-origin only with `withXSRFToken: true` and `withCredentials: true` (AC-52).
  - bcrypt ignores bytes after 72: `max:72` counts characters, so a password with multi-byte characters can exceed 72 bytes and is truncated by the hasher (A-05).
  - The unique indexes include soft-deleted rows, so a deleted account's email and username cannot be registered again.
  - `graphify-out/graph.json` in this repo indexes another product (0 Kliq nodes): never cite it as evidence about Kliq code; use targeted search.
  - `.agents/scripts/check-changed.mjs` hardcodes `resources/` and needs a git repository and a root `vite.config`: it cannot check `webapp/`. Use `npm run typecheck`, `npm test` and, for config changes, `npm run build` (plan §1).
  - `context.md` and `touched-files.md` list candidate paths `backend/app/Http/Requests/Auth/…` and one `AuthEndpointsTest.php`; this spec supersedes them (flat FormRequests per `backend.md` §4, one test file per endpoint).
- **Config / environment:** `backend/.env.example` keys: `APP_NAME=Kliq`, `APP_URL=http://kliq.test`, `FRONTEND_URL=http://localhost:3010`, `DB_CONNECTION=pgsql`, `DB_DATABASE=kliq`, `SESSION_DRIVER=database`, `SESSION_LIFETIME=120`, `SESSION_COOKIE=kliq_session`, `SESSION_DOMAIN=null`, `SESSION_SAME_SITE=lax`, `SESSION_SECURE_COOKIE=false`, `SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `SANCTUM_TOKEN_EXPIRATION=43200`, `CORS_ALLOWED_ORIGINS=http://localhost:3010`. `webapp/.env.example`: `VITE_API_BASE_URL=http://kliq.test` (in dev the proxy target, in production builds the axios `baseURL`; D-22); no other `VITE_` key. Production: `SESSION_SECURE_COOKIE=true`, `SESSION_DOMAIN` set to the shared registrable domain (for example `.example.com`), `SANCTUM_STATEFUL_DOMAINS` and `CORS_ALLOWED_ORIGINS` set to the web origin; the web app and the API must share a registrable domain or cookie mode does not work (A-16).
- **Later tickets:** a new domain adds `routes/api/<domain>.php` and one line in the `v1` group of `routes/api.php`: `Route::prefix('<domain>')->middleware(['auth:sanctum', 'account.active'])->group(base_path('routes/api/<domain>.php'));`. An admin route appends `admin`: `->middleware(['auth:sanctum', 'account.active', 'admin'])`. T00002 extends `RegisterHandler`'s transaction to insert the profile. Each later ticket that ships a real Explore, Messages, Parties or Settings view replaces that mock view in `HomePage` (D-23).
- **Deployment / rollback:** deploy the API first (`php artisan migrate`), then the web build. Rollback: redeploy the previous web build, then `php artisan migrate:rollback` (drops `users`, `sessions`, `password_reset_tokens`, and `personal_access_tokens` with its own rollback); never roll back once real accounts exist.
- **Review findings:**
  - verify v2 #1 — no account or credential is seeded, committed, or rendered in the web client (`DatabaseSeeder` creates no row; no demo login on `/login`) → fixed 2026-10-28
  - verify v2 #2 — registration only registers; the web client goes to `/login` with `{registered: true}` and never logs in on the user's behalf → fixed 2026-10-28
  - verify v2 #3 — the auth provider starts `loading` and calls `getUser` on every mount; no auth state is kept in browser storage → fixed 2026-10-28
  - verify v2 #4 — a `422` with `fields` renders field errors only; the form Alert is for errors without fields → fixed 2026-10-28
  - verify v2 #5 — the auth pages carry no OAuth or forgot-password controls (Not Included); the login link reads "Create an account" → fixed 2026-10-28
  - verify v2 #6 — the committed `.env.example` files describe the D-22 topology, so a fresh checkout logs in from `:3010` (root cause: `investigation.md`) → resolved 2026-10-28 (TASK-27, TASK-28)
  - verify v2 #7, #8 — superseded by this version's FR-16, FR-17 (Case 2); residuals (idle timer, environment detail in the admin dialog, the `access-admin` Gate) → resolved 2026-10-28 (TASK-26, TASK-30)
  - verify v2 #9 — neutral colours come from the `--color-kliq-*` tokens, which switch with `prefers-color-scheme`; dark art panels use `.kliq-dark-scope`; no raw neutral hex in the pages → fixed 2026-10-28
  - code-review v1 #1 — rate-limiter keys read request input defensively (a non-string `email` keys as empty); malformed input is a throttled `422`, never a `500` → fixed 2026-10-28
  - code-review v1 #2–#7 (named by the user) — token-login cookie handling lives in `ForgetSessionCookieForTokenLogin`, not in a Handler or `AssignRequestId`; route pages are lazy-loaded and the Home views live in `src/module/home/components/`; password reveal is the `Input` `revealable` button; Home timers are cleared on unmount; migrations pass Pint; the dark palette is declared once → fixed 2026-10-28
  - verify v3 #1 — `index.html` sets no colours on `<body>`; the document body follows the `--color-kliq-*` tokens like the pages → fixed 2026-10-28
  - design-review v1 #1–#6 — Home shell text meets WCAG AA (4.5:1 under 18.66 px bold) in both schemes: CTAs on `from-blue-600 to-violet-600`, accent text `#7C3AED` / `#A78BFA` (`violet-700` on tints), status text emerald-700 / -800 and rose-800, avatar fills at the 700 shades, light `--color-kliq-muted` `#475569`; below `md` the channel sidebar collapses and the profile footer (Log out) renders in `<main>`, below `xl` the details sidebar collapses; #7 accent colours use the `kliq-violet` / `kliq-blue` tokens → fixed 2026-10-28
  - design-review v2 #8 — status chips keep AA on their `/20` tint in both schemes: the amber "Host" chip text is `amber-800` in light mode (`amber-300` dark) → fixed 2026-10-28

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | The code lives in this repository: `backend/` (Laravel) and `webapp/` (Vite + React + TypeScript) beside `.agents/`; the QueueMic layout in `.agents/config/queuemic.yml` is the precedent | Every path in the plan is renamed | Unconfirmed |
| A-02 | The kit's (React) rule set binds Kliq (Laravel API + React web), because `project-gate.md` has no `kliq` row and `.agents/config/kliq.yml` does not exist; the version step therefore runs in `recommend` mode (`versioning.md`: no config → discover and report, never edit) | Some conventions (FormRequests, `http` wrapper, `src/components/ui/`) change | Unconfirmed |
| A-03 | ~~One git repository at the project root~~ — superseded in v1.1: `backend/` and `webapp/` are separate git repositories with their own `origin`, each on branch `T00001`; the root repository holds no commit | A `kliq.yml` for the version step needs one `repo:` entry per app | Confirmed 2026-10-28 (`git -C backend` / `git -C webapp`) |
| A-04 | The Laravel skeleton is version 11 or newer (`bootstrap/app.php` configures routing, middleware and exceptions; `php artisan install:api` and `config:publish` exist); PostgreSQL is reachable with `DB_CONNECTION=pgsql`; Docker or a local `kliq_test` database exists for tests | Task Files and commands change for another skeleton | Unconfirmed |
| A-05 | Password rule: 8–72 characters, no composition rules (the SRS only says "validate password requirements", `3.1` §3.1.5) | Stricter or looser rule is one line in `RegisterRequest` | Unconfirmed |
| A-06 | Username rule: 3–30 characters of `a-z`, `0-9`, `_`, stored lower-case (the SRS only says "unique public identifier") | One line in `RegisterRequest` plus data cleanup | Unconfirmed |
| A-07 | Email: login identifier, stored lower-case, valid per `email:rfc`, no DNS lookup, max 255 | One line in the two requests | Unconfirmed |
| A-08 | Every new account is `active`; `pending_verification` is never assigned in this ticket, so no login is blocked by email verification until roadmap row 07 | Registration would need a verification step and a blocked-login path | Unconfirmed |
| A-09 | Registration creates no `profiles` or `user_settings` row; T00002 adds the profile insert to `RegisterHandler`'s transaction | T00002 migrates data for accounts created before it | Unconfirmed |
| A-10 | Registration does not log the user in; the web client sends the user to `/login` (the SRS register example has no token) | Register would return a session or token and the Register page would skip the Login page | Unconfirmed |
| A-11 | Token lifetime 43,200 minutes (30 days); cookie session idle lifetime 120 minutes (`SESSION_LIFETIME`); the SRS gives no duration (`SEC` §11.7) | Env values only | Unconfirmed |
| A-12 | Limits: login 5 per minute per email + IP and 20 per minute per IP; register 5 per minute per IP (the SRS says "Strict", `API SPECIFICATION.md` §6.39) | Numbers in `AppServiceProvider` and the matching tests | Unconfirmed |
| A-13 | A user can hold several tokens (one per login); per-device revocation and pruning of expired tokens come with roadmap rows 08 and 40 | Tokens accumulate until expiry | Unconfirmed |
| A-14 | The two screens use the brand palette from `.agents/workspace/guides/kliq/assets/logos/BRAND_GUIDELINES.md` (primary `#7C3AED`, dark background `#080A12`, focus ring in dark `#38BDF8`) on neutral Tailwind slate in light mode, and follow `prefers-color-scheme` | Restyle only | Unconfirmed |
| A-15 | Timestamps are UTC (`APP_TIMEZONE=UTC`, the Laravel default) and serialized ISO-8601 | Format change in `GetCurrentUserQuery` | Unconfirmed |
| A-16 | Local topology (v1.1): API at `http://kliq.test` (Herd) or `http://localhost:8000`; web dev server `http://localhost:3010`, proxying `/api` and `/sanctum` to the API (D-22). In production the web app and the API share a registrable domain so `SameSite=Lax` cookies flow | On unrelated production domains the web client must use token mode, which this spec forbids in browser storage (D-01) | Local topology confirmed by the user on 2026-10-28; production unconfirmed |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Hybrid auth on one login endpoint: web gets a Sanctum SPA cookie session; native clients send `device_name` and get a personal access token. Both use `auth:sanctum` | Cookie session only; bearer token for every client (web keeps it in memory, so a refresh logs out) | Confirmed by the user on 2026-10-26. The kit's (React) rule sets cookie sessions for the web (`backend.md` §4) and the security baseline forbids tokens in browser storage; the roadmap needs token mode for native clients (rows 46, 63); issuing a token is a few lines and adding `device_name` later would not break the API either |
| D-02 | The envelope is the SRS shape (`API SPECIFICATION.md` §6.32–6.33): `success`, `message`, `data` / `error_code`, `errors`, `request_id` | Plain `data` and `{message, errors}` (`3.14` §3.14); the kit's `['message' => …]` alone | The API specification is the contract for the API; `message` stays present, so the kit's error shape is a subset and the web wrapper reads `message` and `errors` as the kit describes |
| D-03 | Errors are rendered in one place (`ApiResponse::fromThrowable`, registered in `bootstrap/app.php`); controllers have no `try/catch` | Per-method `try/catch` returning `['message' => $e->getMessage()]` (`backend.md` §2) | Validation, authentication, throttling and 404 happen before a controller runs, so a central renderer is needed anyway; a per-method catch would repeat the shape and would expose exception messages, against the SRS ("avoid exposing internal implementation details", §6.33). This departs from `backend.md` §2 on purpose |
| D-04 | `users` follows the two DB specs where they agree; `last_login_at` (chapter 5) over `last_seen_at` (chapter 9); statuses are the five lower-case values of chapter 9 and `SEC` §11.6, stored as `varchar(30)` with model constants; the FR 3.1.7 name "Disabled" maps to `inactive` | A database enum; the FR 3.1.7 names; `last_seen_at` | Login sets `last_login_at`; `last_seen_at` is a presence field (roadmap row 09). A varchar plus constants avoids a migration each time a state is added (`DB-B` §9.6 says "controlled application values") |
| D-05 | Primary key `bigint` auto-increment, exposed as `id` in the API | UUID or ULID, with a separate public id | `DB-B` §9.4 names `BIGINT` and the register example shows `"id": 25`; `DB-A` §5.33 allows it. A public id can be added later without breaking `id` |
| D-06 | Soft delete with `deleted_at`; the kit's real foreign keys apply from T00002 on (this table has no parent) | A `status`-only delete | Both DB specs list `deleted_at`; `database.md` §3 (React) |
| D-07 | `users.email` is stored in plain text; it is returned only to its owner and never logged. Protection at rest comes from database or disk encryption at deployment | Column-level encryption with a blind index | The login lookup and the unique index need the plain value; column encryption would need a blind-index scheme outside this slice. This reads "encrypt it at rest" in `security-baseline.md` as storage-level encryption. A reviewer who reads it as column-level must reopen this decision |
| D-08 | Email and username are lower-cased and trimmed before validation, storage and lookup, so plain unique indexes give case-insensitive uniqueness | `citext` columns; a unique index on `lower(email)` | Portable and identical in the test database; no PostgreSQL-specific migration code. Display casing belongs to T00002's `display_name` |
| D-09 | Keep the scaffold's `sessions` table and `SESSION_DRIVER=database`, and the scaffold's `password_reset_tokens` | Redis or file sessions; dropping both tables | Smallest diff; Redis arrives in roadmap row 41; roadmap rows 06 and 08 can reuse both tables |
| D-10 | The login limiter keys on email + IP, with a broader per-IP cap | Email only; IP only | Email-only lets an attacker lock a victim out (`SEC` §11.38); IP-only does not slow a single account attacked from many addresses |
| D-11 | Account status is enforced on every protected route by the `account.active` middleware; `logout` is exempt | Check at login only | `DB-B` §9.6 says status is enforced by backend authentication logic; a token issued before a suspension must stop working |
| D-12 | The client selects the mode: `device_name` present → token; absent → cookie session, which needs a stateful origin, otherwise `422` | A separate `/auth/token` endpoint; mode chosen by a header | The SRS defines one login endpoint (`API SPECIFICATION.md` §6.6); the validation rule keeps the behavior explicit |
| D-13 | A duplicate email or username is a `422` from the unique rules; `409` `CONFLICT` only for the unique-index race | `409` for every duplicate | The SRS validation error format carries per-field messages; the race cannot name the field |
| D-14 | Logout returns `200` with `data: null`, and the web client clears its state whatever the response | `204`; keep the user signed in when logout fails | One response shape for every client; the user's intent to leave wins (`3.1` §3.1.3 item 2) |
| D-15 | `request_id` is `req_` + lower-case ULID from the `AssignRequestId` middleware, with a fallback in `ApiResponse::error` for requests that match no route | A UUID; no request ID | Matches the SRS example `req_abc123`; a ULID needs no package |
| D-16 | The web app mirrors the kit's React layout in `webapp/`: `app/` and `src/module/<domain>/`, with the `@` alias pointing at `webapp/`; the scaffold's `src/main.tsx` stays the entry and `src/App.tsx` mounts the providers | Move the entry to `webapp/main.tsx`; a flat `src/` | Keeps the kit's `@/app/...` and `@/src/...` imports valid with the least change to the Vite scaffold |
| D-17 | FormRequests sit flat in `backend/app/Http/Requests/`; `ApiResponse` sits in `app/Http/Responses/` and is a helper, not an API Resource | `Requests/Auth/`; response methods on the base `Controller` | `backend.md` §4 lists `LoginRequest` and `RegisterRequest` flat; one helper class serves both controllers and the exception renderer |
| D-18 | Tests: PHPUnit feature tests on a PostgreSQL `*_test` database with a guard base class; Vitest + Testing Library for `webapp/` | SQLite in memory; Pest | Same engine as production (unique indexes, soft deletes); `testing.md` and the SRS testing chapter name PHPUnit, Vitest and Testing Library |
| D-19 | Clients read the role: `data.user` carries `role` and `is_admin` (FR-06, FR-16) | Keep the role server-side until admin endpoints exist; `is_admin` only | Confirmed by the user on 2026-10-28. The web shows an Admin badge and can guard admin pages without a second request; `role` leaves room for later roles, and `is_admin` spares clients a string comparison. Breaking only for clients built to v1.0, and none exist |
| D-20 | One server-side enforcement point: the `admin` middleware (`EnsureUserIsAdmin`), listed after `auth:sanctum` and `account.active`, returning `403` `FORBIDDEN_ADMIN_ACCESS`; no Gate or policy in this ticket | An `access-admin` Gate beside the middleware; reuse `FORBIDDEN` | Gates and policies come with the permissions work (roadmap rows 05, 19). A distinct code lets a client tell "not an admin" from `ACCOUNT_NOT_ACTIVE` (both `403`) without parsing messages, and the web client signs out only on the latter (FR-10) |
| D-21 | `role` is not mass-assignable and nothing seeds an account: `$fillable` excludes `role`, `RegisterHandler` never sets it, `DatabaseSeeder` creates no row; promotion is a manual `forceFill` until roadmap row 38 | `role` in `$fillable`; a seeded demo admin (`softdev`) | The user chose no seeded account on 2026-10-28. The seeded demo admin's password was published on the login page (verify v2, Finding #1). With `role` outside `$fillable`, a later `update($request->validated())` cannot promote a user |
| D-22 | Dev topology: Vite dev server on `:3010` (`strictPort`) proxying `/api` and `/sanctum` to `VITE_API_BASE_URL` (Herd `http://kliq.test`; default `http://localhost:8000`); axios `baseURL` `''` in development so dev requests are same-origin; production builds call `VITE_API_BASE_URL` directly | Web on `:5173` calling the API cross-origin (v1.0) | Confirmed by the user on 2026-10-28. Herd serves `kliq.test`, a different site from `localhost`, so a direct call would lose the `SameSite=Lax` session cookie; the proxy keeps it first-party. `localhost:3010` must be a stateful domain (§14) |
| D-23 | Home is an app-shell preview on static mock data in component state: no network request besides auth, nothing persisted; the simulated player starts paused and ticks only while playing; the admin dialog shows no environment detail | The v1.0 placeholder ("Signed in as" and Log out only) | Confirmed by the user on 2026-10-28 as the design direction for later tickets, which replace each mock view with the real one. The idle timer (a full re-render every second) and the hard-coded host and database port were cut: they cost renders and expose deployment facts without serving the preview |

### Open Questions

None.

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-26 | Initial | Created specification | — | All |
| 1.0 | 2026-10-26 | Minor | Align users.role column, EnsureUserIsAdmin middleware, and seeder account | Spec error / alignment found by verify run v1 (Case 1) | §4, §8, §10 |
| 1.1 | 2026-10-28 | Major | Admin role exposed to clients (`role`, `is_admin`; FR-16, D-19, D-20); Home becomes an app-shell preview on mock data (FR-17, NFR-11, D-23); dev topology Vite `:3010` + proxy to Herd (D-22); `role` not mass-assignable and no seeded account (D-21); resolves the §4 / §8 / §13 contradictions left by the 1.0 Minor row, which recorded a stakeholder request as Case 1. Kept as written: registration does not log in (FR-03, FR-11, A-10), and the pages follow `prefers-color-scheme` (§4; now verified by AC-74 / MT-08) | Stakeholder decisions after verify v2 (Case 2). Impact: `data.user` gains two keys; new error code `FORBIDDEN_ADMIN_ACCESS`; `HomePage` scope; dev port, env keys and CORS default change; `role` leaves `$fillable`. Plan revision 3 adds TASK-24 to TASK-31 | §1, §2, §4, §6 (FR-06, FR-09, FR-10, FR-13, FR-14, FR-16, FR-17), §7 (NFR-11), §8, §10 (AC-02, AC-03, AC-23, AC-26, AC-40, AC-41, AC-52, AC-62, AC-67 to AC-74), §11 (EC-18 to EC-21), §12 (tests, MT-01, MT-05, MT-08), §13, §14, §15 (A-03, A-16, D-19 to D-23) |
| 1.1 | 2026-10-28 | Minor | Review findings recorded — /webkit-fix T00001 --verify (run v2): #1–#5, #9 fixed; #6–#8 resolved | Fix pass v2.1 | §14 |
| 1.1 | 2026-10-28 | Minor | Review findings recorded — /webkit-fix T00001 --code-review (run v1): #1–#7 | Fix pass v1.1 | §14 |
| 1.1 | 2026-10-28 | Minor | Review findings recorded — /webkit-fix T00001 --verify (run v3): #1 | Fix pass v3.1 | §14 |
| 1.1 | 2026-10-28 | Minor | Review findings recorded — /webkit-fix T00001 --design-review (run v1): #1–#7 | Fix pass v1.1 | §14 |
| 1.1 | 2026-10-28 | Minor | Review findings recorded — /webkit-fix T00001 --design-review (run v2): #8 | Fix pass v2.1 | §14 |
