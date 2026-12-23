# Feature Specification — Offline MIDI karaoke for installed QueueMic apps

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 |
| Feature Name | Offline MIDI karaoke for installed QueueMic apps |
| Created Date | 2026-12-21 |
| Specification Version | 1.1 |
| Status | In Review |

---

## 1. Overview

- **What is being built:** Installed Android and iOS apps host and join offline karaoke rooms. A laptop or PC on the same Wi-Fi runs the API, Reverb and MIDI library.
- **Problem it solves:** A downloaded MIDI library cannot drive the existing YouTube player without internet.
- **Why this feature exists:** Anyone on the same Wi-Fi can queue songs and follow the host without copying the library.

---

## 2. Objective

### Main Goals

1. Prepare the supplied 47,997 files locally and report actual playable coverage.
2. Share one playback timeline across installed mobile hosts and guests.

### Expected Outcome

With the internet disconnected, a guest using the installed app joins the LAN room, queues a song and follows highlighted lyrics silently or turns on audio.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Role parity | Android→Android, Android→iOS, iOS→Android and iOS→iOS pass | MT-02 |
| SC-02 | Library accounting | Every input classified once, missing lyrics counted separately | MT-01 |
| SC-03 | Synchronization | p95 position difference ≤500 ms after settling | MT-03 |

---

## 3. Background and Motivation

- **Current limitation:** Both existing players expect video identifiers. Cached search results provide no offline accompaniment.
- **Business or technical reason:** The user has local backing tracks and needs independent guest devices in venues without WAN.
- **Why this solution is needed:** Serving the library from one PC allows both host and guests to use the installed app without copying the catalog or relying on public services.

---

## 4. Scope

### Included

- Dedicated PC deployment, offline import, LAN entry, shared catalog, queue, timed lyrics, optional guest sound, controls, reconnect and online regression coverage.

### Not Included

- Web stays online-only. No offline web build, browser join, LAN web interface, remote WebView room or public MIDI catalog. This supersedes the web parity requirement in context v1.
- No desktop client exists in this workspace. The PC is a service host only. A future desktop client requires separate scope.

- Phone-only serving, automatic hotspot management and Bluetooth networking. The user chose a PC on Wi-Fi.
- Automatic switching of an active YouTube room, cloud replication, raw MIDI downloads, key changes, scoring and background video. Each needs separate product and media decisions.
- Sample-accurate speaker alignment or guaranteed background execution. Measure foreground media position and restore on resume.

---

## 5. User Flow

### Flow 1 — Prepare library (Operator)

**Entry point:** PC console

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Run import preview and check projected space | Read filenames, events and durations | Counts and space estimate |
| 2 | Run import then start local services | Publish valid tracks and serve LAN site | Room creation available |

**Failure paths:**

- Step 2. Invalid renderer or low space stops publication and reports affected numbers.

### Flow 2 — Start and join (Host and guest)

**Entry point:** Installed app → Offline

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Create a room with the existing form | Issue host membership and display LAN QR | Host controls visible |
| 2 | Scan with the installed app or enter the code and nickname manually | Validate code and join | Guest sees queue, muted by default |

**Failure paths:**

- Step 2. Foreign QR shows Invalid local room link. On network error show Retry and preserve typed code.

### Flow 3 — Queue and play (Member and host)

**Entry point:** Room search

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Search and tap Add | Submit one queue intent and refresh members | One pending entry |
| 2 | Host starts, pauses, seeks or skips | Apply new anchor and matching cues | Guests follow without tapping Play |

**Failure paths:**

- Step 2. Missing media pauses playback. Offer Retry or Skip.

### Flow 4 — Listen and recover (Guest)

**Entry point:** Player

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enable audio, then mute | Align to host then release audio | Only local sound changes |
| 2 | Rejoin network or foreground app | Refresh authoritative snapshot | Return to current cue |

**Failure paths:**

- Step 2. Expired membership clears credentials and opens Join.

---

## 6. Functional Requirements

### FR-01 — Local access

- **Requirement ID:** FR-01
- **Description:** Choose Offline on the installed app home screen while connected to the same Wi-Fi as the PC.
- **Expected Behavior:** Create or join through existing app forms. Display QM-LAN:ABC123 for code ABC123 as an in-app QR payload, without any URL, credential or server address. Accept manual six-character codes. Show “Local server unavailable” and Retry on connection failure. Never fall back to cloud.
- **Verified by:** AC-01

### FR-02 — Library preparation

- **Requirement ID:** FR-02
- **Description:** Scan the configured directory, validate and render tracks locally, then publish only playable results.
- **Expected Behavior:** Report counts for scanned, published, unchanged, rejected and missing lyrics. Never edit originals.
- **Verified by:** AC-02, AC-09, AC-11

### FR-03 — Search and queue

- **Requirement ID:** FR-03
- **Description:** Show song number, title and artist.
- **Expected Behavior:** Search by six-digit number or case-insensitive text. Show “No local songs found” for empty results. Use one idempotency key per enqueue intent and show the resulting queue on every device.
- **Verified by:** AC-03, AC-04

### FR-04 — Host transport

- **Requirement ID:** FR-04
- **Description:** Load the current local backing track and show timed lyrics.
- **Expected Behavior:** Report buffering until playback actually starts. Host play, pause, seek, skip and natural end drive the room. Failed media stays paused with Retry and Skip.
- **Verified by:** AC-05, AC-07, AC-09, AC-11

### FR-05 — Guest listening

- **Requirement ID:** FR-05
- **Description:** Each new guest session starts muted with lyrics and progress.
- **Expected Behavior:** Enable audio joins the current position after a gesture. Mute affects that device alone. Keep opt-in across songs in the same mounted room. Reset on exit or reload.
- **Verified by:** AC-06, AC-07

### FR-06 — Follow the host

- **Requirement ID:** FR-06
- **Description:** Use one server-relative timeline for progress, active lyric and optional audio.
- **Expected Behavior:** Pause freezes all three. Seek works in both directions. Skip cancels prior media and highlights. Guests never advance the queue on local end.
- **Verified by:** AC-05, AC-06, AC-08

### FR-07 — Recovery

- **Requirement ID:** FR-07
- **Description:** On link loss silence guest audio, freeze progress and show “Reconnecting…”.
- **Expected Behavior:** On resume or reconnect refresh the authoritative room, queue, clock and playback before resuming. Invalid membership returns to Join.
- **Verified by:** AC-08

### FR-08 — Installed clients only

- **Requirement ID:** FR-08
- **Description:** Only installed Android and iOS apps expose Offline for host and guest. The PC serves data and sound, without a user interface for hosting or joining.
- **Expected Behavior:** Share one native MIDI player between host and guest. Keep the online client, room credentials and subscriptions separate. On exit stop sound, clear local credentials and disconnect private channels. Require fresh membership after a mode switch.
- **Verified by:** AC-01, AC-10

### FR-09 — Preserve online rooms

- **Requirement ID:** FR-09
- **Description:** Web only serves online YouTube rooms. Preserve existing online search, playback and guest permissions on web and app.
- **Expected Behavior:** The local deployment never needs public media, fonts, API or sockets during a room.
- **Verified by:** AC-01, AC-10

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Private room media and isolated credentials | Zero unauthorized media bytes, token transfers or external QR navigations |
| NFR-02 | Performance | Foreground on LAN with RTT ≤50 ms, measured after 2 s of stable playback | p95 search and position error each ≤500 ms, AC-03 and AC-05 |
| NFR-03 | Scalability | One PC, 47,997 rows, ten clients | 100 searches without failure over 5 min |
| NFR-04 | Maintainability | One native LAN player, no offline web changes | Both mobile roles use one implementation. Zero new offline routes, assets or mode switches in web. |
| NFR-05 | Reliability | Recover and deduplicate | One queue entry per intent, no partial publications, converge within 2 s after snapshot and clock refresh |

---

## 8. Technical Design

### Architecture

- **Where it fits:** The PC serves Laravel, a dedicated database, cache and Reverb on a trusted LAN HTTPS/WSS origin. Resolve the hostname without WAN. Expose only the API and socket paths, no SPA or browser join page. Reject browser clients on the MIDI deployment as specified in §13.
- **Pattern followed:** Existing room middleware, queries, actions and private broadcasts in backend/routes/api.php:40–64. The installed app selects the server before login and reuses native room screens and stores. Both modes have independent session lifetimes.

| Component | Status | Path |
| --- | --- | --- |
| karaoke | Extended | backend/config/karaoke.php |
| offline | New | backend/docs/offline.md |
| ImportMidi | New | backend/app/Console/Commands/ImportMidi.php |
| MidiKaraokeProvider | New | backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php |
| MidiCatalogTest | New | backend/tests/Feature/MidiCatalogTest.php |
| SearchKaraokeSongsQuery | Extended | backend/app/Queries/Song/SearchKaraokeSongsQuery.php |
| CleanupInactiveRoomsAction | Extended | backend/app/Actions/Room/CleanupInactiveRoomsAction.php |
| AddQueueRequest | Extended | backend/app/Http/Requests/V1/AddQueueRequest.php |
| MidiRenderer | New | backend/app/Services/KaraokeProvider/MidiRenderer.php |
| MidiRenderTest | New | backend/tests/Feature/MidiRenderTest.php |
| app | Extended | backend/bootstrap/app.php |
| midi | New | backend/routes/midi.php |
| MidiController | New | backend/app/Http/Controllers/Api/V1/MidiController.php |
| MidiMediaTest | New | backend/tests/Feature/MidiMediaTest.php |
| Room routes | Reused | backend/routes/api.php |
| Song | Reused | backend/app/Models/Song.php |
| Playback reports | Reused | backend/app/Actions/Playback/UpdatePlaybackStateAction.php |
| Snapshot | Reused | backend/app/Queries/Queue/GetCurrentPlayingQuery.php |
| Membership | Reused | backend/app/Http/Middleware/EnsureRoomMember.php |
| Queue insert | Reused | backend/app/Actions/Queue/AddSongToQueueAction.php |
| RequireMidiApp | New | backend/app/Http/Middleware/RequireMidiApp.php |
| MidiAppTest | New | backend/tests/Feature/MidiAppTest.php |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| HomeScreen | mobapp/src/screens/HomeScreen.tsx | Extended | Select Online or Offline on native devices |
| CreateRoomScreen | mobapp/src/screens/CreateRoomScreen.tsx | Extended | Create a room in the chosen mode |
| JoinRoomScreen | mobapp/src/screens/JoinRoomScreen.tsx | Extended | Join in-app and preserve code on failure |
| QRCodeModal | mobapp/src/components/room/QRCodeModal.tsx | Extended | Show an app-only code payload |
| QRScannerModal | mobapp/src/components/room/QRScannerModal.tsx | Extended | Validate raw payload before extracting code |
| offlineRoom | mobapp/src/utils/offlineRoom.cjs | New | Parse LAN codes and reject URLs |
| offlineRoom | mobapp/__tests__/offlineRoom.test.cjs | New | Node tests for strict parsing and mode selection |
| useOfflineStore | mobapp/src/store/useOfflineStore.ts | New | Isolate LAN origin and in-memory membership |
| roomTransport | mobapp/src/api/roomTransport.ts | New | Select isolated LAN or existing online client per room |
| roomApi | mobapp/src/api/roomApi.ts | Extended | Route create, join and membership to selected service |
| echo | mobapp/src/services/echo.ts | Extended | Separate LAN broadcast configuration and channel authorization |
| serverClock | mobapp/src/services/serverClock.ts | Extended | Measure selected PC clock and invalidate old offsets |
| app | mobapp/app.json | Extended | Local network and camera permissions |
| index | mobapp/src/types/index.ts | Extended | Represent MIDI sources |
| normalizer | mobapp/src/utils/normalizer.ts | Extended | Preserve song number without public image fallback |
| SongSearchScreen | mobapp/src/screens/SongSearchScreen.tsx | Extended | Search by number, title or artist |
| songApi | mobapp/src/api/songApi.ts | Extended | Select local catalog in offline rooms |
| queueApi | mobapp/src/api/queueApi.ts | Extended | Reuse queue intent keys with selected transport |
| package | mobapp/package.json | Extended | Declare Expo-compatible native audio playback dependency |
| package-lock | mobapp/package-lock.json | Extended | Lock native audio dependency |
| midiApi | mobapp/src/api/midiApi.ts | New | Fetch authenticated cues and current audio only |
| MidiPlayer | mobapp/src/components/player/MidiPlayer.tsx | New | Shared native host and guest transport and lyric view |
| midiTimeline | mobapp/src/utils/midiTimeline.cjs | New | Compute cue and drift from clock anchors |
| midiTimeline | mobapp/__tests__/midiTimeline.test.cjs | New | Node timing and lifecycle tests |
| playbackApi | mobapp/src/api/playbackApi.ts | Extended | Send transport reports to the active server |
| useEchoRoom | mobapp/src/hooks/useEchoRoom.ts | Extended | Reject stale events and refresh on reconnect |
| HostPlayerScreen | mobapp/src/screens/HostPlayerScreen.tsx | Extended | Select native LAN player or existing online player |
| GuestRoomScreen | mobapp/src/screens/GuestRoomScreen.tsx | Extended | Muted lyric follower with local audio switch |
| offlineSession | mobapp/__tests__/offlineSession.test.cjs | New | Regression tests for mode changes, reconnect and isolated credentials |
| HostVideoPlayer | mobapp/src/components/player/HostVideoPlayer.tsx | Reused | Online video only |
| Playback store | mobapp/src/store/usePlaybackStore.ts | Reused | Guest timeline anchors |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Mode | useOfflineStore | online or offline, trusted origin and connection generation | Select on Home before create or join. No in-room switching. |
| Membership | useOfflineStore | transient room, member, role and token scoped to origin | Reset on leave, expiry or restart. Never persist in online history. |
| Timeline | Native playback store | item, state, server-relative position and age | Snapshot, host report, seek or skip |
| Sound | MidiPlayer | current item, native playback handle, listening, cues | Release on leave, mute or item change. Keep lyrics active when muted. |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Enter | POST /rooms or /rooms/join | Disable submit | Existing host or guest view | Keep input and show server message |
| Search | GET /songs/search | Searching… | List or empty state | Retry |
| Add | POST /rooms/{code}/queue | Disable Add | Refresh queue | Reuse same key after ambiguous timeout |
| Item change | GET cues and authorized audio as needed | Preparing song… | Show timed text and enable controls | FR-04 |
| Reconnect | GET /time, /rooms/{code}, queue and playback | Reconnecting… | Replace snapshot then resume | FR-07 |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| POST | /rooms, /rooms/join | Existing unnamed | RoomController store, join | Existing version guard |
| GET | /songs/search | Existing unnamed | SongController search | Member, existing search throttle |
| POST | /rooms/{code}/queue | Existing unnamed | QueueController store | Member |
| GET | /time, /rooms/{code}/playback | Existing unnamed | PlaybackController clock, show | Public time, member playback |
| POST | /rooms/{code}/playback/{state,next,skip} | Existing unnamed | PlaybackController updateState, next, skip | Existing playback control |
| GET | /rooms/{code}/midi/{item}/cues | New unnamed | MidiController cues | Current item, member |
| GET | /rooms/{code}/midi/{item}/audio | New unnamed | MidiController audio | Current item, member |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| ImportMidi | backend/app/Console/Commands/ImportMidi.php | New | Index private MIDI files |
| MidiKaraokeProvider | backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php | New | Index private MIDI files |
| SearchKaraokeSongsQuery | backend/app/Queries/Song/SearchKaraokeSongsQuery.php | Extended | Isolate search and queue |
| CleanupInactiveRoomsAction | backend/app/Actions/Room/CleanupInactiveRoomsAction.php | Extended | Isolate search and queue |
| AddQueueRequest | backend/app/Http/Requests/V1/AddQueueRequest.php | Extended | Isolate search and queue |
| MidiRenderer | backend/app/Services/KaraokeProvider/MidiRenderer.php | New | Prepare local audio |
| MidiController | backend/app/Http/Controllers/Api/V1/MidiController.php | New | Serve current media |

**Request / response contract** — All relative routes use /api/v1. Reuse the existing room form payloads and token response. New GETs take a bearer header, no body and a positive queue item ID. Example GET /api/v1/rooms/ABC123/midi/17/cues

```jsonc
// Request path parameters
{"code":"ABC123","item":17}
```

```jsonc
// 200 Success
{"success":true,"data":{"queue_item_id":17,"duration_ms":90000,"cues":[{"at_ms":12000,"text":"Hello","line":1}]}}
```

```jsonc
// 404 Error
{"success":false,"code":"ITEM_NOT_CURRENT","message":"Song is no longer playing.","errors":{}}
```

- Audio returns 200 audio/mpeg with Content-Length. Fetch the complete compressed current track through an authenticated native download into a private temporary file only for host or opted-in guest. Both endpoints send Cache-Control private, no-store. Missing assets return 503 MEDIA_UNAVAILABLE “Local media unavailable.”, throttled requests 429 TOO_MANY_REQUESTS “Try again later.” using the same error envelope.
- GET /songs/search?room_code=ABC123&q=000001&limit=20 returns 200 success true and data array of id, external_video_id (“midi:000001”), source_provider (“midi”), title, artist, duration_seconds, duration_formatted, thumbnail_url (local artwork or data URI). Blank query lists available tracks by number. Numeric input of six digits matches the number exactly. Otherwise match literal substrings, then sort by number. Keep existing validation. POST queue accepts song_id, optional singer_name and Idempotency-Key. Preserve 201 success true, data and “Song added to queue.” for first insert.
- POST state uses state, current_time_seconds, queue_item_id and position_at_ms from /time. Preserve existing playback.state_changed event fields. GET playback returns success true with data null or current item including id, song, playback_state, current_time_seconds and position_age_ms.

**Processing logic**

1. New command php artisan midi:import --dry-run inspects the configured private root, no writes. Parse six-digit filenames followed by “ - title - artist.mid”, preferring embedded @t and @s labels. Reject path escapes, unreadable files, duplicate numbers in the scan (reject all colliding files), files over 2 MiB, invalid lengths, unsupported SMPTE or format 2 and durations outside 1–900 s. Decode format 0/1 PPQN, running status and tempo changes from all tracks with initial 500000 µs per quarter. Sort lyric events FF 05 stably, convert ticks to cumulative ms, decode UTF-8 with Windows-1252 fallback, split line controls and discard metadata. Empty cues show “Lyrics unavailable”.
2. Estimate MP3 bytes at 128 kbps plus 1 GiB reserve and one temporary WAV. Actual import uses fixed argument arrays for local FluidSynth with configured SoundFont then FFmpeg, 120 s per process, one track at a time. Verify output decodes and duration differs by ≤250 ms after trimming synthesis tail. Key private assets by content, sound bank and renderer version. Publish via atomic rename then upsert by external_video_id. Skip unchanged complete results. Stage failures preserve the prior version and report a nonzero exit. A complete scan marks missing sources unavailable. Never prune on interrupted scans. Import outside active rooms.
3. Enable MIDI only on the isolated deployment. Bypass YouTube and online caches, filter unavailable rows and protect imports from idle cleanup. Authorize current item against room, source and membership before reading private files. Serve escaped plain cue text only. Queue and playback continue through existing actions.
4. Subscribe before fetching snapshot. Discard older responses by item and request generation. For playing snapshots add position_age_ms to the stored seconds. Events replace this estimate with position plus elapsed local time from the converted anchor. Freeze paused or buffering positions, clamp to duration, highlight the latest cue at or before position and display its line plus the next. Before first cue show the upcoming line without highlight. Host reports actual position on transitions and every 2 s while playing. Set LAN broadcast window to 1 s. Compare every 250 ms and seek opted-in audio when error exceeds 250 ms. Ignore old anchors. On ambiguous ordering refresh the current item.
5. Guest audio must never delay lyrics. After loading re-read the current anchor before playing. On autoplay refusal offer “Tap to enable audio”. Stop and dispose media on leave, replacement or link loss. Retry read failures after 1, 2, 4 then 8 s maximum, one request per resource, timeout 5 s for JSON and 60 s for audio. Do not replay transport mutations. Refresh after uncertainty. Host recovery starts paused until explicit Play if the prior audio session was lost.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| songs | Reused | Local identities and private render manifest |
| rooms | Reused | Room scope |
| karaoke_queue | Reused | Ordered requests |
| playback_sessions | Reused | Current state per room |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| songs.external_video_id | varchar(100) | No | None | Unique | Reused with midi:NNNNNN |
| songs.source_provider | varchar(50) | No | youtube | Existing | Reused with midi |
| songs.metadata_payload | JSON | Yes | null | Existing | New keys asset_key, available, has_lyrics, duration_ms. Exclude from public payloads |

**Relationships:** Existing karaoke_queue.song_id → songs.id and unique playback_sessions.room_id → rooms.id.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| None | Reuse current schema | Restore isolated catalog backup |

**Data backfill / seed:** Local import only. Never seed the online database.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| Local Reverb | Room events | WSS | Existing private channel | FR-07 and read retry above | Refresh snapshots |
| Local rendering binaries | Prepare MP3 | CLI | OS file access | 120 s each, manual rerun | Keep prior version |

---

## 9. Implementation Plan

Defined in [`plan.md`](plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, FR-08, FR-09, NFR-04 | WAN disconnected, PC online on LAN and two installed apps | Create and join by scanner and manual code in each SC-01 pairing | Both see the same queue. QR decodes to QM-LAN:ABC123 for room ABC123. No public room traffic. Unavailable PC shows Local server unavailable and Retry. |
| AC-02 | FR-02, NFR-05 | Five fixtures numbered 000001, 000002 without lyrics, two 000003 and one invalid 000004 | Import twice then run cleanup after eight idle days | First run publishes two, rejects three, counts one missing lyric. Second reports two unchanged. Same IDs survive cleanup, originals byte-identical. |
| AC-03 | FR-03, NFR-02, NFR-03 | 47,997 indexed fixtures including 000001 Trust in Me by Francesca Beghe | Ten clients each send ten spaced searches over five minutes including 000001, trust, BEGHE and zzznomatch | First three include 000001, last shows No local songs found. Search p95 ≤500 ms, no errors. One-character q returns 422. |
| AC-04 | FR-03, NFR-05 | Two members with an empty pending queue | Double tap then replay one key, enqueue another song concurrently with a distinct key | Exactly two distinct pending entries, identical order on both clients after refresh. Unavailable song ID returns 422 without insertion. |
| AC-05 | FR-04, FR-06, NFR-02 | Two playable songs, cue at 12 s, default controls | Play, pause at 12 s for 5 s, seek to 30 then 5, skip and let next end | Matching cue and frozen pause, both seeks converge, no old lyrics after skip, end advances once. Guest timeline p95 error ≤500 ms across 60 one-second samples after settling. |
| AC-06 | FR-05, FR-06, NFR-04 | Two new guests, host at 30 s | Enable one guest, mute again, reload and simulate blocked audio | Both start silent with moving lyrics. Only opted-in guest plays within 500 ms of host position after settling. Reload restores mute. Block shows Tap to enable audio. No host state writes. |
| AC-07 | FR-04, FR-05, NFR-01 | Active room and another room | Request cues/audio without token, with other token, with stale item and try default guest pause | 401 UNAUTHENTICATED, 403 INVALID_SESSION, 404 ITEM_NOT_CURRENT and 403 HOST_PERMISSION_REQUIRED respectively. No media bytes or state mutation. |
| AC-08 | FR-07, FR-06, NFR-05 | Guest disconnected for 10 s | Skip while absent, inject old item event and restore LAN, then repeat after session expiry | Reconnecting… displays while offline. Current item and cue within 2 s of successful snapshot and clock refresh. Old item ignored. Expired session shows Join. |
| AC-09 | FR-04, FR-02, NFR-05 | Valid instrumental then missing MP3 | Start each and retry missing file | Instrumental shows Lyrics unavailable and progress. Missing MP3 returns 503 MEDIA_UNAVAILABLE, pauses host and offers Retry and Skip without automatic advancement. |
| AC-10 | FR-09, FR-08, NFR-04, NFR-01 | Online web and app, separate MIDI server | Play YouTube, scan an HTTPS link in Offline and request LAN room creation as web | Online search, controls and playback work. Web has no Offline option. App shows Invalid local room link. PC returns 403 APP_REQUIRED and no room token. GET /join returns 404. |
| AC-11 | FR-02, FR-04, NFR-01, NFR-05 | Renderer fails or disk reaches reserve during import | Run import and probe disabled media route on online installation | Nonzero exit, no partial file served, prior playable version retained. Disabled route returns 404. |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | q=x or malformed track | 422 for search, import rejects malformed file | AC-02, AC-03 |
| EC-02 | Empty data | No hits or lyrics | Show respective FR-03 or §8 text | AC-03, AC-09 |
| EC-03 | Permission | Foreign room or URL | Reject before opening media or navigation | AC-07, AC-10 |
| EC-04 | Failure | Disk full, lost LAN or missing audio | Keep prior version, refresh or pause as applicable | AC-08, AC-09, AC-11 |
| EC-05 | Unexpected behavior | Double tap, competing enqueue or delayed skip event | Deduplicate by key and discard obsolete item | AC-04, AC-08 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| MIDI parser and renderer | Tempo change at tick 480 with PPQN 480 from 500000 to 1000000 gives 1500 ms at tick 960. Test corrupt data and cleanup. | AC-02, AC-09, AC-11 |
| MidiPlayer and URL validation | Controlled clocks, foreign host, mute, seek and stale completion | AC-05, AC-06, AC-08, AC-10 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Library and queue | Disposable DB, synthetic tracks and two tokens | Search, retry and cleanup outcomes | AC-02, AC-03, AC-04 |
| Media and events | Two rooms and disabled deployment | Denials, silence, reconnect and unavailable files | AC-07, AC-08, AC-09, AC-11 |
| Entry and online regression | Installed app, web and dedicated PC | Isolated credentials, web stays online and LAN rejects web | AC-01, AC-10 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Private test root and backup | Preview real library. Render a representative subset twice, test low space on isolated fixtures, then reconcile full scan counts. | SC-02 and no original changes | AC-02, AC-09, AC-11 |
| MT-02 | WAN off, PC, installed Android and iOS apps | Exercise all four SC-01 pairings. Create, scan, enter a code, search, enqueue, rotate and inspect network. | Same queue, LAN traffic only, accessible controls | AC-01, AC-04 |
| MT-03 | Two guests for each pairing | Run AC-05 and AC-06. Record device, RTT and timestamped positions against host. Repeat with blocked audio. | SC-03, silent default and isolated opt-in | AC-05, AC-06 |
| MT-04 | Ten LAN clients and two rooms | Run AC-03 load, AC-07 denials, background and reconnect across a skip. | Meet budgets and restore current cue | AC-03, AC-07, AC-08 |
| MT-05 | Existing online web and app plus LAN deployment | Play YouTube online. Try foreign QR, browser LAN requests and disabled media. Exit LAN and join online. | AC-10 responses, no lingering audio, sockets or shared tokens. Disabled route returns 404. | AC-10, AC-11 |

**Test command:** Run php artisan test on isolated SQLite in backend. In mobapp run node --test __tests__/offlineRoom.test.cjs __tests__/midiTimeline.test.cjs __tests__/offlineSession.test.cjs, npm run typecheck and npm run lint. Web is a read-only online regression target.

---

## 13. Security Considerations

### Authentication

- On the dedicated LAN deployment only, check X-Platform android or ios before API handlers, including room creation, join, search, playback, media and channel authorization. Missing or web platform returns 403 with success false, code APP_REQUIRED, message “Use the installed QueueMic app.” and empty errors object. Do not permit browser CORS on that deployment. A platform header is a client compatibility check. It cannot prove installation. Continue to require room membership and role authorization. Keep online rules unchanged.

- Reuse bearer room membership and private broadcast authorization. Missing token returns 401 UNAUTHENTICATED “Authentication token required.” Wrong room returns 403 INVALID_SESSION “Invalid session or member not in this room.”

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Host | Existing transport and current room media | 404 ITEM_NOT_CURRENT on stale item |
| Guest | Current media, queue per room permissions, local volume | Default transport denial 403 HOST_PERMISSION_REQUIRED “Only the room host can control playback”. Retain existing explicit guest-control setting. |
| Operator | Import from PC console | No HTTP import route, 404 |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| QR | Whole payload must match ^QM-LAN:[A-Z0-9]{6}$. Only scan in Offline. Reject URLs and extra text. Camera denial permits manual entry. | Invalid local room link |
| room_code, item | Normalize typed code to six uppercase alphanumerics. Positive integer item scoped to current room. | 422 on invalid join, 404 on malformed media path |
| q, limit | Blank or 2–100 characters, limit 1–50 default 20 | 422 field errors |
| song_id, singer_name, Idempotency-Key | Available local ID, optional name ≤50, 8–64 alphanumerics or hyphens per intent | 422 field errors |
| state, position | playing, paused, buffering or stopped. Seconds ≥0, position_at_ms nonnegative integer. | 422 field errors |

### Data Protection

- **Sensitive fields:** Bearer tokens, filesystem paths and private assets.
- **Exposure rules:** Keep token and asset paths out of logs, links, QR and queue payloads. Render lyrics literally. Use OS certificate checks and only the configured HTTPS/WSS endpoint. Clean temporary audio files on exit, failed playback and startup.
- **Write protection:** Use only validated fields, fixed executable paths and normalized paths beneath configured roots. Keep originals read-only.

### API Security

- **Object access (IDOR):** Verify active membership, current queue item and MIDI source together. Never accept a media filename from clients.
- **Mass assignment:** Only the importer sets private metadata. Keep existing room authorization on mutations.
- **Rate limits:** Preserve song-search throttle. New media reads share 60 requests per member per minute. Respect Retry-After on 429.

---

## 14. Implementation Notes

- **Conventions to follow:** Existing room API, private events and React component tests. Confirm runtime routes before implementation.
- **Do not change:** existing online room routes in `backend/routes/api.php` (only the standalone starter-pack `POST /api/v1/offline-library/cloud` route defined in `spec-standalone-offline.md` v1.2 is added), historical songs migration, both `src/api/client.ts` files, `YouTubeKaraokeProvider.php` or online playback semantics.
- **Known pitfalls:** Context v1 and the original deployment guide describe superseded web integration. No LAN traffic may go through the public API client. Scope late responses and socket callbacks to their connection generation. The existing QR parser accepts web links, so select the strict LAN parser before any general URL handling.
- **Config / environment:** MIDI_ENABLED=false by default. Configure MIDI_ROOT, MIDI_CACHE_DIR, MIDI_SOUNDFONT, MIDI_SYNTH_BIN, MIDI_FFMPEG_BIN and existing local Reverb settings on PC. EXPO_PUBLIC_LAN_ORIGIN selects the trusted PC HTTPS origin in the installed app. Do not change the public web build or online API defaults.
- **Deployment / rollback:** Back up private storage, provision LAN API and WSS, inspect dry-run space, import and install matching mobile builds. Drain rooms, roll back mobile, disable local routes and restore matching DB and assets to recover.
- **Review findings:**
  - `verify v1 #4` — `songs.metadata_payload` must be hidden from public/queue payloads (`Song::$hidden`) → fixed 2026-12-22
  - `verify v1 #5` — `SongController::search` must omit `meta` when `MIDI_ENABLED=false` to preserve online response shape → fixed 2026-12-22
  - `verify v1 #8` — `backend/phpunit.xml` must pin `MIDI_ENABLED=false` so tests stay isolated from `.env` → fixed 2026-12-22
  - `verify v3 #1` — `StandaloneMidiSound` in `MidiPlayer.tsx` must derive `loaded` from `loadedUri === uri` instead of calling `setLoaded(false)` synchronously inside `useEffect` (`react-hooks/set-state-in-effect`) → fixed 2026-12-23

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Laptop/PC runs server and library. Only installed mobile apps host and join. Web remains online-only. | Client architecture changes | User, revised scope |
| A-02 | Guests start muted and may enable audio. | Guest flow changes | User |
| A-03 | Operator has rights to use and locally render library and SoundFont, enough storage, trusted DNS/TLS and reachable LAN peers. | Provision before use or revise deployment | Unconfirmed |
| A-04 | Parser scan found 47,965 readable files among 47,997 including 32 without lyric cues. Approximate MP3 output 170 GB before reserve. Rendering coverage is unverified. | Check available space, renderer and import report | Read-only scan, 2026-12-21 |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Reuse native app screens with one native audio player for both roles | PC-hosted browser or embedded web room | Installed app only, no web deployment or offline web code |
| D-02 | Pre-render private MP3 and cue files with a local SoundFont | Client synthesis or rendering on first play | Consistent backing sound and predictable start at the cost of import time and disk space |
| D-04 | Use expo-audio and expo-file-system for native audio and private file cache, with cue timing in shared app logic | Duplicate host and guest players | Single clock and explicit control over lifecycle and mute |
| D-03 | Use dedicated LAN installation with a configured trusted origin | Mixed online and local storage on one deployment | Reuse existing endpoints and avoid coupling PC files to public rooms |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| N/A | None outstanding | N/A | None |

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-12-21 | Initial | Created specification | — | All |
| 1.1 | 2026-12-21 | Major | Restrict offline rooms to installed apps | User retained PC server and library, removed offline web and deferred desktop | §§1–8, 10–15 |
| 1.1 | 2026-12-21 | Consolidation | Merged ex-T00005 and ex-T00006 under T00004 | User requested all offline work live under T00004: [spec-background-video.md](spec-background-video.md) and [spec-standalone-offline.md](spec-standalone-offline.md) | §16 |
| 1.1 | 2026-12-22 | Minor | Added shipped PC-LAN enhancements: (1) On-demand MIDI rendering + 2 GB LRU cache (`MIDI_CACHE_MAX_MB`) + fast index-only `midi:import` default (`--render` optional) + serialized `midi:prepare` lock (`MidiRenderer`, `PrepareMidiSong`, `ImportMidi`, `AddSongToQueueAction`); (2) Search Karaoke Catalog upgrade (multi-word, flexible song #, `field`, `filter`, `is_cached`, infinite-scroll pagination) + 4 Queue bug fixes (`GetRoomQueueQuery`, `useQueueStore`, `SongSearchModal`, `SongSearchResultItem`) + `VirtualizedList` memoization; (3) Offline room reload persistence (`offlinePersistence.ts`), two-way auto-landscape fullscreen (`useAutoLandscapeFullscreen.ts`), Online-parity standby/HUD, and `SongThumbnail` gradient badges | Keeps spec aligned with all shipped code under T00004 | §§4, 8, 12, 14, 16 |
| 1.1 | 2026-12-22 | Minor | Review findings recorded — `/webkit-fix T00004 --verify` (run v1): #4, #5, #8 | Keeps implementation notes aligned with closed verification findings | §14 |
| 1.1 | 2026-12-23 | Minor | Review findings recorded — `/webkit-fix T00004 --verify` (run v3): #1 | Keeps implementation notes aligned with closed verification finding | §14 |
| 1.1 | 2026-12-23 | Minor | Carved out `POST /api/v1/offline-library/cloud` in `backend/routes/api.php` from the §14 Do-not-change note (preserving all existing online room routes) | Aligns with `spec-standalone-offline.md` v1.2 R2 Cloud Library Starter Pack per `verify.md` v3 §7 | §14, §16 |