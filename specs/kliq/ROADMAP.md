# Kliq — Ticket Roadmap (planning list)

| Field | Value |
| --- | --- |
| Project | kliq (web first, SRS `.agents/workspace/guides/kliq/`) |
| Stack | Backend **Laravel** (PHP, Sanctum, PostgreSQL) · Web **ReactJS** (React + TypeScript + Vite) · Mobile **React Native** (Expo) · Desktop Tauri 2 + React (reuses the web React code) — SRS `System Architecture/4.32 Recommended Initial Technology Stack.md:7-23`, Expo and Tauri 2 in `Future Enhancements and Conclusion/…:1236-1237`. Not Vue: that is SubHRMS's frontend, not Kliq's. |
| Status | Draft for planning — not a spec, not binding |
| Written | 2026-10-26 |
| Active now | T00001–T00005 (context maps only). Everything else below is **not started**. |

**How to read this.** Thin slices in a proposed build order. `Order` is a working id, not a ticket number: a ticket gets its number only when its first skill runs
(`max + 1` scan of `.agents/specs/kliq/`, [ticket-numbering.md §2](../../rules/conditional/ticket-numbering.md#2-allocating-a-number-the-increment)), so reorder freely and the
numbers follow. `Needs` points at other `Order` rows. SRS refs are chapter-level; each slice's exact scope is confirmed by its own `/webkit-context`. Infra rows (40–45)
can be pulled forward at any time. Rows 01–45 are the web version (Laravel API + `webapp/`). Mobile (46–61) and desktop (62–67) come after the web slices (SRS 1.5.2 #4): the API
is shared, so a client slice starts once the web slice it mirrors is done.

## Active batch

| Order | Ticket | Slice | Needs | SRS |
| --- | --- | --- | --- | --- |
| 01 | T00001 | Register & login (token auth) + `/api/v1` base | — | FR 3.1, Arch 4.7 |
| 02 | T00002 | Profile basics | 01 | FR 3.2 |
| 03 | T00003 | Direct messaging basics (1:1, text only) | 01, 02 | FR 3.3, Arch 4.13 |
| 04 | T00004 | Realtime delivery foundation (Echo, Pusher/Reverb, new-message event) | 03 | FR 3.8, Arch 4.11–4.12 |
| 05 | T00005 | Community & text channel basics | 03, 04 | FR 3.5, Arch 4.14 |

## Backlog (not allocated)

### Auth and account

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 06 | Password reset | 01 | FR 3.1 |
| 07 | Email verification | 01 | FR 3.1 |
| 08 | Active sessions / devices, revoke | 01 | FR 3.1 (confirm in SRS) |

### Messaging

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 09 | Typing indicators & presence | 04 | FR 3.3, 3.8 |
| 10 | Read receipts & delivery status | 03, 04 | FR 3.3 |
| 11 | Message edit & delete | 03 | FR 3.3 |
| 12 | Reactions | 03 | FR 3.3 |
| 13 | Replies & threads | 03 | FR 3.3 |
| 14 | Mentions | 03 | FR 3.3 |
| 15 | Group conversations: create & list | 03 | FR 3.4 |
| 16 | Group participant management | 15 | FR 3.4 |
| 17 | File upload & storage foundation (validation, scan, object storage) | 01 | FR 3.10, Arch 4.19 |
| 18 | Message attachments | 03, 17 | FR 3.10 |

### Communities

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 19 | Community roles & permissions | 05 | FR 3.5, SRS 2.4 |
| 20 | Announcement & private channels, topic categories | 19 | FR 3.5 |
| 21 | Invitations & join rules | 05 | FR 3.5 |
| 22 | Community moderation (owner tools) | 19 | FR 3.12 |

### Notifications, settings, search

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 23 | Notifications: in-app list & unread | 04 | FR 3.8, Arch 4.20 |
| 24 | Notifications: mentions & invitations | 14, 21, 23 | FR 3.8 |
| 25 | Notification preferences (mute, mentions only) | 23 | FR 3.8, 3.13 |
| 26 | Settings & preferences | 02 | FR 3.13 |
| 27 | Privacy controls | 02, 26 | FR 3.11 |
| 28 | Search: users & conversations | 02, 03 | FR 3.9, Arch 4.22 |
| 29 | Search: communities & channels | 05, 28 | FR 3.9 |

### Media and Jam

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 30 | Media provider abstraction, search & metadata | 01 | FR 3.6, Arch 4.15 |
| 31 | Player & playback controls | 30 | FR 3.6, Arch 4.16 |
| 32 | Media queue | 31 | FR 3.6 |
| 33 | Jam: session lifecycle (create / join / leave / end) | 04, 31 | FR 3.7, Arch 4.17 |
| 34 | Jam: playback synchronization | 33 | FR 3.7, Arch 4.18 |
| 35 | Jam: host vs collaborative control | 33 | FR 3.7 |
| 36 | Jam: chat & reactions inside a session | 04, 33 | FR 3.7 |
| 37 | Watch party (video) | 34 | SRS 2.3.9 — FR 3.7 covers Jam only; confirm it is specified |

### Admin and infrastructure

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 38 | System administration (users, platform settings) | 01 | FR 3.12 |
| 39 | Audit logs | 38 | FR 3.15 |
| 40 | Background jobs & queues | 01 | FR 3.16, Arch 4.21 |
| 41 | Caching | 01 | FR 3.17, Arch 4.23 |
| 42 | Monitoring, logging & error management | 01 | FR 3.19 |
| 43 | Test infrastructure & CI | 01 | FR 3.20 |
| 44 | Deployment & release | 43 | FR 3.21, 4.27 |
| 45 | Backup, recovery & retention | 44 | FR 3.18 |

## Mobile client (React Native + Expo) — after the web slices

Same API and business rules as web (SRS 4.26, FR 3.14.18). Feature parity is the target; only Advanced Administration is "Limited" on mobile and desktop (FR 3.14.27), so no
mobile slice for it. Row 46 needs the T00001 auth-mode decision (cookie vs bearer): native clients need token mode. Each row builds screens on an API that already exists.

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 46 | Mobile scaffold: Expo + TypeScript, navigation, API client, secure token storage | 01 | Arch 4.32, FR 3.14 |
| 47 | Mobile: register & login | 46 | FR 3.1 |
| 48 | Mobile: profile | 47, 02 | FR 3.2 |
| 49 | Mobile: direct messages (list, conversation, send) | 47, 03 | FR 3.3 |
| 50 | Mobile: realtime message delivery (Echo client) | 49, 04 | FR 3.8, Arch 4.11 |
| 51 | Mobile: communities & text channels | 50, 05 | FR 3.5 |
| 52 | Mobile: native push notifications | 47, 23 | FR 3.8; push is only "may eventually" in Future ch. 17 — confirm |
| 53 | Mobile: device registration & management | 47, 08 | FR 3.14.19, 3.14.27 |
| 54 | Mobile: message interactions (reactions, replies/threads, mentions, edit/delete) | 49, 11–14 | FR 3.3 |
| 55 | Mobile: group conversations | 49, 15, 16 | FR 3.4 |
| 56 | Mobile: attachments (camera / gallery picker, upload) | 49, 18 | FR 3.10 |
| 57 | Mobile: media search & player | 47, 30, 31 | FR 3.6, Arch 4.16 |
| 58 | Mobile: Jam (join, host, synchronized playback) | 50, 57, 33–35 | FR 3.7, Arch 4.18 |
| 59 | Mobile: in-app notifications, preferences & settings | 47, 23–26 | FR 3.8, 3.13 |
| 60 | Mobile: search | 47, 28, 29 | FR 3.9 |
| 61 | Mobile: environment builds (development, internal testing, staging, production) | 46, 44 | Deployment ch. 12.15 |

## Desktop client (Tauri 2 + React) — after the web slices

Reuses the React web code in a native shell, so these rows are the shell and native features only; screens come from `webapp/`. The SRS names Tauri 2 (Future ch. 17
stack table) and its build flow (Deployment ch. 12.16), but not native features such as notifications, deep links or media keys: rows 64, 65 and 67 are proposals to
confirm in their own `/webkit-context`.

| Order | Slice | Needs | SRS |
| --- | --- | --- | --- |
| 62 | Desktop scaffold: Tauri 2 shell around the web client | 01, 02 | Arch 4.26, 4.32 |
| 63 | Desktop: login & secure token storage (OS keychain) | 62 | FR 3.1, 3.14.27 |
| 64 | Desktop: native notifications & tray / badge | 62, 23 | FR 3.8 — native behaviour not specified |
| 65 | Desktop: deep links (open invites, Jam links) | 62, 21, 33 | not specified |
| 66 | Desktop: build & installers per OS (Vite build → Tauri build → installer) | 62, 44 | Deployment ch. 12.16; code signing and auto-update not specified — confirm |
| 67 | Desktop: background playback & media keys | 62, 31 | not specified |

## Not in this list

Commercial media uploads, offline downloads, WebRTC calls, ML recommendations, monetization (SRS 1.5.2 #5–#9).
