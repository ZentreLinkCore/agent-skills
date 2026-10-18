# Dependency Map — Mobile App Feature Parity with Web Mobile View

| Field | Value |
| --- | --- |
| Ticket | T00003 (queuemic) |
| Context Run | v1 — 2026-10-17 |

## 1. Chains

```mermaid
flowchart TD
  subgraph Navigation ["App Navigation (RootNavigator)"]
    Nav["RootNavigator.tsx"]
  end

  subgraph Screens ["Screens & Entry Points"]
    Home["HomeScreen.tsx"]
    Create["CreateRoomScreen.tsx"]
    Join["JoinRoomScreen.tsx"]
    Guest["GuestRoomScreen.tsx"]
    Host["HostPlayerScreen.tsx"]
  end

  subgraph ReusableComponents ["Components & Modals"]
    ProfileBadge["AvatarBadge.tsx"]
    NickModal["NicknameModal.tsx"]
    PlayerBar["GuestPlaybackBar.tsx (Reused)"]
    VideoPlayer["HostVideoPlayer.tsx"]
    ControlsDeck["PlaybackControls.tsx"]
    QueueCard["QueueItemCard.tsx"]
    SongModal["SongDetailsModal.tsx"]
    QrModal["QRCodeModal.tsx"]
    ConnBanner["ConnectionBanner.tsx (New)"]
  end

  subgraph StateAndAPI ["State & Backend APIs"]
    RoomStore["useRoomStore.ts"]
    PlayStore["usePlaybackStore.ts"]
    RoomAPI["roomApi.ts"]
    EchoService["useEchoRoom.ts"]
    BackendRoutes["backend/routes/api.php"]
  end

  Nav --> Home
  Nav --> Create
  Nav --> Join
  Nav --> Guest
  Nav --> Host

  Home --> ProfileBadge
  Home --> NickModal
  Home --> RoomAPI

  Create --> RoomAPI
  Create --> RoomStore

  Join --> RoomAPI
  Join --> RoomStore

  Guest --> VideoPlayer
  Guest --> PlayerBar
  Guest --> ControlsDeck
  Guest --> QueueCard
  Guest --> ConnBanner
  Guest --> EchoService

  Host --> VideoPlayer
  Host --> ControlsDeck
  Host --> QueueCard
  Host --> QrModal
  Host --> ConnBanner
  Host --> EchoService

  QueueCard --> SongModal
  RoomAPI --> BackendRoutes
  EchoService --> RoomStore
  EchoService --> PlayStore
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `RootNavigator.tsx` | `HomeScreen.tsx` | mounts | `mobapp/src/navigation/RootNavigator.tsx:28` |
| `RootNavigator.tsx` | `CreateRoomScreen.tsx` | mounts | `mobapp/src/navigation/RootNavigator.tsx:29` |
| `RootNavigator.tsx` | `JoinRoomScreen.tsx` | mounts | `mobapp/src/navigation/RootNavigator.tsx:30` |
| `RootNavigator.tsx` | `GuestRoomScreen.tsx` | mounts | `mobapp/src/navigation/RootNavigator.tsx:31` |
| `RootNavigator.tsx` | `HostPlayerScreen.tsx` | mounts | `mobapp/src/navigation/RootNavigator.tsx:32` |
| `HomeScreen.tsx` | `AvatarBadge.tsx` | renders | `mobapp/src/screens/HomeScreen.tsx:189` |
| `HomeScreen.tsx` | `NicknameModal.tsx` | controls | `mobapp/src/screens/HomeScreen.tsx:402-407` |
| `HomeScreen.tsx` | `roomApi.ts` | queries active room | `mobapp/src/screens/HomeScreen.tsx:37-52` |
| `CreateRoomScreen.tsx` | `roomApi.ts` | calls createRoom | `mobapp/src/screens/CreateRoomScreen.tsx:34-38` |
| `JoinRoomScreen.tsx` | `roomApi.ts` | calls joinRoom | `mobapp/src/screens/JoinRoomScreen.tsx:53-57` |
| `GuestRoomScreen.tsx` | `GuestPlaybackBar.tsx` | mounts in Live Progress mode | `mobapp/src/screens/GuestRoomScreen.tsx` (proposed integration) |
| `GuestRoomScreen.tsx` | `HostVideoPlayer.tsx` | mounts in Video Stage mode | `mobapp/src/screens/GuestRoomScreen.tsx:228-246` |
| `GuestRoomScreen.tsx` | `PlaybackControls.tsx` | mounts controls | `mobapp/src/screens/GuestRoomScreen.tsx:249-261` |
| `GuestRoomScreen.tsx` | `QueueItemCard.tsx` | renders list items | `mobapp/src/screens/GuestRoomScreen.tsx:302-311` |
| `QueueItemCard.tsx` | `SongDetailsModal.tsx` | opens on tap | `mobapp/src/components/queue/QueueItemCard.tsx:56` |
| `HostPlayerScreen.tsx` | `QRCodeModal.tsx` | displays modal | `mobapp/src/screens/HostPlayerScreen.tsx:310-331` |
| `GuestRoomScreen.tsx` | `useEchoRoom.ts` | listens to room presence | `mobapp/src/screens/GuestRoomScreen.tsx:70` |
| `HostPlayerScreen.tsx` | `useEchoRoom.ts` | listens and broadcasts | `mobapp/src/screens/HostPlayerScreen.tsx:82` |
| `useEchoRoom.ts` | `useRoomStore.ts` | sets members & connection | `mobapp/src/hooks/useEchoRoom.ts:53-86` |
| `useEchoRoom.ts` | `usePlaybackStore.ts` | syncs playback state | `mobapp/src/hooks/useEchoRoom.ts:98-120` |
| `roomApi.ts` | `backend/routes/api.php` | calls REST routes | `backend/routes/api.php:20-79` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `HomeScreen.tsx` | `RootNavigator.tsx` | `mobapp/src/navigation/RootNavigator.tsx:28` |
| `CreateRoomScreen.tsx` | `RootNavigator.tsx` | `mobapp/src/navigation/RootNavigator.tsx:29` |
| `JoinRoomScreen.tsx` | `RootNavigator.tsx` | `mobapp/src/navigation/RootNavigator.tsx:30` |
| `GuestRoomScreen.tsx` | `RootNavigator.tsx` | `mobapp/src/navigation/RootNavigator.tsx:31` |
| `HostPlayerScreen.tsx` | `RootNavigator.tsx` | `mobapp/src/navigation/RootNavigator.tsx:32` |
| `GuestPlaybackBar.tsx` | Orphaned node (reused in `GuestRoomScreen.tsx`) | `mobapp/src/components/player/GuestPlaybackBar.tsx:26` |
| `QRCodeModal.tsx` | `HostPlayerScreen.tsx`, `SettingsScreen.tsx` | `mobapp/src/screens/HostPlayerScreen.tsx:16`, `mobapp/src/screens/SettingsScreen.tsx:10` |
