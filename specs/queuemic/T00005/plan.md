# Implementation Plan — QueueMic Desktop Offline Host App (Electron)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00005 |
| Feature Name | QueueMic Desktop Offline Host App (Electron) |
| Specification | `.agents/specs/queuemic/T00005/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-12-21 |
| Plan Status | Ready |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | QueueMic (`d:\herd\queuemic`) |
| Components | New standalone `desktop/` (Electron + React 19 + Vite + Tailwind CSS v4 + TypeScript) |
| Platform | Windows first (`.exe` via `electron-builder`) |
| Interfaces | Embedded HTTP/1.1 (`/api/v1/*`, `GET /` guest songbook) + WebSocket (`/ws`) |
| State | Authoritative room/queue state in Electron Main (`standaloneQueue.cjs`) + IPC sync to Renderer |
| Design system | QueueMic mobile tokens (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`, `#F59E0B`) + `web/` layout baseline |
| Reference implementation | `web/src/pages/HostPlayerPage.tsx`, `mobapp/src/utils/standaloneRouter.cjs`, `mobapp/src/utils/midiTimeline.cjs` |
| Checks | `cd desktop && npm run typecheck && npm run build` |
| Tests | `node --test desktop/__tests__/*.test.mjs` |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Visual palette tokens | `web/src/theme/colors.ts` | Exists | REUSE (mirror exact hex tokens) |
| Desktop layout baseline | `web/src/pages/HostPlayerPage.tsx` | Exists | REUSE as layout reference |
| Standalone protocol/QR | `mobapp/src/utils/standaloneProtocol.cjs` | Exists | REUSE directly |
| Standalone queue state | `mobapp/src/utils/standaloneQueue.cjs` | Exists | REUSE directly |
| Standalone HTTP router | `mobapp/src/utils/standaloneRouter.cjs` | Exists | REUSE directly |
| Lyrics timeline logic | `mobapp/src/utils/midiTimeline.cjs` | Exists | REUSE directly |
| BG video theme cycling | `mobapp/src/utils/midiBackground.cjs` | Exists | REUSE directly |
| Desktop Electron shell | `desktop/` | NONE | CREATE |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `desktop/package.json`, `tsconfig.json`, `vite.config.ts`, `index.html` | Create | TASK-01 | FR-05, NFR |
| 2 | `desktop/src/main/config.ts` | Create | TASK-02 | FR-04, AC-02 |
| 3 | `desktop/src/main/catalog.ts` | Create | TASK-02 | FR-04, AC-06 |
| 4 | `desktop/src/main/media.ts` | Create | TASK-03 | FR-06, FR-07, FR-08, AC-07 |
| 5 | `desktop/src/main/server.ts` | Create | TASK-04 | FR-01, FR-02, FR-03, FR-09, AC-01, AC-03..05, AC-10 |
| 6 | `desktop/src/main/guest-songbook.html` | Create | TASK-05 | FR-03, AC-03 |
| 7 | `desktop/src/preload/index.ts`, `desktop/src/main/index.ts` | Create | TASK-06 | FR-01, FR-09, AC-09, AC-10 |
| 8 | `desktop/src/renderer/theme/colors.ts`, `index.css`, `App.tsx` | Create | TASK-07 | FR-05, AC-08 |
| 9 | `desktop/src/renderer/views/HomeView.tsx` | Create | TASK-07 | FR-04, FR-05, AC-02, AC-08 |
| 10 | `desktop/src/renderer/components/KtvStage.tsx`, `SearchModal.tsx`, `QrModal.tsx` | Create | TASK-08 | FR-05, FR-06, AC-03, AC-04, AC-08 |
| 11 | `desktop/src/renderer/views/HostStageView.tsx` | Create | TASK-08 | FR-05, FR-06, AC-05, AC-08 |
| 12 | `desktop/__tests__/catalog.test.mjs`, `server.test.mjs` | Create | TASK-09 | AC-01, AC-03..07 |

---

## 4. Phase 1 — Scaffold & Core Main Process

- [ ] **TASK-01 — Scaffold `desktop/` Electron + React + Vite + Tailwind project**
  - **Files:** `desktop/package.json`, `desktop/tsconfig.json`, `desktop/vite.config.ts`, `desktop/index.html` (Create)
  - **Change:** Configure Electron, React 19, Vite, Tailwind v4, TypeScript, and `electron-builder` Windows target.
  - **Test:** `npm run typecheck && npm run build` exits 0.
  - **Covers:** FR-05, AC-11
  - **Depends on:** None
  - **Done when:** Empty Electron window builds cleanly.

- [ ] **TASK-02 — Implement persisted media config & fast MIDI catalog indexer**
  - **Files:** `desktop/src/main/config.ts`, `desktop/src/main/catalog.ts` (Create)
  - **Change:** Save/load folder paths in `userData/settings.json`; scan `.mid`/`.kar` files into cached metadata index supporting multi-word, flexible song number, `field`, `filter`, and pagination.
  - **Test:** `desktop/__tests__/catalog.test.mjs` — asserts filename parsing, search accuracy, and 47,870-song p95 ≤ 100 ms.
  - **Covers:** FR-04, AC-02, AC-06
  - **Depends on:** TASK-01
  - **Done when:** `catalog.test.mjs` passes under 100 ms.

- [ ] **TASK-03 — Implement safe MP4 range streaming & serialized MIDI audio worker**
  - **Files:** `desktop/src/main/media.ts` (Create)
  - **Change:** Scan theme subfolders inside `videoRoot`, serve byte-range `.mp4` streams with strict path-traversal rejection, and expose serialized async FluidSynth/FFmpeg MIDI renderer with LRU cache.
  - **Test:** `desktop/__tests__/server.test.mjs` asserts `../` traversal returns `403`/`404`.
  - **Covers:** FR-06, FR-07, FR-08, AC-07
  - **Depends on:** TASK-02
  - **Done when:** Safe range streaming and path checks pass tests.

- [ ] **TASK-04 — Implement embedded HTTP/1.1 + WebSocket LAN server**
  - **Files:** `desktop/src/main/server.ts` (Create)
  - **Change:** Bind `0.0.0.0:8787` (fallback `8788..8807`), reuse `standaloneQueue.cjs` + `standaloneRouter.cjs`, upgrade `/ws`, broadcast live events, discover private LAN IPv4, serve Guest songbook at `GET /`.
  - **Test:** `desktop/__tests__/server.test.mjs` — asserts health, join PIN auth, non-interruptive append while playing, `403 HOST_ONLY`, WS push, and clean shutdown.
  - **Covers:** FR-01, FR-02, FR-03, FR-09, AC-01, AC-03..05, AC-10
  - **Depends on:** TASK-02, TASK-03
  - **Done when:** `server.test.mjs` passes 100%.

- [ ] **TASK-05 — Build self-contained Mobile Browser Songbook**
  - **Files:** `desktop/src/main/guest-songbook.html` (Create)
  - **Change:** Responsive mobile web songbook matching QueueMic dark cyber theme: auto-joins via `?code=&pin=`, live Now Playing + Queue over WS, search (tabs + quick filters), `+ Queue` with `Idempotency-Key`.
  - **Test:** Manual MT-02 on phone browser + served HTML check in `server.test.mjs`.
  - **Covers:** FR-03, AC-03, AC-05
  - **Depends on:** TASK-04
  - **Done when:** Phone browser joins and queues songs without interrupting Host.

- [ ] **TASK-06 — Wire Electron Main lifecycle & secure Preload bridge**
  - **Files:** `desktop/src/preload/index.ts`, `desktop/src/main/index.ts` (Create)
  - **Change:** `contextIsolation: true`, `nodeIntegration: false`, native folder/file dialogs, room launch/close IPC, clean shutdown killing server + WS + child processes.
  - **Test:** Typecheck + build + smoke launch check.
  - **Covers:** FR-01, FR-09, AC-09, AC-10
  - **Depends on:** TASK-04, TASK-05
  - **Done when:** Renderer calls typed IPC bridge safely and app exits cleanly.

---

## 5. Phase 2 — Desktop UI (Mobile Design + `web/` Layout Baseline)

- [ ] **TASK-07 — Build Theme tokens, App shell, and `HomeView`**
  - **Files:** `desktop/src/renderer/theme/colors.ts`, `index.css`, `App.tsx`, `views/HomeView.tsx` (Create)
  - **Change:** Mirror QueueMic dark cyber palette (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`, `#F59E0B`), glass cards, neon buttons, Media Folder Setup + Index Library + Launch Room form.
  - **Test:** `npm run typecheck && npm run build`.
  - **Covers:** FR-04, FR-05, AC-02, AC-08
  - **Depends on:** TASK-06
  - **Done when:** Home screen matches QueueMic design and saves folders.

- [ ] **TASK-08 — Build `HostStageView`, `KtvStage`, `SearchModal`, and `QrModal`**
  - **Files:** `desktop/src/renderer/components/KtvStage.tsx`, `SearchModal.tsx`, `QrModal.tsx`, `views/HostStageView.tsx` (Create)
  - **Change:** Match `web/src/pages/HostPlayerPage.tsx` layout: KTV stage (theme-per-song BG video with 900 ms A/B crossfade, intro title card, 3-2-1 countdown dots, 2-line alternating lyrics), playback controls, queue manager, fast search modal, dual App + Browser QR modal.
  - **Test:** `npm run typecheck && npm run build` + visual check MT-04.
  - **Covers:** FR-05, FR-06, AC-03, AC-04, AC-08
  - **Depends on:** TASK-07
  - **Done when:** Full desktop host UI builds and matches `web/` + mobile visual language.

---

## 6. Phase 3 — Validation

- [ ] **TASK-09 — Run automated test suite, build verification, and LAN acceptance check**
  - **Files:** `desktop/__tests__/catalog.test.mjs`, `desktop/__tests__/server.test.mjs` (Create / Verify)
  - **Change:** Execute all unit/integration tests, verify `web/`, `backend/`, and `mobapp/` remain untouched, and document manual checks MT-01..MT-04.
  - **Test:** `node --test desktop/__tests__/*.test.mjs && cd desktop && npm run typecheck && npm run build`
  - **Covers:** AC-01..AC-11, SC-01..SC-05
  - **Depends on:** TASK-01..TASK-08
  - **Done when:** All automated checks pass 100%.

---

## 7. Acceptance Walk

| AC | Verified By | Delivered By |
| --- | --- | --- |
| AC-01 | `server.test.mjs` + MT-01 | TASK-04, TASK-09 |
| AC-02 | `catalog.test.mjs` + MT-01 | TASK-02, TASK-07 |
| AC-03 | `server.test.mjs` + MT-02 | TASK-05, TASK-08 |
| AC-04 | `server.test.mjs` | TASK-04, TASK-08 |
| AC-05 | `server.test.mjs` + MT-02 | TASK-04, TASK-08 |
| AC-06 | `catalog.test.mjs` (47,870 rows ≤ 100 ms) | TASK-02 |
| AC-07 | `server.test.mjs` | TASK-03 |
| AC-08 | MT-04 visual check | TASK-07, TASK-08 |
| AC-09 | Code review + build check | TASK-06 |
| AC-10 | `server.test.mjs` | TASK-04, TASK-06 |
| AC-11 | `git status` isolation check | TASK-09 |

---

## 8. Commands for the User

1. Run `/webkit-implement T00005` when ready to scaffold and build `desktop/`.
2. On first run on Windows, allow Private network access if Windows Defender Firewall prompts for Electron.

---

## 9. Plan Change Log

| Revision | Date | Spec Version | Change | Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-21 | 1.0 | Created Electron Desktop Host plan | TASK-01..TASK-09 |
