# Dependency Map — Offline Karaoke Improvements and User Flow

| Field | Value |
| --- | --- |
| Ticket | T00006 (queuemic) |
| Context Run | v2 — 2026-12-24 |

## 1. Chains

```mermaid
flowchart LR
  Splash["SplashScreen.tsx"] --> Ver["versionChecker.ts"]
  Splash --> Home["HomeScreen.tsx"]
  Home --> Nick["NicknameModal.tsx"]
  Home --> Auth["useAuthStore.ts"]
  Home --> OffStore["useOfflineStore.ts"]
  Home --> Create["CreateRoomScreen.tsx"]
  Home --> Join["JoinRoomScreen.tsx"]
  Create --> LibGate["offlineLibrary.cjs"]
  Create --> Setup["OfflineLibrarySetupScreen.tsx"]
  Setup --> LibStore["useOfflineLibraryStore.ts"]
  LibStore --> WifiPacks["wifiPacks.ts"]
  LibStore --> Portable["portableCatalog.cjs"]
  LibStore --> NativeMod["local-host-server/index.ts"]
  WifiPacks --> CloudApi["POST /api/v1/offline-library/cloud"]
  Create --> HostSvc["standaloneHost.ts"]
  HostSvc --> QueueSM["standaloneQueue.cjs"]
  HostSvc --> QueueStore["useQueueStore.ts"]
  HostSvc --> PbStore["usePlaybackStore.ts"]
  Create --> HostScreen["HostPlayerScreen.tsx"]
  HostScreen --> Midi["MidiPlayer.tsx"]
  Midi --> PbApi["playbackApi.ts"] --> Transport["roomTransport.ts"] --> HostSvc
  Midi --> NativeMod
  Join --> Guest["GuestRoomScreen.tsx"] --> EchoHook["useEchoRoom.ts"] --> LocalWs["localWsClient.ts"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `SplashScreen.tsx` | `versionChecker.ts` (`checkAppVersion`) | calls | `mobapp/src/screens/SplashScreen.tsx:31` |
| `SplashScreen.tsx` | `roomApi.ts` (`getRoomDetails`) | calls | `mobapp/src/screens/SplashScreen.tsx:41` |
| `HomeScreen.tsx` | `NicknameModal.tsx` | renders | `mobapp/src/screens/HomeScreen.tsx:586` |
| `HomeScreen.tsx` | `useAuthStore.ts` (`clearAuth`) | calls | `mobapp/src/screens/HomeScreen.tsx:75,82,115,138` |
| `HomeScreen.tsx` | `useOfflineStore.ts` (`resetSession`) | calls | `mobapp/src/screens/HomeScreen.tsx:146,164` |
| `CreateRoomScreen.tsx` | `offlineLibrary.cjs` (`shouldPromptOfflineLibrarySetup`) | calls | `mobapp/src/screens/CreateRoomScreen.tsx:161` |
| `CreateRoomScreen.tsx` | `OfflineLibrarySetupScreen.tsx` | navigates | `mobapp/src/screens/CreateRoomScreen.tsx:168,516` |
| `CreateRoomScreen.tsx` | `standaloneHost.ts` (`startHostedRoom`) | calls | `mobapp/src/screens/CreateRoomScreen.tsx:175` |
| `OfflineLibrarySetupScreen.tsx` | `useOfflineLibraryStore.ts` (`downloadPacks`, `hydrateLibrary`) | calls | `mobapp/src/screens/OfflineLibrarySetupScreen.tsx:48-68` |
| `useOfflineLibraryStore.ts` | `wifiPacks.ts` (`receivePacks`) | calls | `mobapp/src/store/useOfflineLibraryStore.ts:515` |
| `useOfflineLibraryStore.ts` | `portableCatalog.cjs` (`readPortableCatalog`) | calls | `mobapp/src/store/useOfflineLibraryStore.ts:266` |
| `useOfflineLibraryStore.ts` | `offlineLibrary.cjs` (`scanMidiFolder`, `indexLocalCatalog`, `writeCatalogChunks`) | calls | `mobapp/src/store/useOfflineLibraryStore.ts:274,289,307` |
| `useOfflineLibraryStore.ts` | `local-host-server/index.ts` (`pickMidiTree`, `retainMidiTree`, `listMidiFolder`, foreground svc) | calls | `mobapp/src/store/useOfflineLibraryStore.ts:9-17` |
| `wifiPacks.ts` | `POST /api/v1/offline-library/cloud` | HTTP POST | `mobapp/src/services/wifiPacks.ts:118` · `backend/routes/api.php:26` |
| `standaloneHost.ts` | `standaloneQueue.cjs` (`createStandaloneRoom`) | instantiates | `mobapp/src/services/standaloneHost.ts:107` |
| `standaloneHost.ts` | `useQueueStore.ts` / `usePlaybackStore.ts` | mutates on events (host sync excludes `'buffering'`) | `mobapp/src/services/standaloneHost.ts:231-251` |
| `HostPlayerScreen.tsx` | `playbackApi.ts` (`skipSong`, `nextSong`, `updatePlaybackState`) | calls | `mobapp/src/screens/HostPlayerScreen.tsx:279,303,318,368` |
| `MidiPlayer.tsx` (`Track`) | `playbackApi.ts` (`updatePlaybackState('buffering')`) | calls | `mobapp/src/components/player/MidiPlayer.tsx:444` |
| `MidiPlayer.tsx` (`StandaloneMidiSound`) | `local-host-server/index.ts` (`loadNativeMidi`, `playNativeMidi`, `pauseNativeMidi`, `onNativeMidiEnded`) | calls | `mobapp/src/components/player/MidiPlayer.tsx:749-793` |
| `JoinRoomScreen.tsx` | `useOfflineStore.ts` (`startStandaloneSession`) | calls | `mobapp/src/screens/JoinRoomScreen.tsx:174` |
| `useEchoRoom.ts` | `localWsClient.ts` / `echo.ts` | connects | `mobapp/src/hooks/useEchoRoom.ts:90,179` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `useOfflineStore` | `MidiPlayer.tsx`, `QRCodeModal.tsx`, `SongSearchModal.tsx`, `SongSearchScreen.tsx`, `GuestRoomScreen.tsx`, `SettingsScreen.tsx`, `roomTransport.ts`, `echo.ts`, `serverClock.ts`, `navigationRef.ts` | `mobapp/src/components/player/MidiPlayer.tsx:58`, `mobapp/src/api/roomTransport.ts:4`, `mobapp/src/components/room/QRCodeModal.tsx:38`, `mobapp/src/components/search/SongSearchModal.tsx:73` |
| `useOfflineLibraryStore` | `MidiPlayer.tsx` (`backgrounds`, `soundfontUri`), `CreateRoomScreen.tsx` | `mobapp/src/components/player/MidiPlayer.tsx:63,760`, `mobapp/src/screens/CreateRoomScreen.tsx:36` |
| `usePlaybackStore` | `HostPlayerScreen.tsx`, `GuestRoomScreen.tsx`, `MidiPlayer.tsx`, `HostVideoPlayer.tsx`, `useEchoRoom.ts`, `standaloneHost.ts`, `navigationRef.ts` | `mobapp/src/screens/HostPlayerScreen.tsx:71`, `mobapp/src/components/player/MidiPlayer.tsx:55`, `mobapp/src/hooks/useEchoRoom.ts:57` |
| `useAuthStore` | `client.ts`, `SplashScreen.tsx`, `HomeScreen.tsx`, `CreateRoomScreen.tsx`, `JoinRoomScreen.tsx`, `HostPlayerScreen.tsx`, `GuestRoomScreen.tsx`, `SettingsScreen.tsx`, `NicknameModal.tsx` | `mobapp/src/api/client.ts:34`, `mobapp/src/screens/SplashScreen.tsx:25`, `mobapp/src/components/common/NicknameModal.tsx:53` |
| `NicknameModal` | `HomeScreen.tsx` (profile edit + entry gate) | `mobapp/src/screens/HomeScreen.tsx:321,586` |
| `standaloneHost.ts` | `HostPlayerScreen.tsx`, `MidiPlayer.tsx`, `CreateRoomScreen.tsx`, `SettingsScreen.tsx`, `QRCodeModal.tsx`, `useOfflineLibraryStore.ts` | `mobapp/src/screens/HostPlayerScreen.tsx:15`, `mobapp/src/components/room/QRCodeModal.tsx:2` |
