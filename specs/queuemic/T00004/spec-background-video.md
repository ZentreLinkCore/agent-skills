# Feature Specification — Background video stage for offline MIDI karaoke

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 (sub-spec: Background video stage, ex-T00005) |
| Feature Name | Background video stage for offline MIDI karaoke |
| Created Date | 2026-12-21 |
| Specification Version | 1.0 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** A muted, looping background video stage behind offline MIDI karaoke lyrics in the installed mobile apps, streamed from a local PC video folder over LAN.
- **Problem it solves:** Offline MIDI rooms built in T00004 display lyrics over a flat dark `#101028` background instead of full-motion karaoke visuals like SongHub.
- **Why this feature exists:** Hosts and guests using QueueMic offline gain a familiar KTV visual stage while allowing the PC operator to add or swap `.mp4` clips without rebuilding the apps.

---

## 2. Objective

### Main Goals

1. Serve read-only local `.mp4` background clips from the LAN PC to authenticated room members with HTTP byte-range streaming.
2. Render a muted, looping video layer behind timed MIDI lyrics on both Host and Guest screens with high-contrast lyric legibility, automatic per-song clip cycling, Host manual clip switching, and a Guest local off switch.
3. Keep audio playback and timed lyric synchronization completely decoupled from background video availability or load failures.

### Expected Outcome

When the PC operator configures `MIDI_VIDEO_ROOT` with one or more `.mp4` clips, Host and Guest mobile apps in an offline MIDI room display muted looping background video behind a translucent dark scrim and lyrics, cycle to a different clip on each new song, let the Host tap **Next BG** to switch clips immediately, and let any Guest toggle background video off locally without affecting audio, lyrics, or other devices.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Lyric and audio non-regression | 0 ms audio/lyric block when video folder is empty, missing, or returns 5xx | Automated tests + MT-03 |
| SC-02 | Host and Guest parity | Both roles play muted looping LAN video behind readable lyrics; Guest toggle works locally only | MT-01, MT-02 |
| SC-03 | Clip switching reliability | Automatic switch on song change picks a different clip when ≥2 clips exist; Host **Next BG** switches within 1 s | Automated unit test + MT-01 |
| SC-04 | Online isolation | Zero changes to `web/` and online YouTube playback; background routes return 404 when `MIDI_ENABLED=false` | Automated feature test + MT-04 |

---

## 3. Background and Motivation

- **Current limitation:** `mobapp/src/components/player/MidiPlayer.tsx` renders lyrics over a solid `#101028` container (`styles.panel`), and `backend/routes/midi.php` serves only `/cues` and `/audio` endpoints.
- **Business or technical reason:** T00004 explicitly deferred background video to separate product and media decisions. Operators already maintain local karaoke video folders on the PC (such as SongHub video packs) and want to update clips by dropping `.mp4` files into a folder without publishing new mobile builds.
- **Why this solution is needed:** Streaming authenticated `.mp4` clips over the existing LAN HTTPS origin keeps mobile app binaries small, supports instant operator clip changes, and reuses T00004 room auth and `RequireMidiApp` boundaries.

---

## 4. Scope

### Included

- Optional `MIDI_VIDEO_ROOT` PC server configuration in `backend/config/karaoke.php` and documentation in `backend/docs/offline.md`.
- Authenticated LAN endpoints in `backend/routes/midi.php` and `backend/app/Http/Controllers/Api/V1/MidiController.php` to list and range-stream local `.mp4` clips.
- Native looping muted video background layer inside `mobapp/src/components/player/MidiPlayer.tsx` using `expo-video`, behind a dark contrast scrim and existing lyrics.
- Deterministic automatic clip cycling per song (`queueItemId`), Host-only **Next BG** manual switch button, and Guest-only local **BG Video** on/off toggle.
- Pure clip-selection module and Node unit tests (`mobapp/src/utils/midiBackground.cjs`, `mobapp/__tests__/midiBackground.test.cjs`) plus Laravel feature tests (`backend/tests/Feature/MidiBackgroundTest.php`).

### Not Included

- Web offline background video — `web/` remains online-only per T00004.
- Synchronized video frame alignment across Host and Guest — background visuals are ambient loops; only audio and lyrics synchronize across devices.
- Host-broadcasted background selection to Guests — Host **Next BG** switches the Host display locally without adding broadcast traffic or DB columns.
- Video transcoding, thumbnail generation, or upload UI — operators place ready-to-play H.264/AAC or silent H.264 `.mp4` files directly into `MIDI_VIDEO_ROOT`.
- Non-MP4 container formats (`.mkv`, `.avi`, `.webm`, `.mov`) — `.mp4` provides consistent hardware decoding on both Android and iOS.
- Bundling video files inside the mobile APK/IPA — clips live on the PC so operators can swap them without rebuilding apps.

---

## 5. User Flow

### Flow 1 — Configure local video folder (Operator)

**Entry point:** PC `backend/.env`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Place one or more `.mp4` clips in a private folder outside `backend/public` | Files remain read-only on disk | No database import required |
| 2 | Set `MIDI_VIDEO_ROOT='<folder>'` in `backend/.env` and clear/rebuild Laravel config | `config('karaoke.midi.video_root')` resolves the directory | `/api/v1/rooms/{code}/midi/backgrounds` lists all valid `.mp4` clips |

**Failure paths:**

- Step 2, when `MIDI_VIDEO_ROOT` is unset, missing, unreadable, or contains zero `.mp4` files: list endpoint returns `200` with `items: []` → apps silently render the solid `#101028` stage with no error banner.

### Flow 2 — Play offline MIDI with background video (Host)

**Entry point:** Installed app → Offline → Host room (`HostPlayerScreen`)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enter room and start a queued MIDI song | `MidiPlayer` fetches background list once per room session, picks a clip for `currentSong.id`, and mounts muted looping `VideoView` behind a dark scrim | Video loops silently behind readable lyrics while MIDI MP3 plays |
| 2 | Song ends or Host taps Skip to the next song | Clip selector computes a different clip from the previous song when ≥2 clips exist | Background switches automatically for the new song |
| 3 | Song continues with multiple clips in its theme | `BackgroundStage` pre-end crossfades (900 ms) cleanly into the next clip in the active theme | Seamless ambient visuals without interrupting audio or lyrics |
| 4 | Host taps Pause, then Play | `VideoView` pauses with playback state and resumes on Play | Visual loop pauses and resumes cleanly |

**Failure paths:**

- Step 1 or 3, when video stream fails (404, 503, corrupt clip, or network timeout): `MidiPlayer` hides the video layer and falls back to `#101028` → audio and lyrics continue uninterrupted.

### Flow 3 — Follow offline MIDI with optional background video (Guest)

**Entry point:** Installed app → Offline → Guest room (`GuestRoomScreen`)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Join offline room while a MIDI song is playing | `MidiPlayer` fetches background list and starts muted looping video behind lyrics | Guest sees background video and moving lyrics (audio stays muted by default per T00004) |
| 2 | Guest taps **Hide BG** (video toggle) | Local component state sets `videoEnabled = false` and unmounts `VideoView` | Video stops and unmounts; screen returns to solid `#101028` stage; no room API write occurs |
| 3 | Guest taps **Show BG** | Local state sets `videoEnabled = true` and remounts `VideoView` for the current song's clip | Background video resumes silently |

**Failure paths:**

- Step 1, when `items` is empty or video fails to load: **Hide BG / Show BG** toggle is hidden when `items.length === 0`, and any stream error falls back cleanly to `#101028`.

---

## 6. Functional Requirements

### FR-01 — Optional local video folder configuration

- **Requirement ID:** FR-01
- **Description:** The backend reads an optional `MIDI_VIDEO_ROOT` environment variable in `backend/config/karaoke.php` under `midi.video_root`.
- **Expected Behavior:** Defaults to `null`. When `MIDI_ENABLED=false`, background routes are not registered and return `404`. When `MIDI_ENABLED=true` and `MIDI_VIDEO_ROOT` is null, missing, unreadable, or matches `backend/public`, the catalog endpoint returns `200` with `data.items = []`.
- **Verified by:** AC-01, AC-07

### FR-02 — Authenticated background video catalog endpoint

- **Requirement ID:** FR-02
- **Description:** Authenticated room members on a LAN deployment fetch the list of playable `.mp4` files from `GET /api/v1/rooms/{code}/midi/backgrounds`.
- **Expected Behavior:** Scans top-level regular non-symlink `.mp4` files (case-insensitive extension, size > 0 bytes) inside `realpath(MIDI_VIDEO_ROOT)`, sorted ascending by filename (case-insensitive). Each entry contains `id` (64-char lowercase hex SHA-256 of the filename), `name` (filename without extension, max 120 chars), and `size_bytes` (integer). Filesystem paths are never exposed.
- **Verified by:** AC-01, AC-05

### FR-03 — Authenticated byte-range video streaming endpoint

- **Requirement ID:** FR-03
- **Description:** Authenticated room members stream a specific clip via `GET /api/v1/rooms/{code}/midi/backgrounds/{videoId}`.
- **Expected Behavior:** Validates `videoId` matches `^[a-f0-9]{64}$`, resolves the matching top-level non-symlink `.mp4` inside `realpath(MIDI_VIDEO_ROOT)`, and returns a `BinaryFileResponse` with `Content-Type: video/mp4`, `Accept-Ranges: bytes` (supporting `Range` requests with `206 Partial Content`), and `Cache-Control: private, no-store`. Unknown or invalid `videoId` returns `404` with `{"success": false, "code": "VIDEO_NOT_FOUND", "message": "Background video not found.", "errors": {}}`.
- **Verified by:** AC-02, AC-05, AC-06

### FR-04 — Muted looping video stage with lyric readability

- **Requirement ID:** FR-04
- **Description:** `MidiPlayer` renders the selected LAN `.mp4` clip behind timed lyrics using `expo-video` with `contentFit="cover"`, `loop = true`, `muted = true`, `volume = 0`, and `nativeControls = false`.
- **Expected Behavior:** A dark scrim overlay (`rgba(10, 10, 26, 0.55)`) sits between the video layer and the lyric/control foreground. Video pauses when `playbackState === 'paused'` and resumes when `playbackState === 'playing'`. Video never emits audio and never delays or cancels `loadCues` or `loadAudio`.
- **Verified by:** AC-03, AC-04, AC-06

### FR-05 — Automatic per-song theme/clip cycling

- **Requirement ID:** FR-05
- **Description:** Background themes/clips automatically cycle when the playing song changes (Host **Next BG** button removed per user preference).
- **Expected Behavior:** `pickBackgroundForSong(items, queueItemId, previousId, manualOffset)` and `pickThemeClipsForSong(items, queueItemId, previousTheme)` deterministically select a theme/clip for `queueItemId`. When ≥2 themes/clips exist, advancing to a new `queueItemId` picks a theme/clip distinct from the previous song's active one without altering audio position or playback state.
- **Verified by:** AC-03

### FR-06 — Guest local background video toggle

- **Requirement ID:** FR-06
- **Description:** Guests can turn background video off or on locally without affecting the Host or other Guests.
- **Expected Behavior:** On Guest (`followHost === true`) when `items.length >= 1`, `MidiPlayer` defaults to video enabled (`true`) and renders a **Hide BG** / **Show BG** button alongside the existing **Enable audio / Mute** control. Tapping it updates local component state only, unmounting or remounting the video layer with zero API writes.
- **Verified by:** AC-04

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Enforce `RequireMidiApp`, `room.member` bearer token, room scope, symlink rejection, and 60 req/min rate limit per member | 401/403/404/429 match §13; zero path traversal or filesystem path disclosure |
| NFR-02 | Performance | Background catalog scan and initial video frame start without blocking MIDI playback | Catalog response p95 ≤ 150 ms for up to 200 clips; audio/lyric start unaffected by video load |
| NFR-03 | Scalability | Support concurrent Host + Guest video streaming on local Wi-Fi without exhausting mobile memory | Single active `VideoPlayer` instance per device, released on unmount/mode switch; no persistent video disk cache |
| NFR-04 | Maintainability | Extend existing T00004 MIDI controller, route file, API module, and `MidiPlayer` without duplicating transport or auth code | Follows `MidiController.php`, `midiApi.ts`, and `MidiPlayer.tsx` patterns |
| NFR-05 | Reliability | Graceful degradation when folder is empty, clip is deleted mid-session, or stream errors occur | Zero crashes, zero audio/lyric interruption, automatic fallback to `#101028` stage |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Backend LAN MIDI module (`backend/config/karaoke.php`, `backend/routes/midi.php`, `backend/app/Http/Controllers/Api/V1/MidiController.php`) and mobile native MIDI player (`mobapp/src/api/midiApi.ts`, `mobapp/src/components/player/MidiPlayer.tsx`).
- **Pattern followed:** T00004 conditional MIDI media routes and isolated LAN transport — reference: `backend/app/Http/Controllers/Api/V1/MidiController.php` and `mobapp/src/api/midiApi.ts`.

| Component | Status | Path |
| --- | --- | --- |
| Karaoke config | Extended | `backend/config/karaoke.php` |
| Offline setup docs | Extended | `backend/docs/offline.md` |
| MIDI routes | Extended | `backend/routes/midi.php` |
| MIDI controller | Extended | `backend/app/Http/Controllers/Api/V1/MidiController.php` |
| Mobile dependencies | Extended | `mobapp/package.json`, `mobapp/package-lock.json` |
| Background clip selector | New | `mobapp/src/utils/midiBackground.cjs` |
| MIDI media API | Extended | `mobapp/src/api/midiApi.ts` |
| Native MIDI player | Extended | `mobapp/src/components/player/MidiPlayer.tsx` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `MidiPlayer` | `mobapp/src/components/player/MidiPlayer.tsx` | Extended | Fetches background list per room, tracks `previousVideoId`, `manualOffset`, and Guest `videoEnabled`, renders `BackgroundStage` behind scrim and lyrics |
| `BackgroundStage` (internal subcomponent) | `mobapp/src/components/player/MidiPlayer.tsx` | New (inside existing file) | Wraps `useVideoPlayer` + `VideoView` from `expo-video` (muted, looping, pauses with `playbackState`, falls back on error) |
| `HostPlayerScreen` | `mobapp/src/screens/HostPlayerScreen.tsx` | Reused | Continues mounting `MidiPlayer` when `offline === true` with no prop changes required |
| `GuestRoomScreen` | `mobapp/src/screens/GuestRoomScreen.tsx` | Reused | Continues mounting `MidiPlayer` with `followHost` when `offline === true` with no prop changes required |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `backgrounds` | `MidiPlayer` local state | `BackgroundClip[]` | Loaded once when `connected && room`; cleared when `room` changes |
| `manualOffset` | `MidiPlayer` local state | `number` | Incremented when Host taps **Next BG** |
| `previousId` | `MidiPlayer` ref | `string \| null` | Updated when `item` (`queueItemId`) changes so next song picks a distinct clip |
| `videoEnabled` | `MidiPlayer` local state | `boolean` (default `true`) | Toggled when Guest taps **Hide BG / Show BG** |
| `videoFailed` | `BackgroundStage` local state | `boolean` | Set `true` on `expo-video` error status for current clip; resets when `videoId` changes |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Room connected in `MidiPlayer` | `GET /api/v1/rooms/{code}/midi/backgrounds` | Renders default `#101028` stage | Populates `backgrounds` list | Sets `backgrounds = []`; keeps `#101028` stage silently |
| Clip selected and `videoEnabled` | `GET /api/v1/rooms/{code}/midi/backgrounds/{videoId}` (via `expo-video` source with `localHeaders()`) | `#101028` stage visible behind lyrics until first frame renders | Displays muted looping video behind scrim | Sets `videoFailed = true`; hides `VideoView`, keeps `#101028` stage |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| GET | `/api/v1/rooms/{code}/midi/backgrounds` | None (matches existing `routes/midi.php`) | `MidiController@backgrounds` | Room member (`room.member`) + `RequireMidiApp` + `MIDI_ENABLED=true` |
| GET | `/api/v1/rooms/{code}/midi/backgrounds/{videoId}` | None (matches existing `routes/midi.php`) | `MidiController@backgroundStream` | Room member (`room.member`) + `RequireMidiApp` + `MIDI_ENABLED=true` |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `MidiController` | `backend/app/Http/Controllers/Api/V1/MidiController.php` | Extended | Adds `backgrounds()`, `backgroundStream()`, and private helper `scanBackgrounds()` |

**Request / response contract** — `GET /api/v1/rooms/{code}/midi/backgrounds`

```jsonc
// Request
// Headers: Authorization: Bearer <token>, X-Platform: android | ios, Accept: application/json
```

```jsonc
// 200 Success
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "a1b2c3d4e5f6...64-hex-chars",
        "name": "beach-sunset",
        "size_bytes": 18452310
      }
    ]
  }
}
```

```jsonc
// 401 / 403 / 429 Error (existing envelope)
{
  "success": false,
  "code": "UNAUTHENTICATED",
  "message": "Authentication token required.",
  "errors": {}
}
```

**Request / response contract** — `GET /api/v1/rooms/{code}/midi/backgrounds/{videoId}`

```jsonc
// Request
// Headers: Authorization: Bearer <token>, X-Platform: android | ios, optional Range: bytes=0-1048575
```

```jsonc
// 200 OK or 206 Partial Content
// Headers: Content-Type: video/mp4, Accept-Ranges: bytes, Cache-Control: private, no-store
// Body: raw MP4 byte stream
```

```jsonc
// 404 Error
{
  "success": false,
  "code": "VIDEO_NOT_FOUND",
  "message": "Background video not found.",
  "errors": {}
}
```

**Processing logic**

1. `abort_unless(config('karaoke.midi.enabled'), 404)`.
2. Enforce existing per-member rate limit (`midi-bg:<member_id>`, 60 requests per 60 seconds; `429 TOO_MANY_REQUESTS` with `Retry-After` header when exceeded).
3. Resolve `$root = realpath(config('karaoke.midi.video_root') ?: '-missing-')`. Reject if missing, unreadable, not a directory, or located inside `realpath(public_path())`.
4. Iterate top-level entries via `DirectoryIterator`: keep only entries where `!isLink()`, `isFile()`, `isReadable()`, `strtolower($entry->getExtension()) === 'mp4'`, `filesize > 0`, and `dirname(realpath($pathname)) === $root`.
5. Compute `$id = hash('sha256', $entry->getFilename())` and sort ascending by `strtolower($entry->getFilename())`.
6. For `backgrounds()`: return JSON list with `Cache-Control: private, no-store`.
7. For `backgroundStream()`: validate route parameter `videoId` matches `[a-f0-9]{64}`; locate exact matching path from the scan map; return `404 VIDEO_NOT_FOUND` if absent; otherwise return `response()->file($path, ['Content-Type' => 'video/mp4', 'Cache-Control' => 'private, no-store'])->setPrivate()`.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| None | Reused (no changes) | Background video catalog is read directly from `MIDI_VIDEO_ROOT` on disk; existing `rooms` and `room_members` tables remain untouched |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| N/A — filesystem-backed catalog | N/A | N/A | N/A | N/A | No schema changes |

**Relationships:** N/A — no database tables added or modified.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| None | N/A — no schema changes | N/A — no schema changes |

**Data backfill / seed:** N/A — operator places `.mp4` files in `MIDI_VIDEO_ROOT`.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| None | All video files are served locally from the LAN PC | N/A | N/A | N/A | N/A |

---

## 9. Implementation Plan

Defined in [`plan.md`](plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, FR-02, NFR-02 | `MIDI_ENABLED=true`, `MIDI_VIDEO_ROOT` contains `b.mp4`, `a.mp4`, `ignore.txt`, `empty.mp4` (0 bytes), and a symlink `link.mp4` | Authenticated room member sends `GET /api/v1/rooms/{code}/midi/backgrounds` with `X-Platform: android` | `200` with `data.items` containing exactly 2 entries sorted `a`, `b`, each with 64-hex `id`, `name`, `size_bytes`, and no filesystem path; when `MIDI_VIDEO_ROOT` is unset or empty, returns `200` with `data.items: []`. |
| AC-02 | FR-03, NFR-01 | Valid `videoId` from AC-01 | Authenticated member requests `GET /api/v1/rooms/{code}/midi/backgrounds/{videoId}` with `Range: bytes=0-15` | `206 Partial Content` with `Content-Type: video/mp4`, `Cache-Control: private, no-store`, `Content-Range` covering bytes `0-15`, and exact 16 bytes of the file. Unknown 64-hex `videoId` returns `404 VIDEO_NOT_FOUND`. |
| AC-03 | FR-04, FR-05, NFR-03 | Offline Host room with 3 clips/themes (`v1`, `v2`, `v3`) and 2 queued MIDI songs | Play song 1, skip to song 2, then pause and resume | Song 1 displays muted looping video behind dark scrim and readable lyrics; song 2 automatically selects a clip/theme different from song 1's active one without pausing audio; Pause freezes video and Play resumes it. |
| AC-04 | FR-04, FR-06, NFR-03 | Offline Guest room with ≥1 clip | Join active song, tap **Hide BG**, then tap **Show BG** | Video starts playing silently behind lyrics; **Hide BG** unmounts video to `#101028` with zero API writes and unaffected lyrics/audio; **Show BG** restores muted looping video. |
| AC-05 | FR-02, FR-03, NFR-01 | Active room A and room B, plus browser request without `X-Platform` | Request backgrounds/stream without token, with room B token, with missing `X-Platform`, with `../` traversal, and >60 requests/min | Returns `401 UNAUTHENTICATED`, `403 INVALID_SESSION`, `403 APP_REQUIRED`, `404`, and `429 TOO_MANY_REQUESTS` with `Retry-After` respectively; zero video bytes leaked. |
| AC-06 | FR-03, FR-04, NFR-05 | Clip deleted from `MIDI_VIDEO_ROOT` after list fetch, or `MIDI_VIDEO_ROOT` inside `public/` | Stream deleted clip or enter room when video fails to load | Deleted clip returns `404 VIDEO_NOT_FOUND`; `MIDI_VIDEO_ROOT` inside `public/` returns `items: []`; `MidiPlayer` falls back cleanly to `#101028` while MIDI MP3 and timed lyrics continue playing uninterrupted. |
| AC-07 | FR-01, NFR-04 | `MIDI_ENABLED=false` (online installation) | Request `GET /api/v1/rooms/{code}/midi/backgrounds` and play online YouTube room in app and web | Background route returns `404`; online YouTube search and playback remain unchanged in both app and web. |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Non-hex or traversal `videoId` (`../secret.mp4`, `abc`), or 0-byte / non-`.mp4` file in `MIDI_VIDEO_ROOT` | Route regex rejects invalid `videoId` with `404`; scanner skips 0-byte, symlink, and non-`.mp4` files | AC-01, AC-02, AC-05 |
| EC-02 | Empty data | `MIDI_VIDEO_ROOT` unset, missing directory, or 0 `.mp4` files | Catalog returns `200` with `items: []`; `MidiPlayer` hides **Next BG** and **Hide BG** buttons and displays `#101028` stage | AC-01, AC-06 |
| EC-03 | Permission | Unauthenticated request, wrong room bearer token, or browser `Origin` / missing `X-Platform` | `401 UNAUTHENTICATED`, `403 INVALID_SESSION`, or `403 APP_REQUIRED`; zero file reads | AC-05 |
| EC-04 | Failure | Clip deleted after catalog fetch, corrupt MP4, or LAN drop mid-stream | `404 VIDEO_NOT_FOUND` on server; `MidiPlayer` hides `VideoView` and keeps audio + lyrics running over `#101028` | AC-06 |
| EC-05 | Unexpected behavior | Single clip in folder (`items.length === 1`), rapid repeated taps on **Next BG**, or mode switch Offline → Online while video is streaming | With 1 clip, **Next BG** is hidden and clip loops stably; rapid taps wrap modulo `items.length` cleanly; unmount/mode switch releases `VideoPlayer` immediately | AC-03, AC-07 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `mobapp/src/utils/midiBackground.cjs` (`pickBackgroundForSong`) | Empty list returns `null`; single clip always returns clip 0; ≥2 clips never repeats `previousId` on song change; `manualOffset` advances and wraps modulo length; same `(queueItemId, manualOffset)` is deterministic | AC-03, EC-02, EC-05 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `backend/tests/Feature/MidiBackgroundTest.php` | Disposable SQLite DB, temp video dir with valid `.mp4`, 0-byte `.mp4`, `.txt`, symlink, two rooms, `MIDI_ENABLED` on and off | Catalog sorting/filtering, `Range` 206 byte accuracy, `404 VIDEO_NOT_FOUND`, `401`/`403`/`429` denials, `public/` rejection, `404` when `MIDI_ENABLED=false` | AC-01, AC-02, AC-05, AC-06, AC-07 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | PC LAN server with `MIDI_ENABLED=true`, 3 `.mp4` clips in `MIDI_VIDEO_ROOT`, installed app Host | Start offline room, play song 1, tap **Next BG**, skip to song 2, pause and resume | Muted video plays smoothly behind readable lyrics, **Next BG** switches clip without audio glitch, song 2 changes clip automatically, pause freezes video | AC-03 |
| MT-02 | Second installed app joins as Guest | Watch active song, tap **Hide BG**, tap **Show BG**, toggle **Enable audio** | Video starts muted behind lyrics, **Hide BG** switches cleanly to `#101028`, **Show BG** restores video, guest audio remains independent | AC-04 |
| MT-03 | Remove all `.mp4` clips or delete active clip during session | Start song and observe playback | Audio and timed lyrics play normally over `#101028` with no crash or error alert | AC-06 |
| MT-04 | Online mode (`MIDI_ENABLED=false`) on app and web | Play YouTube room and probe `/midi/backgrounds` | YouTube plays normally; `/midi/backgrounds` returns `404` | AC-07 |

**Test command:** Backend: `php artisan test --filter=MidiBackgroundTest` (plus `php artisan test --filter=Midi`). Mobile: `node --test __tests__/midiBackground.test.cjs __tests__/midiTimeline.test.cjs __tests__/offlineRoom.test.cjs __tests__/offlineSession.test.cjs` and `npm run typecheck`.

---

## 13. Security Considerations

### Authentication

- Inherited from `backend/bootstrap/app.php:27-30` and `RequireMidiApp`: requires `MIDI_ENABLED=true`, `X-Platform: android|ios` (no browser `Origin`), and valid `Authorization: Bearer <token>` room membership (`401 UNAUTHENTICATED`, `403 INVALID_SESSION`, `403 APP_REQUIRED`).

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Host (room member) | `GET /midi/backgrounds` and `GET /midi/backgrounds/{videoId}` for own room; local **Next BG** | `403 INVALID_SESSION` for other rooms |
| Guest (room member) | `GET /midi/backgrounds` and `GET /midi/backgrounds/{videoId}` for own room; local **Hide BG / Show BG** | `403 INVALID_SESSION` for other rooms |
| Non-member / Browser | None | `401 UNAUTHENTICATED` or `403 APP_REQUIRED` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `code` (route param) | `[A-Za-z0-9]{6}` | `404` |
| `videoId` (route param) | `[a-f0-9]{64}` | `404` (route constraint or `404 VIDEO_NOT_FOUND`) |
| `MIDI_VIDEO_ROOT` (env) | Existing readable directory outside `public_path()` | Fails closed to empty list `items: []` |

### Data Protection

- **Sensitive fields:** Server filesystem paths (`MIDI_VIDEO_ROOT`, full file paths).
- **Exposure rules:** Never returned in API JSON responses or error payloads; clips are addressed solely by SHA-256 `id` of basename.
- **Write protection:** Endpoints are strictly read-only (`GET`); no upload, delete, or DB mutations.

### API Security

- **Object access (IDOR):** Room membership is verified by `room.member` middleware on `{code}`; `videoId` is looked up only against the server-built map of validated top-level `.mp4` files inside `realpath(MIDI_VIDEO_ROOT)`.
- **Mass assignment:** N/A — read-only endpoints with no model writes.
- **Rate limits:** `RateLimiter` key `midi-bg:<member_id>`, max 60 requests per 60 seconds (`429 TOO_MANY_REQUESTS` + `Retry-After`).

---

## 14. Implementation Notes

- **Conventions to follow:** Match `backend/app/Http/Controllers/Api/V1/MidiController.php`, `mobapp/src/api/midiApi.ts`, and `mobapp/src/components/player/MidiPlayer.tsx` styles; keep `midiBackground.cjs` pure CommonJS so `node --test` runs with zero build step (matching `offlineRoom.cjs` and `midiTimeline.cjs`).
- **Do not change:** `web/` (online-only), `HostVideoPlayer.tsx` (online YouTube), existing `/midi/{item}/cues` and `/midi/{item}/audio` contracts, and existing database tables.
- **Known pitfalls:**
  - `expo-video` requires a native rebuild (`eas build` / `expo run:android` / `expo run:ios`) for standalone installs (and works in Expo Go SDK 57).
  - Do not set `MIDI_VIDEO_ROOT` inside `backend/public` (rejected by guard).
  - Use H.264 `.mp4` clips at 720p/1080p (≤ 8 Mbps recommended) so multiple guests on one Wi-Fi router stream smoothly without starving MIDI audio or Reverb WebSockets.
  - Ensure `VideoView` uses `pointerEvents="none"` so touches always reach lyric/playback controls cleanly.
- **Config / environment:** Optional `MIDI_VIDEO_ROOT` in `backend/.env` (single quotes on Windows when path contains spaces).
- **Deployment / rollback:** Add `MIDI_VIDEO_ROOT` and run `php artisan config:clear` (or `config:cache`) on the PC; install `expo-video` in `mobapp` and rebuild native apps. Rollback by unsetting `MIDI_VIDEO_ROOT` (apps immediately return to the `#101028` stage with zero downtime).
- **Review findings:** Investigation v2 #7, fixed in source 2026-12-22. PC-LAN retains server clips. In Standalone mode, locally bundled APK clips (`1.mp4..5.mp4`, zero Hotspot traffic) are available to both Host and Guest (with the local Hide/Show BG toggle), while local Upload MP4 copies remain Host-only.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Operators supply standard H.264 `.mp4` clips playable by Android ExoPlayer and iOS AVPlayer via `expo-video`. | Unsupported codecs (e.g. AV1/HEVC on older phones) trigger fallback to `#101028` until re-encoded to H.264 `.mp4`. | User (selected PC local video folder like SongHub) |
| A-02 | `expo-video` in Expo SDK 57 supports custom HTTP `headers` (`Authorization`, `X-Platform`) in `VideoSource` on both Android and iOS. | If a platform drops custom headers on range requests, a short-lived signed query token would be needed (requires spec revision). | Unconfirmed (verify during TASK-04 implementation) |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Stream `.mp4` clips on-demand from `MIDI_VIDEO_ROOT` via `BinaryFileResponse` with HTTP `Range` support | Bundling MP4s inside APK/IPA; storing video paths in DB | Matches user choice to swap clips easily without rebuilding apps or running DB imports |
| D-02 | Use `expo-video` (muted, looping) behind a translucent scrim inside `MidiPlayer.tsx` | `expo-av` (deprecated in modern Expo); WebView `<video>` | Official Expo SDK 57 native video package with hardware decoding, `headers` support, and clean lifecycle |
| D-03 | Keep clip selection local per device (deterministic by `queueItemId` + Host `manualOffset`, Guest local `videoEnabled`) | Broadcasting background state over Reverb | Avoids extra WebSocket traffic and DB columns while giving automatic per-song cycling, Host **Next BG**, and Guest off toggle |
| D-04 | Address clips by SHA-256 of basename and enforce top-level non-symlink `.mp4` scan | Passing raw filenames in URLs | Prevents path traversal, encoding edge cases, and server directory disclosure |

### Open Questions

None.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-12-21 | Initial | Created specification | User requested SongHub-style background video stage for offline MIDI rooms | All |
| 1.0 | 2026-12-22 | Minor | Recorded shipped KTV stage upgrades: 1-level theme subfolder scanning (`MidiController.php` + `pickThemeClipsForSong` in `midiBackground.cjs`), 900 ms A/B pre-end crossfade dissolve, centered intro title card, 3-2-1 countdown dots, 2-line alternating KTV lyrics (`ktvStage` in `midiTimeline.cjs`), and removal of Host **Next BG** button per user preference | Aligns spec with shipped KTV stage behavior | §§4, 5, 8, 14, 16 |
| 1.0 | 2026-12-22 | Minor | Removed stale Host **Next BG** requirement from §5 Flow 2, §6 `FR-05`, and §10 `AC-03` to match the §16 decision | Spec error found by verify run v1 (Case 1) | §§5, 6, 10, 16 |
| 1.0 | 2026-12-22 | Minor | Recorded investigation v2 #7 | Standalone host clip source clarified by user | §14 |
| 1.0 | 2026-12-23 | Minor | Noted that Standalone Guests may also play locally bundled APK clips (`1.mp4..5.mp4`, zero Hotspot traffic) with the local Hide/Show BG toggle | Aligns with `spec-standalone-offline.md` v1.2 per `verify.md` v3 §7 | §14, §16 |
