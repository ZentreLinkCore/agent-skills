# Webkit Code Review Report

<!--
TEMPLATE: code-review-report (used by /webkit-code-review)
Ticket: T00004 (kliq)
Feature: Realtime Delivery Foundation
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (kliq) |
| Branch | `T00004` (base `origin/main`, 27 files changed across backend and webapp) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-10-30 |
| Review Run | v1.1 — fix pass 2026-10-30 by /webkit-fix: Findings #1–#2 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-10-30): Findings #1–#2 fixed by /webkit-fix and confirmed by their own scenarios. The implementation of the realtime delivery foundation is robust, secure, and production-ready. Broadcasting events use strict post-commit transaction dispatching, Sanctum-backed private channel authorization strictly checks conversation membership with zero secret exposure, and the frontend handles deduplication, typing indicators, and reconnection cleanly. All findings have been closed.

---

## Changed Areas

- **Frontend:** `webapp/app/echo.ts`, `webapp/src/module/messaging/hooks/useConversationChannel.ts`, `webapp/src/module/messaging/components/ChatWindow.tsx`, `webapp/src/module/home/components/MessagesView.tsx`, `webapp/src/module/home/pages/HomePage.tsx`, `webapp/src/components/ui/attachmentUtils.ts`, `webapp/src/components/ui/AttachmentButton.tsx`, `webapp/src/components/ui/EmojiPicker.tsx`, `webapp/vite.config.ts`.
- **Backend:** `backend/app/Events/Messaging/MessageSent.php`, `backend/app/Http/Controllers/Messaging/BroadcastingConfigController.php`, `backend/bootstrap/app.php`, `backend/routes/channels.php`, `backend/routes/api.php`, `backend/config/broadcasting.php`, `backend/config/reverb.php`, `backend/app/Handlers/Messaging/SendMessageHandler.php`.
- **Database:** None (reused `conversations`, `conversation_members`, and `messages` tables from T00003).
- **Other:** `backend/.env.example`, `backend/tests/Feature/Messaging/*`, `backend/tests/Unit/Messaging/*`, `webapp/app/echo.test.ts`, `webapp/src/module/messaging/hooks/useConversationChannel.test.ts`, `webapp/src/module/home/components/MessagesView.realtime.test.tsx`, `webapp/src/module/messaging/components/ChatWindow.test.tsx`.

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Lifecycle — WebSocket connection not disconnected when user logs out
- **File:** [`webapp/src/module/auth/context/AuthContext.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/module/auth/context/AuthContext.tsx#L86)
- **Line:** 86
- **Issue:** When the user logs out via `useAuth().logout()`, local auth state and user information are cleared, but `closeEcho()` (exported by `app/echo.ts`) is not called. If the application does not trigger a full browser window refresh upon logout, the existing WebSocket connection established during the session remains connected to the Reverb server, and channel subscriptions or pending connection events may persist under invalidated authentication state.
- **Why It Matters:** Maintaining open authenticated sockets after logout is an unmanaged resource leak and can cause unexpected 401/403 reconnect storms or channel authorization errors until page reload.
- **Recommendation:** Import `closeEcho` from `@/app/echo` in `AuthContext.tsx` and invoke `closeEcho()` in `logout()` inside the `finally` block alongside `setUser(null)`.
- **Resolution:** ✅ FIXED — 2026-10-30, /webkit-fix: invoked closeEcho() on logout in AuthContext.tsx:94 and on auth:unauthorized event. Test: webapp/src/module/auth/context/AuthContext.test.tsx (failed before, passes now).

### LOW

#### Finding #2

- **Finding:** Memory Management — Object URLs created for attachment previews not explicitly revoked on submit
- **File:** [`webapp/src/module/messaging/components/ChatWindow.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/module/messaging/components/ChatWindow.tsx#L316)
- **Line:** 316
- **Issue:** When removing an individual attachment via `handleRemoveAttachment`, `URL.revokeObjectURL(target.previewUrl)` is correctly invoked. However, when a message is successfully submitted in `handleSubmit`, `setAttachments([])` discards the attachment array without iterating through the previous items to call `URL.revokeObjectURL(item.previewUrl)`.
- **Why It Matters:** While browsers eventually release object URLs when documents unload, unreleased blob URLs for images consume heap and browser memory during long-lived single-page chat sessions.
- **Suggestion:** In `ChatWindow.tsx` `handleSubmit`, revoke preview URLs before clearing the array: `attachments.forEach((a) => a.previewUrl && URL.revokeObjectURL(a.previewUrl)); setAttachments([]);`.
- **Resolution:** ✅ FIXED — 2026-10-30, /webkit-fix: revoked attachment preview blob URLs on handleSubmit in ChatWindow.tsx:317. Test: webapp/src/module/messaging/components/ChatWindow.test.tsx (failed before, passes now).

### INFO

- **Observation:** `backend/.env.example` centralizes realtime configuration while `webapp/.env.example` maintains the single-source-of-truth topology (AC-73) via Vite proxy and `loadEnv(mode, '../backend')`.
- **Observation:** Pint formatting standardized historical migration and factory files without modifying business logic or schema definitions.

---

## Positive Feedback

- **Post-Commit Broadcast Dispatch:** `SendMessageHandler` dispatches `MessageSent` strictly after `DB::transaction(...)` resolves, guaranteeing no phantom broadcasts are emitted on failed database transactions.
- **Secure Whitelisted Payload:** `MessageSent::broadcastWith()` explicitly defines its array payload with type casts and formatted ISO8601 timestamps, completely avoiding automatic Eloquent model serialization leaks.
- **Defensive Multi-Layer Deduplication:** Messages are deduplicated at both the hook layer (`seenMessageIdsRef` in `useConversationChannel`) and the UI render layer (`deduplicateMessages` in `ChatWindow`), eliminating React key collision warnings even during concurrent HTTP responses and WebSocket events.
- **Graceful Reconnection Synchronization:** The client listens for Pusher `state_change` events and executes `onReconnect` (`listMessages(conversationId)`) upon transitioning back to `connected`, ensuring dropped messages during network hiccups are automatically caught up.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No open findings. Finding #1 and Finding #2 fixed and verified via automated regression tests.

<!-- Run history -->
- v1 — 2026-10-30 — Initial diff review — APPROVED WITH COMMENTS (0 Critical, 0 High, 1 Medium, 1 Low)
- v1.1 — 2026-10-30 — Fix pass by /webkit-fix — APPROVED (0 open findings)

