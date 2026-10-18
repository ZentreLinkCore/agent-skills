# Ticket Context — Mobile App Feature Parity with Web Mobile View

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (queuemic) |
| Feature | Mobile App Feature Parity with Web Mobile View |
| Request | Bring the React Native mobile app to feature parity with the ReactJS web application's mobile view. |
| Context Run | v1 — 2026-10-17 — initial context mapping for mobile app parity |
| Graphify | used — graph built with graphify-out/graph.json (1437 nodes) · commands: query ×3, explain ×1, path ×1, affected ×3 |

---

## 1. Purpose (as requested)

Align the React Native mobile app (`mobapp/`) with the newly refined mobile view of the ReactJS web application (`webapp/`) to achieve full feature, visual design, and UX parity. This includes updating the Home screen hero branding, party pillar badges, and below-the-fold features showcase; introducing the dual "Video Stage" vs "Live Progress" view mode switcher for guests in the party room (reusing the already built `GuestPlaybackBar`); adding active room detection and end session actions to room setup; enabling color selection for singer avatars; providing offline connection status banners; and enhancing QR code sharing with direct URL links.

## 2. Project Facts That Matter

- **Shared Backend API Contract:** Both apps consume the exact same Laravel 13 REST API (`/api/v1/...`) with device-bound bearer token sessions (`X-Session-Token`, `Authorization: Bearer <token>`) — `backend/routes/api.php:1-81`, `mobapp/src/api/client.ts:7-52`
- **Real-time Event Streaming:** WebSocket communication over Laravel Reverb / Pusher on `presence-room.{code}`. Both clients subscribe to `.queue.updated`, `.playback.state_changed`, `.song.started`, `.member.joined`, `.member.left`, `.room.settings_updated`, `.host.transferred`, and `.room.closed` — `backend/routes/channels.php:12-46`, `mobapp/src/hooks/useEchoRoom.ts:48-135`, `webapp/src/hooks/useEchoRoom.ts:55-155`
- **Design Tokens & Aesthetic:** Identical cyber-glass palette: dark background `#0D0E15`, surface `#12131C`, elevated `#242738`, primary Cyber Violet `#8B5CF6`, secondary Electric Cyan `#06B6D4`, and accent Golden Mic `#F59E0B` — `mobapp/src/theme/colors.ts:1-40`, `webapp/src/theme/colors.ts:1-40`
- **State Management:** Zustand stores with persistent storage (`useAuthStore`, `useRoomStore`, `useQueueStore`, `usePlaybackStore`) — `mobapp/src/store/useRoomStore.ts:32-75`, `mobapp/src/store/usePlaybackStore.ts:28-82`
- **Mobile YouTube Video Engine:** Mobile relies on `react-native-webview` / `react-native-youtube-iframe` with native event bridge and Android Picture-in-Picture (`QueueMicPip`), while web uses standard browser DOM `window.YT.Player` — `mobapp/src/components/player/HostVideoPlayer.tsx:1-120`, `webapp/src/components/player/WebVideoPlayer.tsx:1-150`

## 3. Key Findings

- **Entry point (Home Screen):** `mobapp/src/screens/HomeScreen.tsx:18-410` vs `webapp/src/pages/HomePage.tsx:9-224`.
  - Web features a 100dvh viewport layout with "Sing Together. In Perfect Sync." multi-gradient heading, compact Singer Profile badge above hero, paired 👑 "Host a Party Room" & 📱 "Join as Singer" buttons, 3 Quick Party Pillar Badges (👑 Host TV, 📱 Phone Mic, ⚡️ Real-time), and a 2nd fold "Party Features" grid.
  - Mobile currently uses an older card-heavy layout with 72px mic emoji, two stacked vertical cards with lengthy descriptions, and lacks the party pillars and features showcase.
- **Entry point (Guest Room):** `mobapp/src/screens/GuestRoomScreen.tsx:33-356` vs `webapp/src/pages/GuestRoomPage.tsx:61-614`.
  - Web offers a dedicated tab switcher between **"Video Stage"** and **"Live Progress"**. In Live Progress mode, battery and data are preserved by displaying the synchronized progress bar and equalizer rather than the heavy video stream.
  - Mobile only mounts the WebView video player. However, an identical, complete component **`mobapp/src/components/player/GuestPlaybackBar.tsx:26-362` already exists in mobapp** (with live TV sync dot, on-stage singer, time scrubber, and play/pause/skip), but is currently orphaned with 0 callers.
- **Entry point (Create Room):** `mobapp/src/screens/CreateRoomScreen.tsx:17-206` vs `webapp/src/pages/CreateRoomPage.tsx:16-522`.
  - Web checks if the current device is already hosting an active room on mount (`roomApi.getRoomDetails`), displaying an "Active Room Detected" banner with "Re-enter Active Room" or "Close / End Room" (`roomApi.closeRoom`). Mobile lacks this active check.
  - Web includes an 8-color avatar palette picker (`#8B5CF6`, `#EC4899`, `#06B6D4`, `#10B981`, `#F59E0B`, etc.) in room setup.
- **Entry point (Join Room):** `mobapp/src/screens/JoinRoomScreen.tsx:18-412` vs `webapp/src/pages/JoinRoomPage.tsx:18-515`.
  - Both support manual 6-character code entry and rejoining previous rooms (`lastRoom`).
  - Web supports direct join via URL parameter (`/join?code=ABCDEF`).
- **Realtime Offline Indicator:** Web displays `WebConnectionBanner.tsx:6-20` ("Offline — reconnecting…") across all room views when `isConnected === false`. Mobile tracks `isConnected` in `useRoomStore:17`, but renders no banner.
- **QR Code Sharing:** In `webapp/src/components/room/WebQRCodeDisplay.tsx:23-36`, the QR code encodes a full web join link (`https://<host>/join?code=ABCDEF`) and offers a "Copy Direct Invite Link" button. In `mobapp/src/components/room/QRCodeModal.tsx:26`, it encodes only the raw room code string without an invite link copy/share action.
- **Queue Feedback Toast:** In `webapp/src/components/common/WebToast.tsx:13-33`, enqueueing a track triggers a subtle floating toast confirmation. Mobile toggles button state to "✓ Queued" inside `SongSearchModal`, but lacks an overlay confirmation on closing.

## 4. Rules That Apply

- `mobapp/AGENTS.md` — Expo React Native mobile rules, Restyle theme system, Zustand conventions
- `backend/AGENTS.md` — Laravel clean architecture, thin controllers, query/handler/action separation
- `.agents/rules/conditional/ui-design.md` — Cyber-glass aesthetic, dark palette, NeonButton, GlassCard, typography
- `.agents/rules/conditional/performance.md` — List virtualization, debounced searches, subscription cleanups
- `.agents/rules/conditional/security.md` — Device-bound tokens, session headers, idempotency keys

## 5. Risks

- **WebView Mount Stability on Tab Switch:** Toggling between "Video Stage" and "Live Progress" in `GuestRoomScreen` must avoid unmounting the WebView player, which would reset playback state and force YouTube video reloading. Use CSS/StyleSheet hidden or zero-height display when inactive (`display: 'none'` or opacity/absolute positioning).
- **Camera QR Code URL Compatibility:** When `QRCodeModal` encodes a full URL (`https://.../join?code=ABCDEF`), mobile camera scanners must extract the 6-character code cleanly. `mobapp/src/components/room/QRScannerModal.tsx:80-86` already contains URL regex matching (`/[?&]code=([A-Za-z0-9]{4,8})/i`), making this fully backwards-compatible.

## 6. Open Questions

None.

<!-- Run history -->
