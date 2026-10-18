# Touched Files — Mobile App Feature Parity with Web Mobile View

| Field | Value |
| --- | --- |
| Ticket | T00003 (queuemic) |
| Context Run | v1 — 2026-10-17 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `mobapp/src/screens/HomeScreen.tsx` | `HomeScreen()` | Align hero branding ("Sing Together. In Perfect Sync."), singer profile badge, paired action buttons, 3 party pillars, and 2nd fold features grid | `mobapp/src/screens/HomeScreen.tsx:18-410` |
| `mobapp/src/screens/CreateRoomScreen.tsx` | `CreateRoomScreen()` | Add active room check on mount with "Re-enter" / "End Room" banner, and 8-color avatar picker | `mobapp/src/screens/CreateRoomScreen.tsx:17-206` |
| `mobapp/src/screens/JoinRoomScreen.tsx` | `JoinRoomScreen()` | Add color palette chips and handle deep link / URL query parameter auto-fill | `mobapp/src/screens/JoinRoomScreen.tsx:18-412` |
| `mobapp/src/screens/GuestRoomScreen.tsx` | `GuestRoomScreen()` | Add "Video Stage" vs "Live Progress" tab switcher, mount `GuestPlaybackBar` in progress mode, and mount `ConnectionBanner` | `mobapp/src/screens/GuestRoomScreen.tsx:33-356` |
| `mobapp/src/screens/HostPlayerScreen.tsx` | `HostPlayerScreen()` | Mount `ConnectionBanner` for offline indicator | `mobapp/src/screens/HostPlayerScreen.tsx:39-542` |
| `mobapp/src/components/room/QRCodeModal.tsx` | `QRCodeModal()` | Encode full web URL in QR code and add "Copy Direct Invite Link" / Share action | `mobapp/src/components/room/QRCodeModal.tsx:23-45` |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `mobapp/src/components/common/ConnectionBanner.tsx` | Offline reconnecting indicator banner matching `WebConnectionBanner.tsx` | `git ls-files src/components/common/ConnectionBanner.tsx` → no match |
| `mobapp/src/components/common/Toast.tsx` | Pinned floating toast notification for song queueing matching `WebToast.tsx` | `git ls-files src/components/common/Toast.tsx` → no match |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `mobapp/src/components/player/GuestPlaybackBar.tsx` | Synchronized progress bar, scrubber, status indicator, singer badge, play/pause/skip | Matches `WebGuestProgressBar.tsx` perfectly; currently orphaned in mobapp |
| `mobapp/src/components/common/GlassCard.tsx` | Cyber-glass container with border and glow styles | Reused across all updated screens |
| `mobapp/src/components/common/NeonButton.tsx` | Themed button with primary/secondary/outline variants and icons | Reused for all primary action buttons |
| `mobapp/src/components/common/AvatarBadge.tsx` | Singer profile circular avatar with custom colors | Reused in Home and setup screens |
| `mobapp/src/components/common/NicknameModal.tsx` | Setup and edit modal for nickname and avatar color | Reused for singer profile editing |
| `mobapp/src/components/player/SongDetailsModal.tsx` | Full song metadata details modal | Reused on queue card click |
| `mobapp/src/components/player/HostVideoPlayer.tsx` | Mobile YouTube video player wrapper | Reused for Video Stage mode |
| `mobapp/src/components/queue/QueueItemCard.tsx` | Queue item with reorder and delete actions | Reused for room queue listing |
| `mobapp/src/components/search/SongSearchModal.tsx` | Catalog search with category chips and add confirmation | Reused for song searching |
| `mobapp/src/store/useRoomStore.ts` | State store for current room, members, connection status | Reused for room state management |
| `mobapp/src/store/usePlaybackStore.ts` | State store for playback state, current time, duration, sync anchor | Reused for playback sync |
| `mobapp/src/api/roomApi.ts` | Room creation, join, details, close, transfer APIs | Reused for room actions |
| `mobapp/src/api/playbackApi.ts` | Playback state, seek, skip, next APIs | Reused for player control |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `backend/` | Shared Laravel API, routes, queries, handlers, events, and channels: server API contracts are identical and fully working |
| `webapp/` | ReactJS web application: reference implementation, must remain untouched |
| `mobapp/android/`, `mobapp/ios/` | Native platform build projects: managed via Expo config |
| `mobapp/src/services/backgroundPlayback.ts` | Native Android foreground service and media controls: core working service |
| `mobapp/src/services/serverClock.ts` | NTP clock synchronization with `/api/v1/time`: core working service |
| `mobapp/src/api/client.ts` | Shared Axios client with session token interceptors: working HTTP infrastructure |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `mobapp/package.json` (`npm run typecheck`) | exists — run | TypeScript strict compile check across all modified files |
| `mobapp/src/screens/__tests__/HomeScreen.test.tsx` | new candidate | Hero branding, action buttons, singer profile interactions |
| `mobapp/src/screens/__tests__/GuestRoomScreen.test.tsx` | new candidate | Tab switching between Video Stage and Live Progress modes |
