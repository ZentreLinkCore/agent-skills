# Feature Specification — Mobile App Feature Parity with Web Mobile View

<!--
TEMPLATE: feature-specification (used by /webkit-specify)
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | queuemic |
| Ticket Number | T00003 |
| Feature Name | Mobile App Feature Parity with Web Mobile View |
| Created Date | 2026-10-17 |
| Specification Version | 1.0 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** A comprehensive UI and UX alignment of the React Native Expo mobile application (`mobapp/`) to achieve full feature and behavioral parity with the ReactJS web application's mobile viewport (`webapp/`).
- **Problem it solves:** The mobile app currently lags behind the web mobile experience: guests cannot toggle to a lightweight live progress view, cannot access the room QR code to invite nearby friends, lack real-time connection status notifications, and encounter a cluttered Home screen with nested duplicate buttons.
- **Why this feature exists:** Party participants using iOS or Android devices should experience the exact same sleek, responsive, and seamless karaoke experience as web guests, without missing key party interaction utilities or suffering unnecessary battery/data drain from mandatory continuous video decoding.

---

## 2. Objective

### Main Goals

1. Align the mobile `HomeScreen` visual hierarchy and structure with the web mobile view (Outfit typography, centered singer profile badge, paired primary/secondary action buttons, 3 party pillars, and scrollable feature highlights).
2. Introduce the Dual-View playback switcher ("Video Stage" vs "Live Progress") in `GuestRoomScreen`, reusing the orphaned `GuestPlaybackBar` component.
3. Add a real-time `ConnectionBanner` matching `WebConnectionBanner` across `GuestRoomScreen` and `HostPlayerScreen` to provide immediate offline/reconnecting feedback.
4. Add Header Bar utilities across rooms: TV icon badge, tap-to-copy room code with visual feedback, and guest `📱 QR` modal trigger button.
5. Upgrade `CreateRoomScreen` with an active room collision pre-check banner ("Re-enter" or "End Room") and an 8-color avatar palette picker matching web.
6. Upgrade `JoinRoomScreen` with avatar color palette selection and support for route parameter / deep-link code auto-fill.
7. Enhance `QRCodeModal` to encode the full web join URL and provide a direct invite link copy action.

### Expected Outcome

Mobile app users on iOS and Android have visual and functional parity with the web mobile view. Guests can switch between low-overhead audio/progress sync and full video stage mode, view and share the room QR code, copy room codes with one tap, see WebSocket connection state, and enjoy a consistent cyber-glass aesthetic without altering any backend API endpoints.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Home screen visual alignment | 100% parity with web mobile layout | Manual verification & component render check |
| SC-02 | Guest view mode toggle | Switch between Video Stage and Live Progress without unmounting video | Instant switch (< 100ms) with zero video re-buffering |
| SC-03 | Guest QR Code accessibility | Guests can open and display the room QR code from the header | QR modal displays with valid room join link |
| SC-04 | Offline connection feedback | Connection banner appears immediately when WebSocket disconnects | Connection state toggle test via `useRoomStore` |
| SC-05 | Room code clipboard copy | Tapping room code copies 6-char string to clipboard with feedback | Tap interaction & visual checkmark display |
| SC-06 | TypeScript type safety | Zero compilation errors across modified mobile files | `npm run typecheck` (`tsc --noEmit`) passes with 0 errors |

---

## 3. Background and Motivation

- **Current limitation:** In `mobapp/src/screens/GuestRoomScreen.tsx`, guests are permanently locked to `HostVideoPlayer`. If a guest wants to keep their phone on the table just watching turn order and lyrics timing, video playback drains battery and cellular data. Additionally, guests cannot share the room QR code (`QRCodeModal` is restricted to `HostPlayerScreen`), cannot tap-to-copy the room code, and `CreateRoomScreen` lacks the active hosted room collision guard present in `webapp/src/pages/CreateRoomPage.tsx`.
- **Business or technical reason:** `T00002` established the gold standard for QueueMic's user experience in the ReactJS web client. Mobile users must have the same high-polish interactions.
- **Why this solution is needed:** The mobile app already possesses all underlying backend contracts and even has an orphaned `GuestPlaybackBar.tsx` ready to be wired up. Aligning the frontend UI layers completes cross-platform parity without requiring any backend modifications.

---

## 4. Scope

### Included

- **Home Screen (`mobapp/src/screens/HomeScreen.tsx`):** Headline "Sing Together. In Perfect Sync.", singer profile card, paired neon buttons ("👑 Host a Party Room" & "📱 Join as Singer"), 3 quick party pillars (Host TV, Phone Mic, Real-time), scroll hint, and 2nd-fold Party Features highlights (Collaborative Queue, Real-time Echo Sync, Instant QR Join).
- **Guest Room Screen (`mobapp/src/screens/GuestRoomScreen.tsx`):** View switcher tab bar ("Video Stage" vs "Live Progress"), mounting `GuestPlaybackBar` when in progress mode, mounting `ConnectionBanner`, and adding the `📱 QR` action button in the header.
- **Host Player Screen (`mobapp/src/screens/HostPlayerScreen.tsx`):** Mounting `ConnectionBanner` and supporting tap-to-copy room code.
- **Header Bar (`mobapp/src/components/common/HeaderBar.tsx`):** TV icon badge container, tap-to-copy room code with checkmark feedback, and flexible right actions row.
- **Create Room Screen (`mobapp/src/screens/CreateRoomScreen.tsx`):** Active hosted room check on mount with "Re-enter Active Room" / "End Room" banner, and 8-color avatar picker chips.
- **Join Room Screen (`mobapp/src/screens/JoinRoomScreen.tsx`):** 8-color avatar picker chips and `route.params.code` query auto-fill support.
- **QR Code Modal (`mobapp/src/components/room/QRCodeModal.tsx`):** Full web join URL encoding (`https://queuemic.com/join?code=...` or env URL) and "Copy Direct Invite Link" action.
- **New Reusable Components:** `ConnectionBanner.tsx` and `Toast.tsx` in `mobapp/src/components/common/`.

### Not Included

- Backend schema, migration, or route modifications (backend API is 100% reusable and complete).
- Rewriting native Android background playback service (`backgroundPlayback.ts`) or PiP module (`QueueMicPip`) — both remain preserved.
- Replacing the navigation library (React Navigation `@react-navigation/native-stack` remains standard).
- Web application modifications (`webapp/` is the reference implementation and must not be touched).

---

## 5. User Flow

### Flow 1 — Singer Enters Home & Selects Role

**Entry point:** App launch / `HomeScreen.tsx`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens mobile app | Loads cached nickname and avatar color; renders top brand header, Singer Profile badge, hero headline, and paired buttons | Singer profile badge displays current singer name or "Set your nickname" |
| 2 | Taps "+ Set" or "✏️ Change" | Opens `NicknameModal` | Can configure nickname and select avatar color |
| 3 | Taps "👑 Host a Party Room" | Validates nickname; if unset prompts `NicknameModal`, otherwise navigates to `CreateRoom` | Navigates to `CreateRoomScreen` |
| 4 | Taps "📱 Join as Singer" | Validates nickname; if unset prompts `NicknameModal`, otherwise navigates to `JoinRoom` | Navigates to `JoinRoomScreen` |
| 5 | Scrolls down Home screen | Reveals 3 Party Pillars and below-the-fold "Party Features" section | Smooth scrolling with feature information |

**Failure paths:**
- Inactive room detected on resume: Clears stale room and notifies user with alert.

---

### Flow 2 — Host Creates Room with Active Room Detection

**Entry point:** `CreateRoomScreen.tsx`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enters `CreateRoomScreen` | Checks if current client is already hosting an active room via `roomApi.getRoomDetails()` | If active, shows prominent "Active Room Detected" banner with "⚡️ Re-enter" and "✕ End Room" |
| 2 | Taps "Re-enter" | Navigates to existing room | Lands on `HostPlayerScreen` with active session |
| 3 | Taps "End Room" | Calls `roomApi.closeRoom()` and clears local state | Banner clears, allowing a fresh room creation |
| 4 | Selects avatar color chip | Updates selected color from the 8-color palette | Avatar badge reflects chosen color |
| 5 | Enters room name and taps Launch | Calls `roomApi.createRoom()`, stores auth token as `host` | Navigates to `HostPlayerScreen` |

---

### Flow 3 — Guest Joins Room and Toggles View Mode

**Entry point:** `JoinRoomScreen.tsx` → `GuestRoomScreen.tsx`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens Join Room via deep-link or manual code | Auto-populates 6-char room code; allows color chip selection | Form ready with valid code |
| 2 | Taps Join | Calls `roomApi.joinRoom()`, saves token as `guest` | Navigates to `GuestRoomScreen` |
| 3 | Observes default "Video Stage" | Shows edge-to-edge video player with outside controls | Video plays in sync with host |
| 4 | Taps "Live Progress" tab | Toggles view mode: hides video player container via layout styles without unmounting, displays `GuestPlaybackBar` | Shows live progress scrubber, on-stage singer, and animated equalizer |
| 5 | Taps `📱 QR` in header | Opens `QRCodeModal` | Shows room QR code with copy invite link action |
| 6 | Taps room code in header | Copies 6-char room code to device clipboard | Visual feedback "Copied!" checkmark |

---

## 6. Functional Requirements

### FR-01 — Modernized Home Screen Layout
- **Requirement ID:** FR-01
- **Description:** `HomeScreen` must present the web mobile view hierarchy: brand header ("QueueMic"), singer profile pill, hero headline ("Sing Together. In Perfect Sync."), direct vertical paired buttons ("👑 Host a Party Room" & "📱 Join as Singer"), 3 party pillars grid, and 2nd-fold Party Features cards.
- **Expected Behavior:** Replaces redundant nested GlassCards with direct neon action buttons. The active room quick-resume banner is retained above the hero when a room is active.
- **Verified by:** AC-01, AC-02

### FR-02 — Create Room Active Session Guard & Color Palette
- **Requirement ID:** FR-02
- **Description:** `CreateRoomScreen` must check on mount whether the user is already hosting an active room on the server. If active, displays a warning card with "Re-enter Active Room" and "End Room" buttons. Also provides an 8-color avatar picker palette (`AVATAR_COLORS`).
- **Expected Behavior:** Prevents accidental creation of orphaned host rooms; allows 1-tap re-entry or teardown.
- **Verified by:** AC-03, AC-04

### FR-03 — Join Room Color Picker & Parameter Auto-Fill
- **Requirement ID:** FR-03
- **Description:** `JoinRoomScreen` must display the 8-color avatar palette chips and auto-populate the 6-character room code if passed via route params (`route.params.code`).
- **Expected Behavior:** Instant joining when navigating from deep link or URL without retyping code.
- **Verified by:** AC-05, AC-06

### FR-04 — Guest Dual-View Switcher ("Video Stage" vs "Live Progress")
- **Requirement ID:** FR-04
- **Description:** `GuestRoomScreen` must feature a 2-tab segmented control ("Video Stage" vs "Live Progress") below the header.
- **Expected Behavior:** In "Video Stage" mode, renders `HostVideoPlayer` + outside controls. In "Live Progress" mode, renders `GuestPlaybackBar`. Switching tabs hides the player container with layout styling (`display: 'none'` or zero-height overflow hidden) without unmounting `HostVideoPlayer`, preserving YouTube bridge synchronization.
- **Verified by:** AC-07, AC-08

### FR-05 — Real-time Connection Health Banner
- **Requirement ID:** FR-05
- **Description:** A persistent `ConnectionBanner` must be mounted in `GuestRoomScreen` and `HostPlayerScreen`, listening to `useRoomStore((s) => s.isConnected)`.
- **Expected Behavior:** When disconnected or reconnecting, displays an amber banner: "⚠️ Offline — reconnecting…". Hides immediately when reconnected.
- **Verified by:** AC-09, AC-10

### FR-06 — Header Bar Room Code Copy & Guest QR Access
- **Requirement ID:** FR-06
- **Description:** `HeaderBar` must display a TV icon badge container and allow tapping the room code to copy it to the clipboard. In `GuestRoomScreen`, header must include a `📱 QR` action button opening `QRCodeModal`.
- **Expected Behavior:** Room code copied to clipboard; guest can display the room QR code modal at any time.
- **Verified by:** AC-11, AC-12

### FR-07 — Full Web Invite in QR Code Modal
- **Requirement ID:** FR-07
- **Description:** `QRCodeModal` must encode the full web join URL (`${WEB_URL}/join?code=${roomCode}`) in the vector QR code and provide a "Copy Direct Invite Link" button.
- **Expected Behavior:** Any phone camera scanning the QR code opens the web client join page directly with the room code pre-filled.
- **Verified by:** AC-13, AC-14

### FR-08 — Floating Toast Notification on Queueing
- **Requirement ID:** FR-08
- **Description:** A floating `Toast` component must display a temporary (3s) bottom banner confirming song additions (e.g. "Queued: Song Title for Singer").
- **Expected Behavior:** Smooth slide-up animation and auto-dismissal.
- **Verified by:** AC-15, AC-16

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Client bearer token passed in `Authorization` and `X-Session-Token` headers | Verified by API middleware |
| NFR-02 | Performance | Dual-view switching between Video Stage and Live Progress | < 100 ms UI switch; 0 ms bridge reload |
| NFR-03 | Scalability | Zero additional backend load; reuses existing WebSocket events | 0 new endpoints or migrations |
| NFR-04 | Maintainability | Follows Restyle theme tokens and existing component structure | Passes `npm run typecheck` and `expo lint` |
| NFR-05 | Reliability | Preserves YouTube WebView bridge on tab toggling without crash | Survives rapid 10x tab switching |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Frontend mobile UI layer (`mobapp/src/screens/` and `mobapp/src/components/`).
- **Pattern followed:** Restyle theme-driven components, Zustand state stores, and React Navigation native stack screens.
- **Reference implementation:** `webapp/src/pages/HomePage.tsx`, `webapp/src/pages/GuestRoomPage.tsx`, `webapp/src/components/common/WebConnectionBanner.tsx`.

| Component | Status | Path |
| --- | --- | --- |
| `HomeScreen` | Extended | `mobapp/src/screens/HomeScreen.tsx` |
| `GuestRoomScreen` | Extended | `mobapp/src/screens/GuestRoomScreen.tsx` |
| `HostPlayerScreen` | Extended | `mobapp/src/screens/HostPlayerScreen.tsx` |
| `CreateRoomScreen` | Extended | `mobapp/src/screens/CreateRoomScreen.tsx` |
| `JoinRoomScreen` | Extended | `mobapp/src/screens/JoinRoomScreen.tsx` |
| `HeaderBar` | Extended | `mobapp/src/components/common/HeaderBar.tsx` |
| `QRCodeModal` | Extended | `mobapp/src/components/room/QRCodeModal.tsx` |
| `GuestPlaybackBar` | Reused | `mobapp/src/components/player/GuestPlaybackBar.tsx` |
| `ConnectionBanner` | New | `mobapp/src/components/common/ConnectionBanner.tsx` |
| `Toast` | New | `mobapp/src/components/common/Toast.tsx` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `HomeScreen` | `mobapp/src/screens/HomeScreen.tsx` | Extended | Hero headline, paired action buttons, 3 party pillars, feature highlights |
| `GuestRoomScreen` | `mobapp/src/screens/GuestRoomScreen.tsx` | Extended | Dual-view switcher (Video Stage vs Live Progress), QR modal trigger, connection banner |
| `HostPlayerScreen` | `mobapp/src/screens/HostPlayerScreen.tsx` | Extended | Connection banner, tap-to-copy room code in header |
| `CreateRoomScreen` | `mobapp/src/screens/CreateRoomScreen.tsx` | Extended | Active room check banner, 8-color avatar picker palette |
| `JoinRoomScreen` | `mobapp/src/screens/JoinRoomScreen.tsx` | Extended | Color palette chips, deep-link code parameter auto-fill |
| `HeaderBar` | `mobapp/src/components/common/HeaderBar.tsx` | Extended | TV icon badge container, tap-to-copy code action with checkmark |
| `QRCodeModal` | `mobapp/src/components/room/QRCodeModal.tsx` | Extended | Encodes full web URL, copy direct invite link button |
| `ConnectionBanner` | `mobapp/src/components/common/ConnectionBanner.tsx` | New | Real-time WebSocket disconnection banner |
| `Toast` | `mobapp/src/components/common/Toast.tsx` | New | Bottom pinned queue confirmation notification |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `viewMode` | `GuestRoomScreen.tsx` | `'video' \| 'progress'` | Guest taps view switcher tab |
| `copiedCode` | `HeaderBar.tsx` | `boolean` | User taps room code pill (auto-resets after 2s) |
| `activeHostedRoom` | `CreateRoomScreen.tsx` | `Room \| null` | Mounted API check detects active hosted session |
| `selectedColor` | `CreateRoomScreen.tsx` / `JoinRoomScreen.tsx` | `string` | User taps an avatar color chip |
| `toastMessage` | `GuestRoomScreen.tsx` / `HostPlayerScreen.tsx` | `string \| null` | Song queued event or action confirmation |

### Backend (100% Reused)

All endpoints, classes, queries, actions, tables, and WebSocket channels remain 100% unchanged.

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | User opens `HomeScreen` | Screen renders | Displays hero headline "Sing Together. In Perfect Sync.", singer profile pill, and paired neon buttons ("👑 Host a Party Room" & "📱 Join as Singer") |
| AC-02 | FR-01 | User scrolls `HomeScreen` | User scrolls below the fold | Displays 3 Party Pillars (Host TV, Phone Mic, Real-time) and Party Features grid (Collaborative Queue, Real-time Echo Sync, Instant QR Join) |
| AC-03 | FR-02 | Device is currently hosting an active room on the server | User navigates to `CreateRoomScreen` | Renders "Active Room Detected" banner with room name, code, and "⚡️ Re-enter" and "✕ End Room" buttons |
| AC-04 | FR-02 | User is on `CreateRoomScreen` | Taps one of the 8 avatar color chips | Selected color updates in state and avatar preview ring reflects selection |
| AC-05 | FR-03 | User navigates to `JoinRoomScreen` with `route.params.code = 'XYZ789'` | Screen mounts | Room code input is automatically populated with `'XYZ789'` |
| AC-06 | FR-03 | User is on `JoinRoomScreen` | Taps a color chip | Selected avatar color updates in state and is saved on successful room join |
| AC-07 | FR-04 | Guest is in `GuestRoomScreen` | Observes view switcher tab bar | Tabs for "Video Stage" and "Live Progress" are visible below the header |
| AC-08 | FR-04 | Guest taps "Live Progress" tab | Tab changes | Hides video player container without unmounting `HostVideoPlayer`, mounts `GuestPlaybackBar` with live scrubber and singer tag |
| AC-09 | FR-05 | Guest or Host is inside a party room | WebSocket connection drops (`isConnected = false`) | `ConnectionBanner` appears with text "Offline — reconnecting…" |
| AC-10 | FR-05 | WebSocket connection is re-established | `isConnected = true` | `ConnectionBanner` disappears immediately |
| AC-11 | FR-06 | User is viewing room header | Taps the room code | Code is copied to clipboard and text changes to checkmark with "Copied!" for 2 seconds |
| AC-12 | FR-06 | Guest is on `GuestRoomScreen` | Taps `📱 QR` in header | Opens `QRCodeModal` showing the room's scannable QR code |
| AC-13 | FR-07 | `QRCodeModal` is open | User inspects QR code data | QR code encodes full web URL `https://.../join?code=ABC123` |
| AC-14 | FR-07 | `QRCodeModal` is open | User taps "Copy Direct Invite Link" | Direct join URL copied to clipboard with confirmation toast |
| AC-15 | FR-08 | Song is queued from catalog search | Queue action succeeds | `Toast` notification slides up from bottom with "Queued: [Song Title]" |
| AC-16 | NFR-02 | Guest switches between Video Stage and Live Progress 10 times | Toggles tabs rapidly | Video playback continues without reloading or resetting player state |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Room code contains lowercase or spaces | Auto-trimmed and capitalized to 6 alphanumeric characters | AC-05 |
| EC-02 | Empty data | No song is currently playing in Live Progress mode | `GuestPlaybackBar` renders idle state ("Waiting for next song...") | AC-08 |
| EC-03 | Permission | Guest does not have playback control permission | `GuestPlaybackBar` controls are disabled/hidden, scrubber is read-only | AC-08 |
| EC-04 | Failure | Backend unreachable when checking active room on `CreateRoomScreen` | Gracefully clears active banner and allows standard creation | AC-03 |
| EC-05 | Unexpected behavior | Rapid toggling between Video Stage and Live Progress tabs | `HostVideoPlayer` layout remains stable via style toggle without bridge reload | AC-16 |
| EC-06 | Offline reconnect | WebSocket connection restored after background sleep | `ConnectionBanner` hides and state re-synchronizes with server | AC-10 |

---

## 12. Testing Strategy

### Unit / Component Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `HomeScreen.tsx` | Renders hero branding, singer profile badge, action buttons, party pillars | AC-01, AC-02 |
| `GuestRoomScreen.tsx` | Toggles between Video Stage and Live Progress modes; mounts `GuestPlaybackBar` | AC-07, AC-08, AC-16 |
| `ConnectionBanner.tsx` | Displays offline reconnecting banner when `isConnected = false` | AC-09, AC-10 |
| `QRCodeModal.tsx` | Generates full join URL and provides invite link copy action | AC-13, AC-14 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | App open on Home | Inspect Home screen layout | Hero text, paired buttons, 3 pillars, and features visible | AC-01, AC-02 |
| MT-02 | Host room active on server | Navigate to Create Room | Active room card appears with Re-enter / End Room buttons | AC-03 |
| MT-03 | Guest in room | Tap "Live Progress" tab | Video hides, `GuestPlaybackBar` appears with synchronized progress | AC-07, AC-08 |
| MT-04 | Guest in room | Tap `📱 QR` button in header | QR code modal opens with direct invite link copy button | AC-12, AC-13, AC-14 |
| MT-05 | In any room | Disconnect Wi-Fi / simulate network drop | `ConnectionBanner` displays "Offline — reconnecting…" | AC-09, AC-10 |
| MT-06 | In any room | Tap room code in header | Room code copied to clipboard with visual checkmark feedback | AC-11 |

**Test command:** `npm run typecheck` (`tsc --noEmit`)

---

## 13. Security Considerations

### Authentication
- Bearer session token and `X-Session-Token` injected via `mobapp/src/api/client.ts` interceptor.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Host | Playback control, room settings, song skip/next, host transfer, room close | N/A (Host privileges) |
| Guest | Queue songs, reorder own songs, view QR, view members, toggle view mode | 403 Forbidden if attempting host actions without permission |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `roomCode` | 6 alphanumeric characters `^[A-Za-z0-9]{6}$` | "Please enter a valid 6-character room code" |
| `nickname` | 1–30 characters, trimmed | "Please enter a nickname" |

---

## 14. Implementation Notes

- **Conventions to follow:** Restyle styling (`mobapp/src/theme/`), Expo SDK 57 guidelines (`mobapp/AGENTS.md`).
- **Do not change:** Backend API routes, models, queries, actions, migrations (`backend/`).
- **Known pitfalls:** Never unmount `HostVideoPlayer` when switching to Live Progress mode; keep it in the DOM with style-based hiding (`display: 'none'` or height 0 with `overflow: 'hidden'`) so `react-native-youtube-iframe` does not lose its state.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Web join URL base is derived from `EXPO_PUBLIC_WEB_URL` or fallback to `https://queuemic.com` | QR code link points to custom domain if configured | Verified in `webapp/src/components/room/WebQRCodeDisplay.tsx` |
| A-02 | React Native Clipboard fallback can use standard clipboard libraries or navigator clipboard | Safe fallback ensures tap-to-copy never throws unhandled errors | Confirmed in code scan |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Toggle video visibility with style hiding instead of unmounting component | Conditional unmounting `{viewMode === 'video' && <HostVideoPlayer />}` | Unmounting destroys YouTube WebView bridge and forces re-buffering |
| D-02 | Reuse pre-existing `GuestPlaybackBar.tsx` for Live Progress view | Writing a new progress bar component from scratch | `GuestPlaybackBar.tsx` is already built with all required props and styles |
| D-03 | Add TV icon container and tap-to-copy directly to `HeaderBar.tsx` | Creating separate headers for each screen | Centralizes header parity across `CreateRoom`, `JoinRoom`, `GuestRoom`, and `HostPlayer` |

### Open Questions

None. All architectural aspects, components, and contracts have been confirmed.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-17 | Initial | Created specification | Initial specification for mobile app parity with web mobile view | All |
