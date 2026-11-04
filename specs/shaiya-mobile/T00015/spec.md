# Feature Specification — Toast Notifications for Login and Character Select

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00015 |
| Feature Name | Toast Notifications for Login and Character Select |
| Created Date | 2026-11-04 |
| Specification Version | 1.0 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** a toast: a small card at the top of the Login and Character Select screens that shows one message, fades out after 3 s, and closes on a tap. It carries failures, session notices and two development-build confirmations.
- **Problem it solves:** every outcome message is written into the same inline status line as progress and instructions. So a failure reads like any other status text and replaces the state text the player needs; "Server full" overwrites "Select a server".
- **Why this feature exists:** players need a failure or a "Connection lost" notice to stand out from where they are, and the inline line to keep telling them what to do next.

---

## 2. Objective

### Main Goals

1. Show every failure and session notice on these two screens as a toast instead of inline text (D-01, D-02).
2. Keep progress, instructions and typing hints inline, so the inline line always describes the current state.
3. Author the toast once, as a prefab both screens nest and a designer edits in the Editor (T00005 D-16).

### Expected Outcome

- **Login:** a rejected login shows a toast "Invalid account or password" at the top of the screen while the form stays usable, and the status line is empty until the player types again.
- **Character Select:** a full server shows a toast "Server full", and the status panel keeps reading "Select a server".
- **Return to Login:** arriving after a dropped session shows a toast "Connection lost".
- **Dismissal:** every toast disappears 3 s after it appears, or when tapped.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Each message in §8 Message Map's "Toast" rows is shown as a toast and is not written to the inline line | 10 of 10 messages | PlayMode tests for AC-01 – AC-04, AC-07 – AC-12, AC-14, AC-15 |
| SC-02 | No message in the Message Map's "Inline" rows raises a toast | 0 toasts | AC-05, AC-06, AC-13 |
| SC-03 | A toast leaves the screen without input | Inactive ≤ 3.5 s (unscaled) after `Show`, with the authored timings | AC-16 |
| SC-04 | A visible or fading toast allocates no GC memory per frame | 0 B across 120 frames | AC-25 |
| SC-05 | One authored prefab, nested once in each screen, and no toast constructed in code | 1 asset · 2 nested instances · source guard green | AC-23 |

---

## 3. Background and Motivation

- **Current limitation:** No toast or transient-message component exists in `Assets/Scripts` (searched for `toast`, `snackbar`, `notification`, `banner`: none). Every message is written into an inline status line:
  - `LoginScreen.SubmitAsync` writes `outcome.Message` into the status line (`StatusText`).
  - `LoginScreen.Start` writes `NetworkSessionManager.PendingNotice` into the status line.
  - `CharacterSelectScreen` writes `GameClient.ServerFullMessage` and `LoginMessages.Unreachable` into `statusLabel`, replacing "Select a server" or the roster's state line.
- **Business or technical reason:** The Editor-first UI brief of 2026-11-04 (`.agents/specs/shaiya-mobile/T00005/refactor-implementation.md`) lists `ToastNotification.prefab` among the Login screen's parts. T00005 §4 *Not Included* deferred it to its own specification.
- **Why this solution is needed:** A toast separates "something just happened" from "where you are" without the modal interruption a popup imposes on a recoverable failure; the trade-offs are in §15.

---

## 4. Scope

### Included

- `ToastNotification` **(new)** and `Assets/Prefabs/UI/Common/ToastNotification.prefab` **(new)**, nested once in `LoginScreen.prefab` and once in `CharacterSelectionUI.prefab`.
- Login screen: the four login failures and the two session notices move from the status line into the toast (FR-03, FR-04).
- Character Select: "Server full" and "Cannot reach server" move from the status panel into the toast; the panel keeps or restores its state line (FR-05).
- A "Server full" notice is shown once, in Character Select, not again on a later return to Login (FR-05, EC-05).
- Development builds: two new success toasts after the server-connection popup saves (FR-06; their wording is Q-01).
- Two palette tokens for the toast's accent: `CardPalette.ToastError` **(new)** and `CardPalette.ToastSuccess` **(new)**.
- Updating the T00005 PlayMode tests that read these failures from the status line (D-01).

### Not Included

- Toasts in the world scene (`Bootstrap.unity`) and the HUD — deferred to the tickets that own those screens (T00008 onward).
- Queueing or stacking several toasts — one toast at a time; a new one replaces the current one (D-04).
- Moving progress, instructions, typing hints, "No characters", "Showing N of M characters", or the popup's "Enter a valid host or IP address" into toasts — they describe the current state and stay inline (D-02).
- Rewording any existing message — the toast shows the strings `LoginMessages` and `GameClient` already define.
- Success toasts in a release build — the server-connection popup exists only in development builds (T00005 D-14).
- Sound or haptic feedback on a toast — deferred to T00012 (Audio & Sound System).
- Localization — the project has no localization system; all UI text is English (A-06).
- A modal popup for these failures — the ticket owner chose toasts (D-01).

---

## 5. User Flow

### Flow 1 — A login attempt fails (Player)

**Entry point:** the Login screen.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enters account and password, taps LOGIN | `LoginScreen` disables LOGIN and writes "Connecting..." to the status line | Progress shows inline; no toast |
| 2 | Waits | `LoginClient.LoginAsync` returns a failure status | The status line is cleared; an Error toast with the failure message (§8 Message Map) appears at the top |
| 3 | Taps the toast, or waits 3 s | The toast fades out | The form is usable; typing shows hints inline, as before |

**Failure paths:**

- Step 2, when the server rejects the credentials or the client version: the password field is also cleared (T00005 Flow 1, unchanged) → toast and an empty password field.
- Step 2, when the host cannot be reached: the account and password stay in the form (T00005 verify v1 #10, unchanged) → toast only.
- Step 2, when a second failure arrives while the first toast is visible: the toast's message is replaced and its 3 s restart → one toast, newest message (EC-02).

### Flow 2 — Arrive at Login after the session ended (Player)

**Entry point:** the Login scene, loaded by `NetworkSessionManager.HandleReturnToLogin`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | — (the session ended in Character Select or in the world) | `GameClient` raised `Notice` with "Connection lost" or "Session expired"; `NetworkSessionManager` holds it as `PendingNotice`; the Login scene loads | — |
| 2 | — | `LoginScreen.Start` shows `PendingNotice` as a Notice toast and clears it | Toast "Connection lost" or "Session expired"; the status line is empty; the account field is prefilled (T00005 D-11, unchanged) |

**Failure paths:**

- Step 2, when no notice is pending: no toast.
- Step 2, when the pending notice was "Server full" from an earlier server selection: Character Select already consumed it (FR-05) → no toast (EC-05).

### Flow 3 — Server selection or world entry fails (Player)

**Entry point:** Character Select, server list or roster.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps ENTER on a server | The status panel reads "Entering server..." | Progress inline |
| 2 | Waits | `GameClient.ConnectAsync` returns `ServerFull`, or any result other than `Ok` and `InvalidToken` | The server list returns with "Select a server"; an Error toast "Server full" or "Cannot reach server" appears |
| 3 | Taps READY on a character | The status panel reads "Entering world..." | Progress inline |
| 4 | Waits | `GameClient.EnterCharacterAsync` returns `false` | The status panel shows again the line it showed before "Entering world..."; an Error toast "Cannot reach server" appears |

**Failure paths:**

- Step 2, when the result is `InvalidToken`: the session ends and Flow 2 shows "Session expired" on Login (T00005 code-review v1 #4, unchanged).
- Any step, when the server list handed to the screen is empty: an Error toast "Cannot reach server"; the status panel is empty and no row is shown (EC-03).

### Flow 4 — Save a development server host (Developer / tester, development builds only)

**Entry point:** the gear button on the Login screen (T00005 FR-09).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Types `192.168.1.20` in SERVER CONNECTION, taps SAVE & CONNECT | T00005 FR-09 validation and persistence, unchanged; the popup closes | The server badge shows the host |
| 2 | — | A Success toast appears | "Server set to 192.168.1.20" (wording: Q-01) |
| 3 | Clears the field and taps SAVE & CONNECT | The override is removed (T00005 FR-09, unchanged) | A Success toast "Using the default server (127.0.0.1)", naming the host the session now uses (wording: Q-01) |

**Failure paths:**

- Step 1, when the host is invalid: "Enter a valid host or IP address" stays inline in the popup, which stays open → no toast (§4 Not Included).

---

## 6. Functional Requirements

### FR-01 — Toast component

- **Requirement ID:** FR-01
- **Description:** The system must show one message at a time in a toast that fades in, stays, fades out and closes on a tap.
- **Expected Behavior:**
  - **Show.** `ToastNotification.Show(string message, ToastKind kind)`, with `kind` one of `Error`, `Notice`, `Success`:
    - A message that is `null`, empty or whitespace is ignored.
    - Otherwise the toast activates its GameObject, moves itself to the last sibling position, and sets its label to `message` as plain text (rich text off). Its accent bar takes the kind's colour (§8).
    - It fades in over `fadeInSeconds` (authored 0.2), stays `visibleSeconds` (3.0), fades out over `fadeOutSeconds` (0.3), then deactivates its GameObject.
    - All timing uses unscaled time.
  - **Replace.** A `Show` while a toast is visible, fading in or fading out replaces the message and kind, sets the opacity to 1 at once, and restarts the visible period. There is no queue.
  - **Dismiss.** A tap on the toast, or `Hide()`, starts the fade-out.
  - **State.** `IsShowing` is `true` from `Show` until the GameObject deactivates; `Message` and `Kind` report the current toast.
- **Verified by:** AC-16, AC-17, AC-18, AC-19, AC-20, AC-21, AC-24, AC-28

### FR-02 — Authored placement

- **Requirement ID:** FR-02
- **Description:** The toast must be authored once and appear at the top of both screens.
- **Expected Behavior:**
  - **Prefab.** `Assets/Prefabs/UI/Common/ToastNotification.prefab` holds the toast (§8).
  - **Nesting.** `LoginScreen.prefab` and `CharacterSelectionUI.prefab` each nest exactly one instance of it, as their last child and authored inactive.
  - **Geometry.** The instance is anchored top-centre of the screen root (which fills the safe area): 760 × 126 canvas units (126 units = 48 dp), with its top edge 21 units (8 dp) below the safe area's top.
  - **Wiring.** `LoginScreen.toast` and `CharacterSelectScreen.toast` reference the instance.
  - **No runtime construction.** Nothing constructs or instantiates a toast at runtime (T00005 §14 UI architecture).
- **Verified by:** AC-22, AC-23

### FR-03 — Login failures as toasts

- **Requirement ID:** FR-03
- **Description:** The Login screen must show a failed login's message as a toast, not in its status line.
- **Expected Behavior:**
  - **Failures.** When `LoginScreen.SubmitAsync` receives `InvalidCredentials`, `VersionMismatch`, `Unreachable` or `SecureConnectionUnavailable`, it shows `outcome.Message` as an `Error` toast and sets the status line to `""`.
  - **Unchanged.** The password-clearing rule (rejections only), the LOGIN button state and the account field are as T00005 left them.
  - **Inline.** "Connecting..." stays inline while the request runs. Hints from `LoginClient.Validate` stay inline through `Refresh`. `InvalidInput` (a hint, which the screen's own validation prevents from reaching this branch) stays inline.
  - **Success.** No toast; the scene changes.
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06

### FR-04 — Session notices on Login

- **Requirement ID:** FR-04
- **Description:** The Login screen must show a pending session notice as a toast.
- **Expected Behavior:** When `NetworkSessionManager.PendingNotice` is not empty at `LoginScreen.Start`, the screen shows it as a `Notice` toast, sets `PendingNotice` to `""`, and leaves the status line `""`.
- **Verified by:** AC-07, AC-08

### FR-05 — Character Select failures as toasts

- **Requirement ID:** FR-05
- **Description:** Character Select must show server-selection and world-entry failures as toasts and keep its status panel on the current state.
- **Expected Behavior:**
  - **Server full.** `SelectServerAsync` receiving `ServerFull` shows the server list again (panel "Select a server") and an `Error` toast "Server full". It then sets `PendingNotice` to `""` when it equals "Server full", the notice `GameClient.ConnectAsync` raised for this same result.
  - **Other failures.** Any result other than `Ok`, `ServerFull` and `InvalidToken` shows the server list again and an `Error` toast "Cannot reach server".
  - **Empty list.** `ShowServers` with 0 entries shows an `Error` toast "Cannot reach server" and sets the panel to `""`.
  - **World entry fails.** `EnterAsync` receiving `false` restores the panel to the text it held before "Entering world..." and shows an `Error` toast "Cannot reach server".
  - **Inline.** "Select a server", "{realm} — select a character", "Showing {N} of {M} characters", "No characters", "Entering server..." and "Entering world..." stay in the panel and raise no toast.
- **Verified by:** AC-09, AC-10, AC-11, AC-12, AC-13, AC-27

### FR-06 — Development success confirmations

- **Requirement ID:** FR-06
- **Description:** In a development build, the Login screen must confirm a saved server host with a toast.
- **Expected Behavior:**
  - **Set.** When the server-connection popup (T00005 FR-09) saves a non-empty host, the screen shows a `Success` toast `"Server set to {host}"`.
  - **Cleared.** When the save cleared the override, it shows `"Using the default server ({host})"`.
  - **`{host}`** is `NetworkConfig.Host` after the save, the host the session now uses.
  - **Wording** is pending Q-01.
  - **Release builds** never show these toasts, because the popup does not exist there.
- **Verified by:** AC-14, AC-15

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | A toast never shows a password or session token, and renders plain text only, so a host typed into the development popup cannot inject markup; details in §13 | 0 occurrences of the submitted password in any toast; `richText` = `false` on the label |
| NFR-02 | Performance | No per-frame GC allocation while a toast fades or stays; no `Instantiate` per message. Database, caching and paging: N/A, because the feature has no data access | 0 B across 120 frames; 0 instantiations |
| NFR-03 | Scalability | Memory stays constant however many messages arrive | Exactly 1 `ToastNotification` per screen after 50 consecutive `Show` calls |
| NFR-04 | Maintainability | One prefab and one component serve both screens; existing message constants are reused, and the two new strings are constants in one class | Follows `PopupController` on `Common/Popup.prefab`; T00005 §14 UI architecture source guard green |
| NFR-05 | Reliability | A missing toast reference fails the tests rather than silently dropping messages for the player | `ScreenPrefabTests.EveryInspectorReference_IsWired` green for both screens and the toast prefab |
| NFR-06 | Accessibility | The label is readable over its surface, and the toast is a full-size touch target | White label on `LoginScrim` ≥ 4.5:1; toast ≥ 48 × 48 dp (126 units) |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile/`, assembly `UI.Screens` (`Assets/Scripts/UI/Screens/`), on the Login and Character Select screens; colour tokens in assembly `UI` (`Assets/Scripts/UI/CardPalette.cs`).
- **Pattern followed:** an authored, nested, inactive-by-default panel driven by a view component through `[SerializeField]` references (T00005 D-16, `mobile-game.md` §2.B) — reference: `Assets/Scripts/UI/Screens/PopupController.cs` on `Assets/Prefabs/UI/Common/Popup.prefab`. The fades follow `Assets/Scripts/UI/Screens/ScreenTransition.cs` (unscaled-time coroutine on a `CanvasGroup`).

| Component | Status | Path |
| --- | --- | --- |
| `ToastNotification`, `ToastKind` **(new)** | New | `Assets/Scripts/UI/Screens/ToastNotification.cs` |
| `ToastNotification.prefab` **(new)** | New | `Assets/Prefabs/UI/Common/ToastNotification.prefab` |
| `LoginScreen` | Extended | `Assets/Scripts/UI/Screens/LoginScreen.cs`; `Assets/Prefabs/UI/Login/LoginScreen.prefab` |
| `CharacterSelectScreen` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs`; `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` |
| `ServerConfigPopup` | Extended | `Assets/Scripts/UI/Screens/ServerConfigPopup.cs` |
| `CardPalette` | Extended | `Assets/Scripts/UI/CardPalette.cs` |
| `LoginMessages`, `LoginStatus` | Reused | `Assets/Scripts/Network/LoginClient.cs` |
| `GameClient.ServerFullMessage`, `ConnectionLostMessage`, `SessionExpiredMessage` | Reused | `Assets/Scripts/Network/GameClient.cs` |
| `NetworkSessionManager.PendingNotice`, `AssetHost` | Reused | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` |
| LoginScrim plate sprite | Reused | `Assets/UI/Screens/Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f.png` (the status panel's plate) |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ToastNotification` (prefab) | `Assets/Prefabs/UI/Common/ToastNotification.prefab` | New | Root `ToastNotification`: anchor and pivot (0.5, 1), position (0, −21), size 760 × 126, `CanvasGroup`, `Image` (the LoginScrim plate, Sliced), `Button` (transition None) and the `ToastNotification` component. Child `Accent`: flat-colour `Image`, 8 × 102, 12 units from the left edge, `raycastTarget` off. Child `Message`: `TextMeshProUGUI`, size 24, white, centred, at most 2 lines then ellipsis, `richText` off, `raycastTarget` off. Authored inactive |
| `ToastNotification` (component) | `Assets/Scripts/UI/Screens/ToastNotification.cs` | New | FR-01. `[SerializeField]`: `group` (`CanvasGroup`), `label` (`TMP_Text`), `accent` (`Image`), `dismissButton` (`Button`), `errorAccent` / `noticeAccent` / `successAccent` (`Color`), `fadeInSeconds` = 0.2, `visibleSeconds` = 3.0, `fadeOutSeconds` = 0.3. Public: `Show(string, ToastKind)`, `Hide()`, `IsShowing`, `Message`, `Kind`. `enum ToastKind { Error, Notice, Success }` |
| `LoginScreen` | `Assets/Scripts/UI/Screens/LoginScreen.cs` | Extended | + `[SerializeField] ToastNotification toast` and an `internal Toast` seam; FR-03, FR-04, FR-06 |
| `CharacterSelectScreen` | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Extended | + `[SerializeField] ToastNotification toast` and an `internal Toast` seam; FR-05 |
| `ServerConfigPopup` | `Assets/Scripts/UI/Screens/ServerConfigPopup.cs` | Extended | `Open(NetworkSessionManager?, Action<string, bool> hostChanged)`: the `bool` is `true` when the save cleared the override. + `public const string HostSetFormat = "Server set to {0}"` and `HostClearedFormat = "Using the default server ({0})"` (Q-01) |
| `CardPalette` | `Assets/Scripts/UI/CardPalette.cs` | Extended | + `ToastError = new(0.91f, 0.30f, 0.30f, 1f)`, `ToastSuccess = new(0.36f, 0.82f, 0.45f, 1f)`; the Notice accent is the existing `LoginGold` |

**Message Map**

| Message | Source | Today | After this ticket |
| --- | --- | --- | --- |
| "Invalid account or password" | `LoginMessages.InvalidCredentials` | Login status line | **Toast** (Error); status line `""` |
| "Client version not supported" | `LoginMessages.VersionMismatch` | Login status line | **Toast** (Error); status line `""` |
| "Cannot reach server" (login) | `LoginMessages.Unreachable` | Login status line | **Toast** (Error); status line `""` |
| "Secure connection unavailable" | `LoginMessages.SecureConnectionUnavailable` | Login status line | **Toast** (Error); status line `""` |
| "Connection lost" | `GameClient.ConnectionLostMessage` via `PendingNotice` | Login status line on arrival | **Toast** (Notice) |
| "Session expired" | `GameClient.SessionExpiredMessage` via `PendingNotice` | Login status line on arrival | **Toast** (Notice) |
| "Server full" | `GameClient.ServerFullMessage` | Character Select panel | **Toast** (Error); panel "Select a server" |
| "Cannot reach server" (server select, empty list, world entry) | `LoginMessages.Unreachable` | Character Select panel | **Toast** (Error); panel "Select a server" / `""` / its previous line |
| "Server set to {host}" | `ServerConfigPopup.HostSetFormat` **(new)** | — | **Toast** (Success), development builds |
| "Using the default server ({host})" | `ServerConfigPopup.HostClearedFormat` **(new)** | — | **Toast** (Success), development builds |
| "Connecting...", "Entering server...", "Entering world..." | the screens | inline | **Inline**, unchanged |
| "Select a server", "{realm} — select a character", "Showing {N} of {M} characters", "No characters" | `CharacterSelectScreen` | inline | **Inline**, unchanged |
| `LoginClient.Validate` hints; "Enter a valid host or IP address" | `LoginClient`, `NetworkConfig` | inline | **Inline**, unchanged |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Toast | `ToastNotification` (local) | `IsShowing: bool`, `Message: string`, `Kind: ToastKind`, phase `Hidden / FadingIn / Visible / FadingOut` | `Show`, `Hide`, a tap, the timer |
| `PendingNotice` | `NetworkSessionManager` (reused) | `string`, `""` = none | `GameClient.Notice`; cleared by `LoginScreen.Start` (FR-04), and by `CharacterSelectScreen` for "Server full" (FR-05) |
| Line before "Entering world..." | `CharacterSelectScreen` (private) | `string` | Set when `EnterAsync` starts; restored when it fails |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Tap LOGIN | `LoginClient.LoginAsync` (T00005 FR-05; TCP login server) | "Connecting..." inline, LOGIN disabled | Scene changes to Character Select; no toast | Error toast with `outcome.Message`; status line `""` |
| Tap ENTER on a server | `GameClient.ConnectAsync` | "Entering server..." inline | Roster shown; no toast | Error toast "Server full" or "Cannot reach server"; server list with "Select a server" |
| Tap READY | `GameClient.EnterCharacterAsync` | "Entering world..." inline | `Bootstrap` scene loads; no toast | Error toast "Cannot reach server"; previous panel line restored |
| Login scene starts | none (`PendingNotice`) | — | — | Notice toast with the pending notice |
| Tap SAVE & CONNECT (development build) | none (`PlayerPrefs`, T00005 FR-09) | — | Success toast (FR-06) | Inline "Enter a valid host or IP address", unchanged |

### Backend

**Endpoints**

None. The feature is client-side presentation; no packet, opcode or client API (`LoginClient`, `GameClient`) changes.

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no backend class | — | — | — |

**Request / response contract** — N/A: no endpoint.

**Processing logic**

1. N/A — no server-side processing; the client logic is in §6 and §8 Frontend.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| N/A — no data stored | — | — |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| N/A | — | — | — | — | — |

**Relationships:** N/A — no tables.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A | — | — |

**Data backfill / seed:** N/A — no data. `PlayerPrefs` is touched only by T00005 FR-09, unchanged.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| None | — | — | — | — | — |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-03, NFR-01 | The Login screen mounted; the fake server rejects credentials; account `acct`, password `wrong` | `SubmitAsync` completes | `toast.IsShowing` = `true`, `Message` = "Invalid account or password", `Kind` = `Error`; the status line = `""`; the password field = `""`; `Message` does not contain `wrong` |
| AC-02 | FR-03 | The fake server rejects the protocol version | `SubmitAsync` completes | Toast `Message` = "Client version not supported", `Kind` = `Error`; status line `""`; password field `""` |
| AC-03 | FR-03 | The login port accepts no connection; account `acct`, password `pw` | `SubmitAsync` completes | Toast "Cannot reach server" (`Error`); status line `""`; account field `acct`; password field `pw` |
| AC-04 | FR-03 | `NetworkConfig.Host` = `192.0.2.50` (neither loopback nor RFC 1918) with `PassThroughCipher` | `SubmitAsync` completes | Toast "Secure connection unavailable" (`Error`); status line `""` |
| AC-05 | FR-03 | The fake server holds its login response | While `SubmitAsync` is pending | Status line = "Connecting..."; `toast.IsShowing` = `false` |
| AC-06 | FR-03 | The Login screen with both fields empty | `acct` is typed into the account field | Status line = "Enter your password"; `toast.IsShowing` = `false` |
| AC-07 | FR-04 | `PendingNotice` = "Connection lost" | The Login screen starts | Toast "Connection lost", `Kind` = `Notice`; `PendingNotice` = `""`; status line `""` |
| AC-08 | FR-04 | A completed login; the fake server rejects the token at server select | ENTER on a server, then the Login screen starts | The Login toast shows "Session expired", `Kind` = `Notice` |
| AC-09 | FR-05 | The game server reports full | `SelectServerAsync` completes | Toast "Server full" (`Error`); status panel "Select a server"; 1 server row; `PendingNotice` = `""` |
| AC-10 | FR-05 | The game port accepts no connection | `SelectServerAsync` completes | Toast "Cannot reach server" (`Error`); status panel "Select a server" |
| AC-11 | FR-05 | — | `ShowServers` is called with 0 entries | Toast "Cannot reach server" (`Error`); status panel `""`; 0 rows |
| AC-12 | FR-05 | The roster for server "Core" is shown (panel "Core — select a character"); the fake server refuses character enter | READY → `EnterAsync` completes | Toast "Cannot reach server" (`Error`); status panel "Core — select a character" |
| AC-13 | FR-05 | — | `ShowServers` with 1 server; `ShowCharacters` with 4 characters; `ShowCharacters` with 0 | The panel reads "Select a server", then "Showing 3 of 4 characters", then "No characters"; `toast.IsShowing` = `false` after each |
| AC-14 | FR-06 | A development build (the Editor) with the server popup open | `192.168.1.20` is saved | Toast "Server set to 192.168.1.20", `Kind` = `Success` |
| AC-15 | FR-06 | An override saved; the `NetworkConfig` asset host `127.0.0.1` | An empty host is saved | Toast "Using the default server (127.0.0.1)", `Kind` = `Success` |
| AC-16 | FR-01 | The prefab's authored timings; `Time.timeScale` = 0 | `Show("A", Error)` | `IsShowing` = `true` 3.0 s (unscaled) later; GameObject inactive and `IsShowing` = `false` 3.6 s later |
| AC-17 | FR-01, NFR-03 | A visible toast "A" | `Show("B", Notice)` 1.0 s later, then 50 more `Show` calls | `Message` = the last message; exactly 1 `ToastNotification` under the screen; `IsShowing` = `true` 2.9 s after the last `Show` |
| AC-18 | FR-01 | `Show("A", Error)` at t = 0 | `Show("A", Error)` again at t = 2.0 s | `IsShowing` = `true` at t = 4.9 s; GameObject inactive at t = 5.4 s |
| AC-19 | FR-01 | A visible toast | Its button is clicked | GameObject inactive within 0.3 s + 1 frame |
| AC-20 | FR-01 | A hidden toast | `Show("")`, `Show("   ")`, `Show(null)` | `IsShowing` = `false`; GameObject inactive |
| AC-21 | FR-01 | — | `Show("x", Error)`, `Show("x", Notice)`, `Show("x", Success)` | The accent colour = `CardPalette.ToastError`, `CardPalette.LoginGold`, `CardPalette.ToastSuccess` respectively, three distinct values |
| AC-22 | FR-02, NFR-06 | Each screen mounted on `ScreenCanvas`; a toast shown | Its rect is measured in canvas units | Inside the safe area; top edge 21 ± 1 units below the safe area's top; 760 × 126; ≥ 48 × 48 dp; no overlap with any other active `Selectable` in the Login, server-list and roster states |
| AC-23 | FR-02, NFR-02, NFR-04, NFR-05 | The project's assets | They are inspected | `ToastNotification.prefab` exists, every reference wired; `LoginScreen.prefab` and `CharacterSelectionUI.prefab` each nest exactly 1 instance of it, as last child, authored inactive; both `toast` references wired; `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` green |
| AC-24 | FR-01, NFR-01 | — | `Show("<color=red>x</color>", Error)` | The label's `richText` = `false`, and its text equals the literal string |
| AC-25 | NFR-02 | A toast shown | 120 frames run across fade-in, visible and fade-out | The toast's per-frame update satisfies `Is.Not.AllocatingGCMemory()` |
| AC-26 | NFR-06 | — | — | The label colour is white; `CardPalette.ContrastWithLabel(CardPalette.LoginScrim)` ≥ 4.5 |
| AC-27 | FR-05 | "Server full" shown in Character Select | `HandleReturnToLogin` with no new notice, then the Login screen starts | `toast.IsShowing` = `false` on Login |
| AC-28 | FR-01 | The Login screen with the server popup open | `Show("x", Notice)` | The toast's sibling index is greater than the popup's |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | `Show` with `null`, `""` or whitespace | Ignored; no toast appears | AC-20 |
| EC-02 | Unexpected behavior | A new message while a toast is visible or fading; or the same message again | Replaced in place, opacity 1, visible period restarted; one toast, no flicker | AC-17, AC-18 |
| EC-03 | Empty data | The server list handed to Character Select is empty | Toast "Cannot reach server"; panel `""`; no rows | AC-11 |
| EC-04 | Permission | Credentials rejected; a token rejected at server select | Error toast "Invalid account or password" with the password cleared; Notice toast "Session expired" on Login | AC-01, AC-08 |
| EC-05 | Unexpected behavior | "Server full" left in `PendingNotice` by `GameClient.ConnectAsync` | Consumed in Character Select; never shown a second time on Login | AC-09, AC-27 |
| EC-06 | Failure | Repeated taps on LOGIN after failures | One request at a time (T00005 code-review v1 #2); each completed failure replaces the toast | AC-17 |
| EC-07 | Unexpected behavior | `Time.timeScale` = 0 | The toast still dismisses on time (unscaled) | AC-16 |
| EC-08 | Invalid input | A host containing markup reaches a success toast | Rendered as literal text | AC-24 |
| EC-09 | Failure | The scene changes while a toast is visible | The toast is destroyed with its scene; only `PendingNotice` crosses scenes | AC-07, AC-23 |
| EC-10 | Unexpected behavior | A toast shown while the server popup is open | The toast draws above the popup | AC-28 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `ScreenPrefabTests` (EditMode) | The toast prefab exists and is wired; 1 nested instance per screen, last child, inactive; `toast` references wired; the source guard | AC-23 |
| `CardPaletteContrastTests` (EditMode) | `LoginScrim` stays in `LabelBearingSurfaces` at ≥ 4.5:1; `ToastError` and `ToastSuccess` differ from each other and from `LoginGold` | AC-21, AC-26 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `ToastNotificationTests` (PlayMode) **(new)** | `ScreenPrefabs.Mount` on the Login and Character Select prefabs | Timings with `timeScale` 0; replace and repeat; tap dismiss; empty messages; kind colours; plain text; placement and touch size; sibling order over the popup; zero GC per frame | AC-16 – AC-22, AC-24, AC-25, AC-28 |
| `LoginFlowTests` (PlayMode) | `FakeShaiyaServer` (`NetFixture`) | Failures appear in the toast and not in the status line; progress and hints stay inline | AC-01 – AC-06 |
| `SessionManagerWiringTests` (PlayMode) | `NetworkSessionManager` with a stubbed `LoadScene` | Pending notices become Login toasts once; "Server full" is consumed | AC-07, AC-08, AC-27 |
| `CharacterSelectToastTests` (PlayMode) **(new)** | `FakeShaiyaServer`; `CharacterSelectionUI.prefab` mounted | Server full, unreachable, empty list, world-entry failure, state lines inline | AC-09 – AC-13 |
| `HostModalTests` (PlayMode) | A development build (the Editor) | Success toasts after save and after clear | AC-14, AC-15 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode, Login scene, Editor demo server running | Enter a wrong password, tap LOGIN; tap the toast | A toast at the top fades in, reads "Invalid account or password", closes on the tap | AC-01, AC-19 |
| MT-02 | Editor Play Mode, Character Select roster shown | Make a toast appear (refuse character enter) | The toast is readable over the logo and does not cover any button | AC-12, AC-22, AC-26 |
| MT-03 | A phone with a notch or punch hole | Trigger any toast in landscape orientation, both rotations | The toast sits below the cutout, inside the safe area | AC-22 |

**Test command:** `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then the same with `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- No change. The toast shows the outcome of T00005's login (FR-05); it adds no authentication step and holds no credential.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Player (any build) | Sees failure and notice toasts (FR-03 – FR-05) | N/A — nothing to deny |
| Developer / tester (development build) | Also sees the success toasts after the server popup saves (FR-06) | N/A |
| Player (release build) | — | No success toast can appear: the server popup is compiled out (T00005 D-14) |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `message` (`ToastNotification.Show`) | Not `null`, not empty, not whitespace | Ignored silently; no toast (EC-01) |
| `{host}` in FR-06 | Already validated by `NetworkConfig.ValidateHostOverride` before the save (T00005 §13); rendered as plain text | No toast when validation fails; the popup's inline message, unchanged |

### Data Protection

- **Sensitive fields:** the password and the session token. Neither is ever passed to `Show`: every toast is one of the fixed strings in §8 Message Map or the non-secret host (T00005 FR-09).
- **Exposure rules:** a toast's text is not logged; no toast includes the account name.
- **Write protection:** N/A — the toast writes nothing.

### API Security

- **Object access (IDOR):** N/A — no request carries a record ID.
- **Mass assignment:** N/A — no endpoint.
- **Rate limits:** N/A — no endpoint. One login request is in flight at a time (T00005 code-review v1 #2), unchanged.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §2.B (Prefab-First, 48 dp touch targets, 8 dp margins); T00005 spec §14 **UI architecture** (D-16): the toast is authored and nested; no screen script constructs UI; `conditional/code-quality.md`; `conditional/testing.md`.
- **Do not change:**
  - `Assets/Scripts/Network/**`: the message constants are reused as they are, and `GameClient` keeps raising `Notice` for "Server full" (D-08).
  - T00005 FR-09 validation and persistence in `ServerConfigPopup.Save`: only the callback gains a flag.
  - `Assets/Scripts/UI/Cards/**` and `Hud/**` (T00003); `Assets/Scripts/Input/**` and `Core/**` (T00002); `Assets/Scripts/Data/**` (T00001).
  - The 17 baked sprites in `Assets/UI/Screens/`: one is reused, none is edited.
  - Every prefab other than `LoginScreen.prefab` and `CharacterSelectionUI.prefab`, which only gain the nested toast.
  - `.agents/specs/shaiya-mobile/ROADMAP.md`.
- **Known pitfalls:**
  - **Coroutines.** They need an active GameObject: activate the toast before starting its coroutine, and remember that deactivating it (`Hide` completing, a scene change) stops it.
  - **Rich text.** `TextMeshProUGUI.richText` defaults to `true`; the label must author it `false` (AC-24).
  - **Pre-existing test failures.** `ScreenTouchTargetTests.LoginScreen_EveryControlMeetsTheTouchMinimum` already fails on six pre-existing controls (T00005 `refactor.md` §5), so the toast's touch and overlap checks live in `ToastNotificationTests`, where they can pass on their own.
  - **Order in Server full.** `SelectServerAsync` calls `ShowServers` before writing its failure; the toast must be raised after `ShowServers`, and the "Server full" pending notice is already set by then (`GameClient.ConnectAsync` raises `Notice` before returning).
  - **Authoring.** `/webkit-implement` cannot use the Editor interactively, so the toast prefab and its two nestings are authored with a one-shot batch-mode editor script that is deleted after it runs. T00005 D-16 forbids keeping a generator in the tree.
- **Cross-ticket effects:** T00005's PlayMode tests that read failures from the status line (`LoginFlowTests`, `SessionManagerWiringTests`) move to the toast (D-01). T00005's acceptance criteria ("The UI shows …") stay satisfied, and T00005's spec is unchanged.
- **Config / environment:** None. No setting, define or package is added.
- **Deployment / rollback:** Ships with the client build. Rollback is a `git revert` of the T00015 merge; failures return to the status lines.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00005's editor-first refactor (`T00005/refactor.md` v1: the prefabs, `PopupController`, `ServerConfigPopup`, the `ScreenPrefabs` test helper) is committed before implementation starts, and the T00015 branch starts from it | No `LoginScreen.prefab`, `CharacterSelectionUI.prefab` or `ServerConfigPopup` exists to extend; every Frontend task stops | Unconfirmed — the refactor is uncommitted on branch `T00005` (2026-11-04); plan §9 step 1 |
| A-02 | Timings: 0.2 s fade-in, 3.0 s visible, 0.3 s fade-out | The values change in the prefab; no code changes | Unconfirmed |
| A-03 | Placement top-centre, 760 × 126 units, 21 units below the safe area's top | The prefab is edited; no code changes | Unconfirmed |
| A-04 | A tap dismisses the toast; there is no swipe gesture | A swipe would be a new requirement | Unconfirmed |
| A-05 | A toast plays no sound and no haptic | T00012 adds them | Unconfirmed |
| A-06 | All UI text is English (no localization system in `Packages/manifest.json` or `Assets/Scripts`) | The strings move into a localization table later | Verified 2026-11-04 by search |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Failures and session notices are **moved** into the toast: the inline line is cleared (Login) or keeps its state line (Character Select) | Showing them in both the toast and the inline line; a modal popup | Ticket owner decision, 2026-11-04. With both channels the same message is on screen twice, and the inline line no longer describes the current state. A popup forces a tap for a recoverable failure |
| D-02 | Toasted: the four login failures, the two Character Select failures, the two session notices, and two development-build confirmations. Inline: progress, instructions, typing hints, "No characters", "Showing N of M characters", popup validation | Toasting every message | Ticket owner decision, 2026-11-04, for the toasted groups. The inline groups describe a state that lasts, while a toast describes an event; a 3 s toast would leave the player without the instruction once it fades |
| D-03 | One authored toast instance nested in each screen prefab | A global toast manager in `DontDestroyOnLoad`; an `Instantiate` per message | T00005 D-16 forbids runtime-built UI. Notices already cross scenes through `PendingNotice`, so a persistent object would be a second channel for the same thing. Nesting keeps the prefab-mounted tests complete |
| D-04 | A new message replaces the current toast; no queue | A queue; stacked toasts | Failures arrive one per user action (one request in flight at a time). A queued older failure would describe a state the screen has already left |
| D-05 | The label renders plain text | Rich text on | FR-06 puts a string typed into a text field on screen; markup in it must not render (NFR-01) |
| D-06 | All timing uses unscaled time | Scaled time | Matches `ScreenTransition`. A `timeScale` change elsewhere must not freeze a toast on screen |
| D-07 | The kind is shown by the accent bar's colour (`ToastError`, `LoginGold`, `ToastSuccess`), with the message text stating the outcome | Per-kind icons; a per-kind plate | No icon art exists for the kinds. Colour is not the only cue, because the text itself says what happened. One plate keeps the label's tested contrast (AC-26) |
| D-08 | Character Select consumes the "Server full" pending notice | Stopping `GameClient` from raising `Notice` for `ServerFull`; making Login skip "Server full" | `GameClient.ConnectAsync` raises it (`Assets/Scripts/Network/GameClient.cs:92`), and `NetworkSessionManager` keeps it until the next Login start, which would toast it a second time. `Network/` is out of scope, and filtering one string on Login puts the rule in the wrong screen |
| D-09 | The success formats are constants on `ServerConfigPopup`; its callback gains `bool overrideCleared` | Comparing the new host with `AssetHost` to infer "cleared" | Saving the default host explicitly would be misreported as a clear. The popup knows which case it handled |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | Approve the two new success messages: "Server set to {host}" and "Using the default server ({host})" — or give the wording to use | Ticket owner | FR-06, AC-14, AC-15 (plan TASK-06) |

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-04 | Initial | Created specification | — | All |
