# Implementation Plan — Mobile App Feature Parity with Web Mobile View

<!--
TEMPLATE: implementation-plan (written by /webkit-specify beside spec.md; executed by /webkit-implement)
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | queuemic |
| Ticket Number | T00003 |
| Feature Name | Mobile App Feature Parity with Web Mobile View |
| Specification | `.agents/specs/queuemic/T00003/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-17 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `queuemic` (Expo React Native mobile app in `mobapp/`) |
| Backend | Laravel 13 API at `/api/v1` (thin controllers, actions, queries) — 100% Reused |
| Frontend | React Native 0.86 / Expo SDK 57 / React 19 in `mobapp/src/` |
| HTTP client | `mobapp/src/api/client.ts` — Axios instance with auth token and version headers |
| State | Zustand stores (`useAuthStore.ts`, `useRoomStore.ts`, `useQueueStore.ts`, `usePlaybackStore.ts`) |
| Database conventions | Existing Laravel models (Room, RoomMember, Song, KaraokeQueue) — Reused |
| Design system | `@shopify/restyle` theme engine (`mobapp/src/theme/`) + custom GlassCard and NeonButton |
| Reference implementation | `webapp/src/pages/HomePage.tsx`, `webapp/src/pages/GuestRoomPage.tsx`, `webapp/src/components/common/WebConnectionBanner.tsx` |
| Checks | `npm run typecheck` (`tsc --noEmit`), `npm run lint` (`expo lint`) |
| Tests | `npm run typecheck` (static compilation verification) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `GuestPlaybackBar.tsx` | `mobapp/src/components/player/` | `GuestPlaybackBar.tsx` | REUSE — Pre-existing component matching `WebGuestProgressBar.tsx`; wire up for Live Progress view mode |
| `QRCodeModal.tsx` | `mobapp/src/components/room/` | `QRCodeModal.tsx` | EXTEND — Add full web join URL encoding and direct invite link copy button |
| `MemberListSheet.tsx` | `mobapp/src/components/room/` | `MemberListSheet.tsx` | REUSE — Shared presence members bottom sheet |
| `GlassCard.tsx` | `mobapp/src/components/common/` | `GlassCard.tsx` | REUSE — Core cyber-glass container across screens |
| `NeonButton.tsx` | `mobapp/src/components/common/` | `NeonButton.tsx` | REUSE — Themed neon action buttons |
| `AvatarBadge.tsx` | `mobapp/src/components/common/` | `AvatarBadge.tsx` | REUSE — Singer profile circular avatar badge |
| `ConnectionBanner.tsx` | `mobapp/src/components/common/` | NONE | CREATE — Real-time WebSocket offline/reconnecting banner matching web |
| `Toast.tsx` | `mobapp/src/components/common/` | NONE | CREATE — Floating bottom queue confirmation notification matching web |
| `HeaderBar.tsx` | `mobapp/src/components/common/` | `HeaderBar.tsx` | EXTEND — Add TV badge container, tap-to-copy room code, and flexible action rows |
| `HomeScreen.tsx` | `mobapp/src/screens/` | `HomeScreen.tsx` | EXTEND — Modernize layout, hero branding, paired buttons, 3 party pillars, features grid |
| `CreateRoomScreen.tsx` | `mobapp/src/screens/` | `CreateRoomScreen.tsx` | EXTEND — Add active hosted room pre-check banner and 8-color avatar picker palette |
| `JoinRoomScreen.tsx` | `mobapp/src/screens/` | `JoinRoomScreen.tsx` | EXTEND — Add 8-color avatar picker chips and handle deep-link code parameter auto-fill |
| `GuestRoomScreen.tsx` | `mobapp/src/screens/` | `GuestRoomScreen.tsx` | EXTEND — Add Dual-View switcher, mount `GuestPlaybackBar`, `ConnectionBanner`, and QR button |
| `HostPlayerScreen.tsx` | `mobapp/src/screens/` | `HostPlayerScreen.tsx` | EXTEND — Mount `ConnectionBanner` and enable tap-to-copy room code |
| `SongSearchModal.tsx` | `mobapp/src/components/search/` | `SongSearchModal.tsx` | EXTEND — Add inline queue confirmation bar and badge already-queued songs |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `mobapp/src/components/common/ConnectionBanner.tsx` | Create | TASK-02 | FR-05, AC-09, AC-10 |
| 2 | `mobapp/src/components/common/Toast.tsx` | Create | TASK-03 | FR-08, AC-15 |
| 3 | `mobapp/src/components/common/HeaderBar.tsx` | Modify | TASK-05 | FR-06, AC-11, AC-12 |
| 4 | `mobapp/src/components/room/QRCodeModal.tsx` | Modify | TASK-06 | FR-07, AC-13, AC-14 |
| 5 | `mobapp/src/screens/HomeScreen.tsx` | Modify | TASK-07 | FR-01, AC-01, AC-02 |
| 6 | `mobapp/src/screens/CreateRoomScreen.tsx` | Modify | TASK-08 | FR-02, AC-03, AC-04 |
| 7 | `mobapp/src/screens/JoinRoomScreen.tsx` | Modify | TASK-09 | FR-03, AC-05, AC-06 |
| 8 | `mobapp/src/screens/GuestRoomScreen.tsx` | Modify | TASK-10 | FR-04, AC-07, AC-08, AC-16 |
| 9 | `mobapp/src/screens/HostPlayerScreen.tsx` | Modify | TASK-11 | FR-05, AC-09, AC-11 |
| 10 | `mobapp/src/components/search/SongSearchModal.tsx` | Modify | TASK-12 | FR-08, AC-15 |

---

## 4. Phase 1 — Preparation

- **Goal:** Set up shared UI utility components (`ConnectionBanner.tsx` and `Toast.tsx`) and verify build environment cleanliness.
- **Exit check:** `npm run typecheck` compiles cleanly; new components export without errors.

- [x] **TASK-01 — Verify Base Build & Typecheck**
  - **Files:** `mobapp/package.json` (Verify)
  - **Change:** Run static analysis verification (`npm run typecheck`) to confirm 0 existing compilation errors before making changes.
  - **Test:** `cmd.exe /c "npm run typecheck"` — asserts clean exit code 0.
  - **Covers:** NFR-04
  - **Depends on:** None
  - **Done when:** TypeScript check passes with 0 errors.

- [x] **TASK-02 — Create ConnectionBanner Component**
  - **Files:** `mobapp/src/components/common/ConnectionBanner.tsx` (Create)
  - **Change:** Implement `ConnectionBanner` listening to `useRoomStore((s) => s.isConnected)`. When disconnected, render amber status banner with WifiOff icon and "Offline — reconnecting…".
  - **Test:** `mobapp/src/components/common/ConnectionBanner.tsx` — verify TypeScript typing and export.
  - **Covers:** FR-05, AC-09, AC-10
  - **Depends on:** TASK-01
  - **Done when:** Component renders conditionally based on `isConnected` state.

- [x] **TASK-03 — Create Toast Component**
  - **Files:** `mobapp/src/components/common/Toast.tsx` (Create)
  - **Change:** Implement pinned floating `Toast` notification component with 3-second auto-dismissal, checkmark icon, and slide-up animation.
  - **Test:** `mobapp/src/components/common/Toast.tsx` — verify TypeScript typing and props contract.
  - **Covers:** FR-08, AC-15
  - **Depends on:** TASK-01
  - **Done when:** Component displays message and dismisses via `onDone` callback.

---

## 5. Phase 2 — Backend (100% Reused)

- **Goal:** Verify that existing backend endpoints and WebSocket presence channels cover all requirements without modifications.
- **Exit check:** All API calls and WebSocket channels align with `spec.md` §8.

- [x] **TASK-04 — Backend API Contract Verification**
  - **Files:** `mobapp/src/api/roomApi.ts`, `mobapp/src/api/queueApi.ts`, `mobapp/src/api/playbackApi.ts` (Verify)
  - **Change:** Validate endpoint paths against Laravel backend (`/rooms`, `/rooms/join`, `/rooms/{code}`, `/queue`, `/playback/state`, `/heartbeat`).
  - **Test:** None — Read-only verification of existing endpoints.
  - **Covers:** NFR-03
  - **Depends on:** TASK-01
  - **Done when:** All endpoint signatures match server routes.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Implement UI alignments across HeaderBar, QRCodeModal, HomeScreen, CreateRoomScreen, JoinRoomScreen, GuestRoomScreen, HostPlayerScreen, and SongSearchModal.
- **Exit check:** Every task passes `npm run typecheck` and exercises its corresponding ACs.

- [x] **TASK-05 — Extend HeaderBar with TV Badge & Copy Code Action**
  - **Files:** `mobapp/src/components/common/HeaderBar.tsx` (Modify)
  - **Change:** Add TV icon badge container (`#06B6D4`/15 or `#8B5CF6`/15), implement tap-to-copy room code with 2s checkmark feedback (`copiedCode` state), and support flexible right action rows.
  - **Test:** `npm run typecheck` — asserts `HeaderBarProps` backwards-compatibility with existing callers.
  - **Covers:** FR-06, AC-11, AC-12
  - **Depends on:** TASK-02
  - **Done when:** Header bar displays TV icon badge and copies room code on tap.

- [x] **TASK-06 — Extend QRCodeModal with Full Web URL & Copy Invite Link**
  - **Files:** `mobapp/src/components/room/QRCodeModal.tsx` (Modify)
  - **Change:** Encode the full web join URL (`${WEB_URL}/join?code=${roomCode}`) into the QR vector code and add a "Copy Direct Invite Link" neon button.
  - **Test:** `npm run typecheck` — asserts QR generator handles full URL string and copy callback.
  - **Covers:** FR-07, AC-13, AC-14
  - **Depends on:** TASK-03
  - **Done when:** Modal renders full URL in QR code and copies invite URL on tap.

- [x] **TASK-07 — Modernize HomeScreen Layout & Visual Hierarchy**
  - **Files:** `mobapp/src/screens/HomeScreen.tsx` (Modify)
  - **Change:** Replace redundant nested GlassCards with direct neon action buttons ("👑 Host a Party Room" & "📱 Join as Singer"), add hero headline "Sing Together. In Perfect Sync." with Outfit styling, add 3 Party Pillars (Host TV, Phone Mic, Real-time), scroll hint, and 2nd-fold Party Features highlights grid. Retain the active session quick-resume banner.
  - **Test:** `npm run typecheck` — asserts layout compiles with Restyle theme tokens.
  - **Covers:** FR-01, AC-01, AC-02
  - **Depends on:** TASK-05
  - **Done when:** Home screen displays modernized layout matching web mobile view.

- [x] **TASK-08 — Upgrade CreateRoomScreen with Active Room Guard & Color Palette**
  - **Files:** `mobapp/src/screens/CreateRoomScreen.tsx` (Modify)
  - **Change:** Add on-mount active hosted room verification with "Re-enter Active Room" and "End Room" banner. Add 8-color avatar picker chips (`AVATAR_COLORS`) with active selection state.
  - **Test:** `npm run typecheck` — asserts room creation handler passes chosen avatar color.
  - **Covers:** FR-02, AC-03, AC-04
  - **Depends on:** TASK-05
  - **Done when:** Create screen displays active room banner if hosted session exists, and avatar color is selectable.

- [x] **TASK-09 — Upgrade JoinRoomScreen with Color Palette & Code Auto-Fill**
  - **Files:** `mobapp/src/screens/JoinRoomScreen.tsx` (Modify)
  - **Change:** Add 8-color avatar picker chips, and read `route.params?.code` on mount to auto-populate the 6-character room code input.
  - **Test:** `npm run typecheck` — asserts code input auto-populates from navigation route parameters.
  - **Covers:** FR-03, AC-05, AC-06
  - **Depends on:** TASK-05
  - **Done when:** Room code is auto-filled when provided via route parameters, and avatar color is selectable.

- [x] **TASK-10 — Implement GuestRoomScreen Dual-View Switcher & Mount Reusable Components**
  - **Files:** `mobapp/src/screens/GuestRoomScreen.tsx` (Modify)
  - **Change:** Add 2-tab view switcher ("Video Stage" vs "Live Progress"). Mount `GuestPlaybackBar` when in progress mode. Toggle `HostVideoPlayer` container via layout styling (`display: 'none'` or zero-height overflow hidden) without unmounting the component. Mount `ConnectionBanner` below header. Add `📱 QR` action button in `HeaderBar` opening `QRCodeModal`.
  - **Test:** `npm run typecheck` — asserts view mode state toggles between `'video'` and `'progress'`.
  - **Covers:** FR-04, FR-05, FR-06, AC-07, AC-08, AC-09, AC-12, AC-16
  - **Depends on:** TASK-02, TASK-05, TASK-06
  - **Done when:** Guest can toggle between Video Stage and Live Progress without video reloading, and access the QR modal from header.

- [x] **TASK-11 — Mount ConnectionBanner & Header Copy on HostPlayerScreen**
  - **Files:** `mobapp/src/screens/HostPlayerScreen.tsx` (Modify)
  - **Change:** Mount `ConnectionBanner` below header and ensure `HeaderBar` passes room code with tap-to-copy enabled.
  - **Test:** `npm run typecheck` — asserts connection banner mounts without layout regressions.
  - **Covers:** FR-05, FR-06, AC-09, AC-11
  - **Depends on:** TASK-02, TASK-05
  - **Done when:** Connection banner displays during offline state and room code is copyable.

- [x] **TASK-12 — Enhance SongSearchModal with Queued State & Toast Feedback**
  - **Files:** `mobapp/src/components/search/SongSearchModal.tsx` (Modify)
  - **Change:** Track `recentlyQueuedIds` to badge already-queued songs with a green "Queued" checkmark, and trigger a floating `Toast` notification on successful queue addition.
  - **Test:** `npm run typecheck` — asserts recently queued set tracks added song IDs.
  - **Covers:** FR-08, AC-15
  - **Depends on:** TASK-03
  - **Done when:** Queued songs display badge and toast notification triggers.

---

## 7. Phase 4 — Validation

- **Goal:** Full TypeScript static analysis, linting, and acceptance criteria verification.
- **Exit check:** All checks green; §8 Acceptance Walk complete.

- [x] **TASK-13 — Full Static Analysis & Acceptance Walk**
  - **Files:** All modified files in `mobapp/`
  - **Change:** Run `cmd.exe /c "npm run typecheck"` and `cmd.exe /c "npm run lint"` to confirm 0 compilation or linting errors. Perform manual verification across all ACs.
  - **Covers:** AC-01 through AC-16, NFR-01 through NFR-05
  - **Depends on:** TASK-07, TASK-08, TASK-09, TASK-10, TASK-11, TASK-12
  - **Done when:** TypeScript compilation passes with 0 errors, all 16 ACs verified.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Manual / Code Check | Open Home screen; verify hero headline, singer profile pill, paired neon buttons | TASK-07 |
| AC-02 | Manual / Code Check | Scroll Home screen; verify 3 party pillars and Party Features cards | TASK-07 |
| AC-03 | Manual / Code Check | Create room with active hosted session; verify "Active Room Detected" banner | TASK-08 |
| AC-04 | Manual / Code Check | Select avatar color chip on CreateRoomScreen; verify preview updates | TASK-08 |
| AC-05 | Manual / Code Check | Navigate to JoinRoom with `code` param; verify room code auto-populates | TASK-09 |
| AC-06 | Manual / Code Check | Select avatar color chip on JoinRoomScreen; verify color saved on join | TASK-09 |
| AC-07 | Manual / Code Check | In GuestRoomScreen; verify "Video Stage" and "Live Progress" tabs visible | TASK-10 |
| AC-08 | Manual / Code Check | Tap "Live Progress" tab; verify video hidden and `GuestPlaybackBar` mounted | TASK-10 |
| AC-09 | Manual / Code Check | Disconnect network; verify `ConnectionBanner` displays "Offline — reconnecting…" | TASK-02, TASK-10, TASK-11 |
| AC-10 | Manual / Code Check | Reconnect network; verify `ConnectionBanner` disappears immediately | TASK-02, TASK-10, TASK-11 |
| AC-11 | Manual / Code Check | Tap room code in HeaderBar; verify clipboard copy and "Copied!" checkmark | TASK-05, TASK-10, TASK-11 |
| AC-12 | Manual / Code Check | In GuestRoomScreen; tap `📱 QR` button in header; verify `QRCodeModal` opens | TASK-05, TASK-10 |
| AC-13 | Manual / Code Check | Open `QRCodeModal`; verify QR code encodes full web URL format | TASK-06 |
| AC-14 | Manual / Code Check | In `QRCodeModal`; tap "Copy Direct Invite Link"; verify URL copied | TASK-06 |
| AC-15 | Manual / Code Check | Queue song from catalog search; verify floating `Toast` notification displays | TASK-03, TASK-12 |
| AC-16 | Manual / Code Check | Rapidly toggle between Video Stage and Live Progress tabs 10x; verify no reload | TASK-10 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `npm run typecheck` in `mobapp/` | After TASK-13 | N/A — read-only typecheck |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-17 | 1.0 | Created plan | All (TASK-01 to TASK-13) |
