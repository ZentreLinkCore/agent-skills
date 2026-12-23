# Implementation Plan — Background video stage for offline MIDI karaoke

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 (sub-plan: Background video stage, ex-T00005) |
| Feature Name | Background video stage for offline MIDI karaoke |
| Specification | `.agents/specs/queuemic/T00004/spec-background-video.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-12-21 |
| Plan Status | In Progress |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | QueueMic `T00005` (builds on `T00004` offline MIDI karaoke). Branch `T00005` after `T00004-midi` lands. |
| Components | `backend/` (PHP 8.5, Laravel 13) and `mobapp/` (Expo ~57, React Native 0.86.3). `web/` stays online-only and untouched. |
| Platform | Laptop/PC LAN HTTPS server on port 443 (`MIDI_ENABLED=true`); installed Android and iOS apps. |
| Interfaces | `GET /api/v1/rooms/{code}/midi/backgrounds` and `GET /api/v1/rooms/{code}/midi/backgrounds/{videoId}` under `backend/routes/midi.php`; `mobapp/src/api/midiApi.ts` and `MidiPlayer.tsx`. |
| State | Transient local React state in `MidiPlayer.tsx` (`backgrounds`, `manualOffset`, `videoEnabled`, `videoFailed`); zero persisted storage or DB tables. |
| Database conventions | No schema changes; reuses existing `rooms` / `room_members` auth middleware (`room.member`). |
| Design system | Existing `MidiPlayer.tsx` dark stage palette (`#101028`, `#67E8F9`, `#6841C8`) with translucent contrast scrim. |
| Reference implementation | `backend/app/Http/Controllers/Api/V1/MidiController.php`, `mobapp/src/api/midiApi.ts`, `mobapp/src/utils/midiTimeline.cjs`, `mobapp/src/components/player/MidiPlayer.tsx`. |
| Checks | `php -l` on changed PHP files, `php artisan route:list --path=api/v1/rooms`, `npm run typecheck` and targeted `npx eslint --quiet` on changed `mobapp` files. |
| Tests | `php artisan test --filter=MidiBackgroundTest`, `php artisan test --filter=Midi`, `node --test __tests__/midiBackground.test.cjs __tests__/midiTimeline.test.cjs __tests__/offlineRoom.test.cjs __tests__/offlineSession.test.cjs`, plus MT-01–MT-04. |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `backend/config/karaoke.php` | Direct read (`karaoke.php:4-11`) | `backend/config/karaoke.php` | EXTEND — add `midi.video_root` |
| `backend/docs/offline.md` | Direct read (`offline.md:1-9`) | `backend/docs/offline.md` | EXTEND — document optional `MIDI_VIDEO_ROOT` |
| `backend/routes/midi.php` | `graphify explain "MidiController" --all` + direct read | `backend/routes/midi.php` | EXTEND — register `/midi/backgrounds` and `/midi/backgrounds/{videoId}` |
| `backend/app/Http/Controllers/Api/V1/MidiController.php` | `graphify explain "MidiController" --all` + direct read | `backend/app/Http/Controllers/Api/V1/MidiController.php` | EXTEND — add `backgrounds()` and `backgroundStream()` |
| `backend/tests/Feature/MidiBackgroundTest.php` | Listed `backend/tests/Feature/Midi*` in workspace | NONE | CREATE — feature tests for catalog, Range streaming, and security denials |
| `mobapp/package.json` & `mobapp/package-lock.json` | Direct read (`mobapp/package.json:14-50`) | `mobapp/package.json` (no `expo-video`) | EXTEND — declare Expo SDK 57 `expo-video` |
| `mobapp/src/utils/midiBackground.cjs` | Checked `mobapp/src/utils/` (`offlineRoom.cjs`, `midiTimeline.cjs`) | NONE | CREATE — pure CommonJS clip-cycling helper testable via `node --test` |
| `mobapp/__tests__/midiBackground.test.cjs` | Listed `mobapp/__tests__/` | NONE | CREATE — Node unit tests for clip cycling and manual next |
| `mobapp/src/api/midiApi.ts` | Direct read (`midiApi.ts:1-70`) | `mobapp/src/api/midiApi.ts` | EXTEND — add `loadBackgrounds()` and `backgroundVideoSource()` |
| `mobapp/src/components/player/MidiPlayer.tsx` | `graphify explain "MidiPlayer" --all` + direct read | `mobapp/src/components/player/MidiPlayer.tsx` | EXTEND — render muted looping `BackgroundStage`, scrim, Host **Next BG**, and Guest **Hide BG / Show BG** |
| `HostPlayerScreen.tsx` & `GuestRoomScreen.tsx` | `graphify explain "MidiPlayer" --all` + `<Player` call site check | Both mount `MidiPlayer` with `followHost` | REUSE — no changes required |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/config/karaoke.php` | Modify | TASK-01 | FR-01 |
| 2 | `backend/docs/offline.md` | Modify | TASK-01 | FR-01 |
| 3 | `backend/routes/midi.php` | Modify | TASK-02 | FR-02, FR-03 |
| 4 | `backend/app/Http/Controllers/Api/V1/MidiController.php` | Modify | TASK-02 | FR-01, FR-02, FR-03, NFR-01 |
| 5 | `backend/tests/Feature/MidiBackgroundTest.php` | Create | TASK-02 | AC-01, AC-02, AC-05, AC-06, AC-07 |
| 6 | `mobapp/package.json` | Modify | TASK-03 | FR-04 |
| 7 | `mobapp/package-lock.json` | Modify | TASK-03 | FR-04 |
| 8 | `mobapp/src/utils/midiBackground.cjs` | Create | TASK-03 | FR-05 |
| 9 | `mobapp/__tests__/midiBackground.test.cjs` | Create | TASK-03 | AC-03, EC-02, EC-05 |
| 10 | `mobapp/src/api/midiApi.ts` | Modify | TASK-04 | FR-02, FR-03, FR-04 |
| 11 | `mobapp/src/components/player/MidiPlayer.tsx` | Modify | TASK-04 | FR-04, FR-05, FR-06, NFR-03, NFR-05 |

---

## 4. Phase 1 — Preparation

- **Goal:** Add optional `MIDI_VIDEO_ROOT` configuration and operator documentation.
- **Exit check:** `php -l backend/config/karaoke.php` passes and `video_root` defaults to `null`.

- [x] **TASK-01 — Configure optional LAN background video folder**
  - **Files:** `backend/config/karaoke.php` (Modify), `backend/docs/offline.md` (Modify)
  - **Change:** Add `'video_root' => env('MIDI_VIDEO_ROOT')` to `karaoke.midi` in `backend/config/karaoke.php` and document optional `MIDI_VIDEO_ROOT` setup (private folder outside `public/`, H.264 `.mp4` clips, no import required) in `backend/docs/offline.md`.
  - **Test:** Covered by `backend/tests/Feature/MidiBackgroundTest.php` in TASK-02 (unset default returns `items: []` when enabled and `404` when disabled).
  - **Covers:** FR-01
  - **Depends on:** None
  - **Done when:** Config key exists with `null` default, `php -l` passes, and offline docs include `MIDI_VIDEO_ROOT`.

---

## 5. Phase 2 — Component implementation

- **Goal:** Serve authenticated background video catalog and byte-range `.mp4` streams, and add pure clip-selection logic with unit tests.
- **Exit check:** `MidiBackgroundTest.php` and `midiBackground.test.cjs` pass.

- [x] **TASK-02 — Serve authenticated LAN background catalog and Range stream**
  - **Files:** `backend/routes/midi.php` (Modify), `backend/app/Http/Controllers/Api/V1/MidiController.php` (Modify), `backend/tests/Feature/MidiBackgroundTest.php` (Create)
  - **Change:** Register `GET rooms/{code}/midi/backgrounds` and `GET rooms/{code}/midi/backgrounds/{videoId}` (`where('videoId', '[a-f0-9]{64}')`) in `backend/routes/midi.php`. Implement `backgrounds()`, `backgroundStream()`, and private top-level `.mp4` scanner in `MidiController.php` per spec §8 (rejecting symlinks, 0-byte files, `public_path()`, non-`.mp4` extensions, and enforcing 60 req/min per-member throttle).
  - **Test:** `backend/tests/Feature/MidiBackgroundTest.php` — asserts AC-01 (sorting, filtering, empty/unset default), AC-02 (`206 Partial Content` byte range and `404 VIDEO_NOT_FOUND`), AC-05 (`401`/`403`/`404`/`429`), AC-06 (`public/` guard and deleted clip `404`), and AC-07 (`404` when `MIDI_ENABLED=false`).
  - **Covers:** FR-01, FR-02, FR-03, NFR-01, NFR-02, AC-01, AC-02, AC-05, AC-06, AC-07
  - **Depends on:** TASK-01
  - **Done when:** `php artisan test --filter=MidiBackgroundTest` and `php artisan route:list --path=api/v1/rooms` pass.

- [x] **TASK-03 — Add `expo-video` dependency and clip-cycling helper**
  - **Files:** `mobapp/package.json` (Modify), `mobapp/package-lock.json` (Modify), `mobapp/src/utils/midiBackground.cjs` (Create), `mobapp/__tests__/midiBackground.test.cjs` (Create)
  - **Change:** Install Expo SDK 57-compatible `expo-video`. Create `pickBackgroundForSong(items, queueItemId, previousId, manualOffset)` in `mobapp/src/utils/midiBackground.cjs` handling empty lists, single-clip stability, non-repeating selection on song change when `items.length >= 2`, and modulo wraparound on `manualOffset`.
  - **Test:** `mobapp/__tests__/midiBackground.test.cjs` — asserts empty/single/multi-clip selection, non-repeat on song change, deterministic output, and `manualOffset` wraparound.
  - **Covers:** FR-04, FR-05, AC-03, EC-02, EC-05
  - **Depends on:** None
  - **Done when:** `node --test __tests__/midiBackground.test.cjs` passes and `expo-video` resolves cleanly.

---

## 6. Phase 3 — Integration

- **Goal:** Render muted looping LAN video behind MIDI lyrics with Host manual switch, Guest local toggle, and non-blocking error fallback.
- **Exit check:** Mobile TypeScript check, ESLint on changed files, and Node suites pass.

- [x] **TASK-04 — Integrate background video stage into `midiApi` and `MidiPlayer`**
  - **Files:** `mobapp/src/api/midiApi.ts` (Modify), `mobapp/src/components/player/MidiPlayer.tsx` (Modify)
  - **Change:** Add `BackgroundClip`, `loadBackgrounds(room, signal)`, and `backgroundVideoSource(room, videoId)` to `midiApi.ts`. Extend `MidiPlayer.tsx` to load room backgrounds on connect, select clip via `pickBackgroundForSong`, render muted looping `VideoView` (`pointerEvents="none"`, `contentFit="cover"`, `nativeControls={false}`) behind a `rgba(10, 10, 26, 0.55)` scrim, sync play/pause with `playbackState`, add Host **Next BG** button (when `!followHost && items.length >= 2`), add Guest **Hide BG / Show BG** toggle (when `followHost && items.length >= 1`), and fall back silently to `#101028` on error without interrupting audio or lyrics.
  - **Test:** Run `npm run typecheck`, `npx eslint --quiet src/api/midiApi.ts src/components/player/MidiPlayer.tsx`, and `node --test __tests__/*.test.cjs` in `mobapp/`. Verify `expo-video` header auth on Android/iOS per A-02.
  - **Covers:** FR-02, FR-03, FR-04, FR-05, FR-06, NFR-03, NFR-04, NFR-05, AC-03, AC-04, AC-06
  - **Depends on:** TASK-02, TASK-03
  - **Done when:** Typecheck, ESLint, and all `mobapp` Node tests pass with zero errors and no regression to `MidiPlayer` audio/lyric timeline.

---

## 7. Phase 4 — Validation

- **Goal:** Exercise every AC in spec §10 across automated suites and physical installed apps on Wi-Fi.
- **Exit check:** All backend and mobile automated suites pass and MT-01 through MT-04 are verified on devices.

- [ ] **TASK-05 — Run full MIDI regression suite and device validation**
  - **Files:** None — manual
  - **Change:** Run full `backend` MIDI feature test suite (`MidiBackgroundTest`, `MidiCatalogTest`, `MidiRenderTest`, `MidiMediaTest`, `MidiAppTest`), full `mobapp` Node test suite + `typecheck`, and manual device scenarios MT-01 through MT-04 (Host + Guest on Wi-Fi, empty/deleted clip fallback, and online YouTube regression).
  - **Covers:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07
  - **Depends on:** TASK-04
  - **Done when:** All automated commands exit 0 and MT-01 through MT-04 pass on device.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `php artisan test --filter=MidiBackgroundTest` | TASK-02, TASK-05 |
| AC-02 | Automated | `php artisan test --filter=MidiBackgroundTest` | TASK-02, TASK-05 |
| AC-03 | Automated and Manual | `node --test __tests__/midiBackground.test.cjs` + MT-01 | TASK-03, TASK-04, TASK-05 |
| AC-04 | Manual | MT-02 | TASK-04, TASK-05 |
| AC-05 | Automated | `php artisan test --filter=MidiBackgroundTest` | TASK-02, TASK-05 |
| AC-06 | Automated and Manual | `php artisan test --filter=MidiBackgroundTest` + MT-03 | TASK-02, TASK-04, TASK-05 |
| AC-07 | Automated and Manual | `php artisan test --filter=MidiBackgroundTest` + MT-04 | TASK-02, TASK-05 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `npx expo install expo-video` in `mobapp/` | Before/during TASK-03 | Remove `expo-video` from `package.json` and restore `package-lock.json` |
| 2 | Set `MIDI_VIDEO_ROOT='<private-mp4-folder>'` in `backend/.env` and run `php artisan config:clear` | Before MT-01 | Unset `MIDI_VIDEO_ROOT` and run `php artisan config:clear` |
| 3 | Rebuild installed Android/iOS apps (`eas build` or `expo run:android` / `expo run:ios`) | Before standalone device validation (TASK-05) | Install prior app build |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-21 | 1.0 | Created plan | All |
