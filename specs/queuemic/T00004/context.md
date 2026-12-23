# Ticket Context — Offline MIDI karaoke across web and mobile

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Feature | Offline MIDI rooms with synchronized guests |
| Request | “sege create ticket ani start with context, dapat same implementation ang app og web” |
| Context Run | v1 — 2026-12-21 — initial |
| Graphify | Used, graph dated 2026-12-21. Ran explain and affected on both players, both useEchoRoom hooks and SearchKaraokeSongsQuery, plus path GuestRoomPage WebVideoPlayer. Source checked on main. |

---

## 1. Purpose (as requested)

Use the Song Hub library on a local Wi-Fi network or hotspot without internet. A host starts a room and guests join by QR or code, search by number, title or artist, queue songs and follow host play, pause, seek and song changes with timed lyrics. The user wants the same implementation on mobile and web, including mixed rooms in both directions. Preserve online YouTube rooms.

## 2. Project Facts That Matter

- One QueueMic ticket spans the PHP backend, Vite web client and Expo app. See backend/routes/api.php:33–64, web/package.json:7–11 and mobapp/package.json:6–11.
- Local inventory on 2026-12-21 counted 47,997 .mid files in the supplied Downloads folder “47997 MIDI Coverted - OLD IDX/songs”. Samples 000001–000004 had MThd headers at byte 0, title and artist text, and FF 05 lyric markers. Playback, timing quality and full library coverage remain unverified.
- The two clients have separate source trees and both declare youtube and custom song sources. See web/src/types/index.ts:19–25 and mobapp/src/types/index.ts:19–25.

## 3. Key Findings

- **Entry points** for creation and joining call the room API in web/src/pages/CreateRoomPage.tsx:113, web/src/pages/JoinRoomPage.tsx:66, mobapp/src/screens/CreateRoomScreen.tsx:133 and mobapp/src/screens/JoinRoomScreen.tsx:76.
- Web derives the QR link from the browser origin. Mobile uses a configured web URL with a public fallback. See web/src/components/room/WebQRCodeDisplay.tsx:23–26 and mobapp/src/components/room/QRCodeModal.tsx:35–36.
- Both clients already receive queue updates and convert server timestamps to local playback anchors. See web/src/hooks/useEchoRoom.ts:96–131 and mobapp/src/hooks/useEchoRoom.ts:90–123.
- Local catalog search reads Song records on YouTube quota exhaustion. That alone cannot play a MIDI file. See backend/app/Queries/Song/SearchKaraokeSongsQuery.php:26–27,82 and backend/app/Models/Song.php:13–18. A case-insensitive MIDI search across backend/app, web/src and mobapp/src found no MIDI implementation.
- Both guests already have audio controls. See web/src/pages/GuestRoomPage.tsx:444 and mobapp/src/screens/GuestRoomScreen.tsx:405. No live offline room or device pairing was tested.

## 4. Rules That Apply

- .agents/rules/conditional/system-awareness.md §2–4 for existing catalog and sync logic, branch-gate.md before code changes and testing.md for coverage across components.
- T00003/task.md records completed mobile parity work. Its reconnect banner addresses connection loss. T00004 covers operating without internet from room creation onward.

## 5. Risks

- A valid code can still lead to an unreachable public site or socket. Both clients fetch broadcasting configuration from the API and authorize channels there. See web/src/services/echo.ts:83,162 and mobapp/src/services/echo.ts:68,158.
- Track identity currently relies on a unique external video ID. See backend/database/migrations/2026_10_05_000003_create_songs_table.php:13,19. Number collisions or catalog cleanup could affect stored songs.
- A timestamp does not guarantee simultaneous audible output. Position precision and broadcast throttling matter for late joins, seeks and lyrics. See backend/app/Actions/Playback/UpdatePlaybackStateAction.php:13 and backend/tests/Feature/PlaybackBroadcastThrottleTest.php:22,40.

## 6. Open Questions

- Can both clients host independently, or does a separate LAN machine serve the library, guest web page, API and broadcasts? How does a first-time guest reach these offline?
- Which parts can share source code across Expo and Vite? What platform-specific work remains for local file access, audio and background playback while keeping identical behavior?
- Should guests start with synchronized lyrics only or also hear audio? What timing difference is acceptable after joining, seeking, reconnecting or resuming?
- How should missing lyrics, duplicate numbers, malformed files and offline instrument sounds be handled? What library and sound assets may be distributed to guests?

<!-- Run history -->
