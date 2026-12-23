# Dependency Map — QueueMic Desktop Offline Host App

| Field | Value |
| --- | --- |
| Ticket | T00005 (queuemic) |
| Context Run | v1 — 2026-12-21 |

## 1. Chains

```mermaid
flowchart LR
  subgraph Reference["Existing Reference Baselines (read-only)"]
    webTheme["web/src/theme/colors.ts"]
    webHost["web/src/pages/HostPlayerPage.tsx"]
    webComps["web/src/components/*"]
    mobUtils["mobapp/src/utils/standalone*.cjs"]
    mobMidi["mobapp/src/utils/midi*.cjs"]
    backendMidi["backend/app/Services/KaraokeProvider/Midi*.php"]
  end

  subgraph Candidate["Proposed Desktop Host App (candidate)"]
    deskShell["desktop/ (Electron or Tauri shell)"]
    deskServer["Embedded LAN HTTP + WebSocket Server"]
    deskDb["Local SQLite Catalog (47k MIDI metadata)"]
    deskUi["Desktop UI (mobile tokens + web layout)"]
    deskStage["MIDI Audio + Background Video Stage"]
  end

  subgraph Clients["Connected Clients on LAN / Hotspot"]
    guestApp["mobapp/ (Android / iOS Guest)"]
    guestBrowser["Optional Mobile Browser Songbook"]
  end

  webTheme -.->|"visual tokens"| deskUi
  webHost -.->|"desktop layout baseline"| deskUi
  webComps -.->|"component shapes"| deskUi
  mobUtils -.->|"protocol / queue / router logic"| deskServer
  mobMidi -.->|"lyrics timeline / BG theme rules"| deskStage
  backendMidi -.->|"MIDI parse / video scan reference"| deskDb

  deskShell --> deskServer
  deskShell --> deskDb
  deskShell --> deskUi
  deskShell --> deskStage
  guestApp -->|"HTTP /api/v1/* + WS /ws"| deskServer
  guestBrowser -.->|"optional LAN web"| deskServer
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `web/src/pages/HostPlayerPage.tsx` | `web/src/components/player/WebVideoPlayer.tsx` | imports | `web/src/pages/HostPlayerPage.tsx:11` |
| `web/src/pages/HostPlayerPage.tsx` | `web/src/components/player/WebPlaybackControls.tsx` | imports | `web/src/pages/HostPlayerPage.tsx:13` |
| `web/src/pages/HostPlayerPage.tsx` | `web/src/components/queue/WebQueueList.tsx` | imports | `web/src/pages/HostPlayerPage.tsx:14` |
| `web/src/pages/HostPlayerPage.tsx` | `web/src/components/room/WebQRCodeDisplay.tsx` | imports | `web/src/pages/HostPlayerPage.tsx:15` |
| `web/src/pages/HostPlayerPage.tsx` | `web/src/components/search/WebSongSearchModal.tsx` | imports | `web/src/pages/HostPlayerPage.tsx:18` |
| `web/src/theme/colors.ts` | `mobapp/src/theme/colors.ts` | mirrors palette tokens | `web/src/theme/colors.ts:1-39` |
| `mobapp/src/utils/standaloneRouter.cjs` | `mobapp/src/utils/standaloneQueue.cjs` | contract consumer | `mobapp/src/utils/standaloneRouter.cjs:1-315` |
| `mobapp/src/components/room/QRScannerModal.tsx` | `mobapp/src/utils/standaloneProtocol.cjs` | parses `qm-local://` QR | `mobapp/src/components/room/QRScannerModal.tsx:3` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| None modified in context run | `web/` remains online-only | `T00004/spec.md` §4 |
| None modified in context run | `mobapp/` online & PC-LAN modes | `mobapp/src/api/roomTransport.ts:1-58` |
| None modified in context run | `backend/` API & MIDI routes | `backend/routes/midi.php` |
