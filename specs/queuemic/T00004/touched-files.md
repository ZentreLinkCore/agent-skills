# Touched Files — Offline MIDI karaoke across web and mobile

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Context Run | v1 — 2026-12-21 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| web/src/pages/CreateRoomPage.tsx | createRoom | Offline room creation | web/src/pages/CreateRoomPage.tsx:113 |
| mobapp/src/screens/CreateRoomScreen.tsx | createRoom | Offline room creation | mobapp/src/screens/CreateRoomScreen.tsx:133 |
| web/src/pages/JoinRoomPage.tsx | joinRoom | LAN joining | web/src/pages/JoinRoomPage.tsx:66 |
| mobapp/src/screens/JoinRoomScreen.tsx | joinRoom | LAN joining | mobapp/src/screens/JoinRoomScreen.tsx:76 |
| web/src/components/room/WebQRCodeDisplay.tsx | join URL | LAN reachability | web/src/components/room/WebQRCodeDisplay.tsx:25 |
| mobapp/src/components/room/QRCodeModal.tsx | join URL | LAN reachability | mobapp/src/components/room/QRCodeModal.tsx:35 |
| web/src/pages/HostPlayerPage.tsx | host player | Local playback | web/src/pages/HostPlayerPage.tsx:387 |
| mobapp/src/screens/HostPlayerScreen.tsx | host player | Local playback | mobapp/src/screens/HostPlayerScreen.tsx:390 |
| web/src/pages/GuestRoomPage.tsx | guest player | Follow lyrics and timing | web/src/pages/GuestRoomPage.tsx:427 |
| mobapp/src/screens/GuestRoomScreen.tsx | guest player | Follow lyrics and timing | mobapp/src/screens/GuestRoomScreen.tsx:392 |
| web/src/types/index.ts | sourceProvider | Song identity | web/src/types/index.ts:25 |
| mobapp/src/types/index.ts | sourceProvider | Song identity | mobapp/src/types/index.ts:25 |
| backend/app/Queries/Song/SearchKaraokeSongsQuery.php | searchLocalCatalog | Local song lookup | backend/app/Queries/Song/SearchKaraokeSongsQuery.php:79–82 |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php | No MIDI provider found. Placement depends on the offline host decision. | rg -i midi backend/app web/src mobapp/src returned no hits |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| web/src/hooks/useEchoRoom.ts | Queue and timing at lines 96–131 | Web guest sync |
| mobapp/src/hooks/useEchoRoom.ts | Queue and timing at lines 90–123 | Mobile guest sync |
| web/src/api/playbackApi.ts | Server time at line 30 | Host reports |
| mobapp/src/api/playbackApi.ts | Server time at line 31 | Host reports |
| web/src/services/echo.ts | Discovery at line 83 | Broadcast configuration |
| mobapp/src/services/echo.ts | Discovery at line 68 | Broadcast configuration |
| backend/app/Actions/Playback/UpdatePlaybackStateAction.php | Broadcast at line 50 | Existing state changes |
| backend/app/Events/PlaybackStateChangedEvent.php | Timestamp at line 43 | Position reference |
| backend/app/Models/Song.php | Metadata at lines 13–18 | Existing catalog |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| backend/routes/api.php | Preserve existing search, queue and protected playback routes at lines 42–69 |
| backend/database/migrations/2026_10_05_000003_create_songs_table.php | Historical migration, lines 13–19 |
| web/src/api/client.ts | Shared HTTP setup at lines 11–16 |
| mobapp/src/api/client.ts | Shared HTTP setup at lines 13–16 |
| backend/app/Services/KaraokeProvider/YouTubeKaraokeProvider.php | Preserve online provider at line 11 |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| backend/tests/Feature/PlaybackBroadcastThrottleTest.php | exists — extend | Seeks and throttling |
| web/__tests__/hooks/useEchoRoom.test.ts | exists — extend | Event handling |
| web/__tests__/e2e/roomFlow.test.ts | exists — extend | Room flow |
| mobapp/src/hooks/useEchoRoom.test.ts | candidate, runner unconfirmed in mobapp/package.json:5–12 | Same timing cases as web, plus mixed-device validation |
