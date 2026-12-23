# Ticket Context — QueueMic Desktop Offline Host App

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (queuemic) |
| Feature | QueueMic Desktop Offline Host App |
| Request | Create a separate ticket for a standalone offline Desktop application starting with context, matching the mobile app design as a desktop layout based on `web/`. |
| Context Run | v1 — 2026-12-21 — initial |
| Graphify | not run (targeted source inspection across `web/`, `mobapp/`, `backend/`) |

---

## 1. Purpose (as requested)

Build a standalone Desktop Host application for offline karaoke so users can run a complete local karaoke room on a laptop or PC connected to a TV without manually starting Laravel Herd, Reverb, Caddy, cloudflared, or Expo. The desktop UI must follow the same visual design system as the QueueMic mobile app (`#0D0E15` dark cyber theme, `#8B5CF6` Cyber Violet, `#EC4899` Neon Fuchsia, `#06B6D4` Electric Cyan, glass cards, neon buttons) using the existing `web/` React layout (`HostPlayerPage`, queue panel, search modal, QR modal, controls) as the desktop layout baseline.

## 2. Project Facts That Matter

- Workspace contains three sibling apps (`backend/`, `mobapp/`, `web/`); no `desktop/` folder exists yet — workspace root listing.
- `web/` runs React `19.2.8`, Vite `8.3.0`, Tailwind CSS `4.3.3`, Zustand `5.0.15`, React Router `7.18.4`, `lucide-react`, `qrcode.react`, `axios`, `vitest` — `web/package.json:11-39`.
- `web/src/theme/colors.ts:1-39` already mirrors `mobapp/src/theme/colors.ts:1-44` (`background: #0D0E15`, `primary: #8B5CF6`, `secondary: #06B6D4`, `accent: #F59E0B`, `surface: #12131C`, status colors).
- `mobapp/` already contains pure Node-compatible offline core modules with passing tests (`node --test`): `standaloneProtocol.cjs`, `standaloneQueue.cjs`, `standaloneRouter.cjs`, `midiBackground.cjs`, `midiTimeline.cjs` — `mobapp/src/utils/`.
- `backend/` remains the reference for MIDI parsing (`MidiKaraokeProvider.php`), background video scanning (`MidiController.php`), and the 47,870-song SQLite index.
- Ticket `T00004` covers PC-LAN MIDI karaoke (`backend/` + `mobapp/`), background video stage, and Android standalone phone-to-phone mode; `T00005` is explicitly separate from `T00004`.

## 3. Key Findings

- **Visual & layout baseline:** `web/src/pages/HostPlayerPage.tsx:1-45` imports `WebVideoPlayer`, `WebNextUpCard`, `WebPlaybackControls`, `WebQueueList`, `WebQRCodeDisplay`, `WebMemberListModal`, `WebSettingsModal`, `WebSongSearchModal`, `WebConnectionBanner`, and `WebToast`.
- **Web pages available as reference:** `HomePage.tsx`, `CreateRoomPage.tsx`, `JoinRoomPage.tsx`, `HostPlayerPage.tsx`, `GuestRoomPage.tsx` — `web/src/pages/`.
- **Web shared UI primitives:** `GlassCard.tsx`, `NeonButton.tsx`, `WebConnectionBanner.tsx`, `WebNicknameModal.tsx`, `WebToast.tsx` — `web/src/components/common/`.
- **Web theme tokens:** `web/src/theme/colors.ts:1-39` matches the QueueMic mobile app palette exactly (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`, `#F59E0B`, `#10B981`, `#EF4444`).
- **Reusable offline logic in `mobapp/src/utils/`:**
  - `standaloneProtocol.cjs` — RFC 1918 LAN IP guard, `qm-local://` QR encoder/decoder, WS envelope validator.
  - `standaloneQueue.cjs` — deterministic non-interruptive room/queue state machine (PIN auth, `403 HOST_ONLY`, idempotency, sequential `1..N` positions).
  - `standaloneRouter.cjs` — REST router matching `/api/v1/*` JSON envelopes + multi-word / song-number search + pagination.
  - `midiTimeline.cjs` — cue highlight timing and `ktvStage` (`intro` / `countdown` / `singing` / `empty`).
  - `midiBackground.cjs` — theme-per-song background video selection and clip cycling.
- **No desktop shell exists today:** Verified no `desktop/`, `electron/`, or `src-tauri/` directory at repository root.

## 4. Rules That Apply

- Keep `web/` online-only and unmodified (consistent with `T00004` isolation rule).
- Keep `backend/` and `mobapp/` unmodified during context mapping; any future shared-package extraction or mobile QR compatibility changes belong in `T00005` spec.
- Follow existing QueueMic visual tokens (`#0D0E15` background, glass surfaces, Cyber Violet / Electric Cyan / Golden Mic accents, `lucide-react` icons).

## 5. Risks

- **Code duplication vs. shared package:** Copying `web/` components or `mobapp/src/utils/*.cjs` into `desktop/` can drift over time unless shared carefully.
- **Audio synthesis runtime on Windows:** Desktop MIDI playback needs either a bundled FluidSynth binary + SoundFont `.sf2` or a native synth library; packaging size and licensing must be addressed in the spec.
- **Windows Firewall & LAN discovery:** An embedded Desktop HTTP/WS server requires Windows Firewall inbound permission on Private Wi-Fi/Hotspot so Guest phones can connect.
- **Dual client compatibility:** Guests may connect from either the QueueMic mobile app (`qm-local://`) or a mobile phone browser; the spec must define which client(s) are supported in v1.

## 6. Open Questions

- Desktop shell choice: **Electron** (Node.js runtime, direct reuse of `*.cjs` offline modules + React/Vite) vs **Tauri** (smaller `.exe`, Rust backend)?
- Guest access scope in v1: **QueueMic Mobile App only**, or **both Mobile App + built-in Mobile Browser songbook** served directly by the Desktop app?
- Target OS priority: **Windows first** (`.exe` installer), or Windows + macOS simultaneously?
- How Desktop locates MIDI songs, SoundFont `.sf2`, and background videos (user-selected folders stored in local config, or reusing the existing `backend/storage/app/private` paths during dev)?
- Code sharing strategy: new standalone `desktop/` app copying/adapting `web/` UI baseline, or extracting shared UI/theme tokens into a workspace package later?
- Whether `T00005` should reuse `mobapp/src/utils/standaloneProtocol.cjs` (`qm-local://`) as-is so existing Android/iOS apps can pair with the Desktop Host immediately.

<!-- Run history -->
- v1 — 2026-12-21 — initial context map for separate Desktop Offline Host App ticket (`T00005`)
