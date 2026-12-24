# Touched Files — Offline Karaoke Improvements and User Flow

| Field | Value |
| --- | --- |
| Ticket | T00006 (queuemic) |
| Context Run | v2 — 2026-12-24 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `mobapp/src/services/standaloneHost.ts` | `emitAndSyncHostStores()`, `startHostedRoom()`, `teardown()` | `'buffering'` overwrite fixed on `T00006`; remaining: align empty-queue idle state and call `stopNativeMidi()` on `teardown()` | `mobapp/src/services/standaloneHost.ts:91-101,231-306` |
| `mobapp/src/components/player/MidiPlayer.tsx` | `Track()`, `StandaloneMidiSound()` | Ensure clean `stopNativeMidi()` on unmount/idle and reliable auto-play transitions | `mobapp/src/components/player/MidiPlayer.tsx:441-449,730-795` |
| `mobapp/src/screens/HostPlayerScreen.tsx` | `advanceStandalone()`, `handleSkip()`, `handleSongEnd()`, `resetPlayback` effect | Ensure Next, first-song, song-end, and empty-queue transitions stay synchronized without conflicting resets | `mobapp/src/screens/HostPlayerScreen.tsx:163-165,297-382` |
| `mobapp/src/utils/standaloneQueue.cjs` | `addQueueItem()`, `advanceNext()`, `promoteNext()` | Verify idle/playing transitions and empty-queue idle return stay deterministic | `mobapp/src/utils/standaloneQueue.cjs:222-233,341-368` |
| `mobapp/src/store/useOfflineStore.ts` | `emptySession()`, `resetSession()` | Default to Offline Standalone Mode when Online Mode feature flag is disabled | `mobapp/src/store/useOfflineStore.ts:34-58` |
| `mobapp/src/screens/SplashScreen.tsx` | `checkSession()` | Skip online `checkAppVersion()` and online `roomApi.getRoomDetails()` when Online Mode is disabled; hydrate offline library readiness | `mobapp/src/screens/SplashScreen.tsx:22-78` |
| `mobapp/src/screens/HomeScreen.tsx` | `HomeScreen()`, `toggleMode()`, `handleHostPress()`, `handleJoinPress()` | Hide/disable Online Mode switch when flag is off; gate Host/Join through Song Library Setup then Nickname Setup; stop auto-opening NicknameModal on mount and avoid online room checks | `mobapp/src/screens/HomeScreen.tsx:59-85,206-248,421-449` |
| `mobapp/src/screens/CreateRoomScreen.tsx` | `CreateRoomScreen()`, `handleCreate()` | Hide online/PC-LAN options when Online Mode is disabled; skip online `roomApi.getRoomDetails()` check; align library gate | `mobapp/src/screens/CreateRoomScreen.tsx:52-107,151-196` |
| `mobapp/src/screens/JoinRoomScreen.tsx` | `JoinRoomScreen()`, `lastRoom` validation effect | Hide online room code flow if Online Mode disabled; prevent online `roomApi.getRoomDetails()` call in offline-only mode; preserve local QR/Wi-Fi join | `mobapp/src/screens/JoinRoomScreen.tsx:53-75,168-190` |
| `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` | `OfflineLibrarySetupScreen()` | Redesign required Song Library Setup with total/completed/remaining progress, validation/retry/resume, optional Direct Song Import UI, and return-to-pending-action flow | `mobapp/src/screens/OfflineLibrarySetupScreen.tsx:24-268` |
| `mobapp/src/store/useOfflineLibraryStore.ts` | `hydrateLibrary()`, `downloadPacks()`, `generateLibrary()`, `selectMidiFolder()` | Validate local library files on hydration, track total/completed/remaining song counts, expose import validation results & missing-file state, prevent duplicate downloads/entries | `mobapp/src/store/useOfflineLibraryStore.ts:160-182,242-343,401-569` |
| `mobapp/src/services/wifiPacks.ts` | `receivePacks()` | Report per-song completed/remaining counts alongside pack progress; validate existing packs and avoid duplicate downloads | `mobapp/src/services/wifiPacks.ts:173-256` |
| `mobapp/src/utils/offlineLibrary.cjs` | `shouldPromptOfflineLibrarySetup()`, `buildLocalCatalog()` | Update entry gate predicate to match T00006 rules and surface import validation/deduplication counts | `mobapp/src/utils/offlineLibrary.cjs:54-114,165-170` |
| `mobapp/src/store/useAuthStore.ts` | `clearAuth()` | Preserve locally saved `nickname` (and `avatarColor`) when clearing room session auth | `mobapp/src/store/useAuthStore.ts:45-51` |
| `mobapp/src/navigation/types.ts` | `RootStackParamList` | Support routing intent from `OfflineLibrarySetup` back to originally requested action (`CreateRoom` / `JoinRoom`) | `mobapp/src/navigation/types.ts:1-11` |
| `mobapp/src/hooks/useEchoRoom.ts` | `useEchoRoom()` | Guard against initiating online Reverb/Echo connections when Online Mode is disabled | `mobapp/src/hooks/useEchoRoom.ts:34-48,179` |
| `mobapp/src/services/versionChecker.ts` | `checkAppVersion()` | Short-circuit online version API and Expo OTA checks when Online Mode is disabled | `mobapp/src/services/versionChecker.ts:21-35` |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `mobapp/src/config/featureFlags.ts` | No centralized feature-flag module exists in `mobapp/src/`; env reads are scattered in `client.ts`, `echo.ts`, and `HomeScreen.tsx` | `git -C mobapp ls-files src` + `Select-String EXPO_PUBLIC_` → no `src/config/` directory |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `mobapp/src/components/common/NicknameModal.tsx` | Validated nickname & avatar color modal with `isRequired` and `onSuccess` callback | Already enforces 2–30 char validation and saves to `useAuthStore` |
| `mobapp/src/components/MidiFolderBrowser.tsx` | SAF subfolder picker modal for local MIDI folders | Already built for Direct Song Import (`selectSubfolder`) |
| `mobapp/src/utils/portableCatalog.cjs` | `catalog.json` parser, path validator, and spot-check verification | Already supports portable cloud/local song packages |
| `mobapp/modules/local-host-server/index.ts` | Native Android HTTP/WS server, FluidSynth/MediaPlayer MIDI bridge, SAF folder picker, download foreground service | Complete native bridge already wired for Android builds |
| `mobapp/src/store/usePlaybackStore.ts` | Zustand playback state and `getLivePlaybackPosition()` | Shared playback store used by host and guest screens |
| `mobapp/src/store/useQueueStore.ts` | Zustand queue state with deduplication and `addToQueue` promotion | Already handles `status === 'playing'` promotion and pending normalization |
| `mobapp/src/services/localWsClient.ts` | Reconnecting local WebSocket client for standalone guests | Already handles LAN/hotspot guest sync without internet |
| `mobapp/src/components/common/GlassCard.tsx` | Styled card container | Consistent design-system surface for setup/import UI |
| `mobapp/src/components/common/NeonButton.tsx` | Primary/outline/ghost CTA button | Consistent design-system action button |
| `mobapp/src/components/common/HeaderBar.tsx` | Screen header bar | Consistent navigation header |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `mobapp/src/api/client.ts` | Shared Axios client and interceptors used by online endpoints and cloud library base URL; keep intact for future Online Mode |
| `mobapp/src/api/roomTransport.ts` | Shared transport multiplexer routing between online, PC-LAN, and standalone host dispatch |
| `mobapp/src/services/echo.ts` | Existing Reverb/Pusher client — preserve intact for future Online Mode re-enablement |
| `mobapp/src/components/player/HostVideoPlayer.tsx` | Online YouTube player — preserve intact for future Online Mode |
| `backend/routes/api.php` | Backend API routes (including `POST /api/v1/offline-library/cloud`) — out of scope |
| `mobapp/android/` | Generated by `expo prebuild` (gitignored per `.agents/config/queuemic.yml:12`) |
| `mobapp/ios/` | Generated by `expo prebuild` (gitignored per `.agents/config/queuemic.yml:13`) |
| `web/` | Separate web application; out of scope for mobile offline karaoke work |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `mobapp/__tests__/standaloneHost.test.cjs` | exists — extended (`v1.1` buffering test added; extend for teardown) | Host store sync without buffering-pause deadlock, end and recreate room without stale state |
| `mobapp/__tests__/standaloneQueue.test.cjs` | exists — extend | Auto-play on first song added, non-interruptive append, Next/skip, song finish, empty-queue idle |
| `mobapp/__tests__/offlineLibrary.test.cjs` | exists — extend | Entry gate predicate, catalog validation, deduplication, import progress/missing-file reporting |
| `mobapp/__tests__/portableCatalog.test.cjs` | exists — extend | Direct import `catalog.json` compatibility and missing-file detection |
| `mobapp/__tests__/offlineSession.test.cjs` | exists — extend | Offline-by-default feature flag behavior and nickname preservation on room exit |
| `mobapp/__tests__/featureFlags.test.cjs` | new | Centralized Online Mode default-off toggle and re-enablement |
