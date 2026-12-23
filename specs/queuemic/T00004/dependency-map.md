# Dependency Map — Offline MIDI karaoke across web and mobile

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Context Run | v1 — 2026-12-21 |

## 1. Chains

```mermaid
flowchart LR
  HostPlayerPage --> W["web playbackApi"]
  HostPlayerScreen --> M["mobapp playbackApi"]
  W --> P["POST rooms/{code}/playback/state"]
  M --> P
  P --> PlaybackController --> UpdatePlaybackStateAction --> PlaybackStateChangedEvent
  PlaybackStateChangedEvent --> WH["web useEchoRoom"]
  PlaybackStateChangedEvent --> MH["mobapp useEchoRoom"]
  GuestRoomPage --> WH
  GuestRoomScreen --> MH
  GuestRoomPage --> WebVideoPlayer
  GuestRoomScreen --> HostVideoPlayer
  S["GET songs/search"] --> SongController --> SearchKaraokeSongsQuery --> Song
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| HostPlayerPage / HostPlayerScreen | respective playbackApi | report host position | web/src/pages/HostPlayerPage.tsx:183, mobapp/src/screens/HostPlayerScreen.tsx:247 |
| Both playback clients | POST rooms/{code}/playback/state | send server-relative timestamp | web/src/api/playbackApi.ts:25–30, mobapp/src/api/playbackApi.ts:25–31 |
| POST state | PlaybackController | guarded update | backend/routes/api.php:61–62 |
| PlaybackController | UpdatePlaybackStateAction | execute | backend/app/Http/Controllers/Api/V1/PlaybackController.php:56 |
| UpdatePlaybackStateAction | PlaybackStateChangedEvent | broadcast | backend/app/Actions/Playback/UpdatePlaybackStateAction.php:50 |
| PlaybackStateChangedEvent | both useEchoRoom hooks | playback.state_changed sets guest anchor | backend/app/Events/PlaybackStateChangedEvent.php:34–43, web/src/hooks/useEchoRoom.ts:104–131, mobapp/src/hooks/useEchoRoom.ts:98–123 |
| GuestRoomPage | useEchoRoom and WebVideoPlayer | subscribe and render | web/src/pages/GuestRoomPage.tsx:133,427 |
| GuestRoomScreen | useEchoRoom and HostVideoPlayer | subscribe and render | mobapp/src/screens/GuestRoomScreen.tsx:88,392 |
| GET songs/search | SongController | search | backend/routes/api.php:42 |
| SongController | SearchKaraokeSongsQuery | execute | backend/app/Http/Controllers/Api/V1/SongController.php:22 |
| SearchKaraokeSongsQuery | Song | local fallback query | backend/app/Queries/Song/SearchKaraokeSongsQuery.php:82 |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| Web player and hook | HostPlayerPage and GuestRoomPage | web/src/pages/HostPlayerPage.tsx:108,387 and web/src/pages/GuestRoomPage.tsx:133,427 |
| App player and hook | HostPlayerScreen and GuestRoomScreen | mobapp/src/screens/HostPlayerScreen.tsx:97,390 and mobapp/src/screens/GuestRoomScreen.tsx:88,392 |
| SearchKaraokeSongsQuery | SongController online search | backend/app/Http/Controllers/Api/V1/SongController.php:22 |
