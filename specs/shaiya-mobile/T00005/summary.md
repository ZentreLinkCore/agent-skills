# Ticket Summary — Authoritative Network Client & Packet Bridge

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Feature | Authoritative Network Client & Packet Bridge |
| Branch | `T00005` (base `origin/main`) — 1 commit `8079acb` "fix(network): close code-review findings #1-#10 on the packet bridge"; working tree clean |
| Spec | [spec.md](./spec.md) v1.1 — **Approved** 2026-11-01 (spec Metadata, §16) |
| Plan | [plan.md](./plan.md) rev 2 — **In Progress** (24/26 tasks; plan Metadata) |
| Summary Run | v1 — 2026-11-01 — initial |
| Sources | spec v1.1, plan rev 2, task.md, context.md, touched-files.md, verify v1.2, code-review v1.1 |

---

## 1. Feature Purpose

An asynchronous TCP client that connects the Unity mobile client to the existing Shaiya `ps_login` and `ps_game` servers, with length-prefixed framing, a pluggable cipher, secure session storage, mobile-aware reconnection, and an authoritative state layer the UI consumes (spec §1). Before it, every dynamic value in the client — inventory, equipment, gold, HP/MP/SP, entity positions — was mock data, and the client had no way to reach the server at all (spec §3). Server authority is the architectural rule for this project, and `conditional/mobile-game.md` §2.C forbids the client reaching the database directly, so packets are the only legitimate source of dynamic state (spec §3). This is the milestone where the client stops simulating and starts obeying the server (spec §1).

The server stack is fixed and unmodifiable: `ps_*.exe` and the `sdev` hooks already exist and will not change to accommodate the client (spec §3, §4 Not Included).

## 2. Status

- **Specify:** spec v1.1 Draft, plan rev 2 — 2026-10-31 (task.md §1). Spec v1.0 → v1.1 was a Major change that resolved all six Open Questions into D-08…D-13 (spec §16).
- **Implement:** 24/26 tasks — 2026-10-31 (task.md §2). TASK-24 (IL2CPP device) and TASK-25 (live server) are open manual hardware/server tasks.
- **Verify:** ✅ **PASS (1 AC pending manual check)** (after fix pass v1.2) — v1 found 1 BLOCKER + 12 REQUIRED FIX at 25/32 AC; all 13 closed across fix passes v1.1 and v1.2, ending at 31/32 AC (verify.md §1, run history).
- **Code review:** ✅ **APPROVED** (after fix pass v1.1) — v1 found 0 CRITICAL, 3 HIGH, 4 MEDIUM, 3 LOW; all 10 closed, the MEDIUM/LOW on the user's explicit request (code-review.md §Summary, run history).
- **Design review:** not run (task.md §1).
- **Tests:** EditMode 174/174, PlayMode 89 → 94/94 after the last fix pass (code-review.md §8).

**Not Done.** The ticket waits on: TASK-24 / MT-04 (IL2CPP device build, closes AC-10), TASK-25 / MT-01 (live-server login, needs the seven `Database/*.bak` restores and six services per D-13), MT-05 (on-device secure-store inspection), the spec Status still being `Draft`, and the branch being uncommitted (task.md §4, verify.md §6).

**Two stale records corrected on 2026-11-01** (bookkeeping only, no requirement or task changed): `task.md` §1 recorded "Implement — Last Run —, 0/26 tasks" although the implement run of 2026-10-31 left 24 of 26 ticked; the row now matches `plan.md`. `plan.md`’s callout read "Plan Status is Ready as of rev 2" beneath a Metadata field already corrected to `In Progress`; the callout now reads "was Ready at rev 2… it is now In Progress". The §1 Specify row still reads "plan rev 2 **Ready**" and is left alone — §1 records what each stage’s own run produced, and that is what /webkit-specify produced.

## 3. Files Changed

Reconciled from `git diff origin/main...HEAD` ∪ plan §3, confirmed against commit `8079acb`: **142 files, 8,328 insertions, 6 deletions** (52 source files excluding `.meta` and `.png`). Not yet pushed — `origin/T00005` does not exist.

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Scripts/Network/Network.asmdef` | A | backend | new assembly (plan TASK-01) | planned + changed |
| `Assets/Scripts/Network/{MainThreadDispatcher,AsyncSocketClient}.cs` | A | backend | async transport, main-thread marshalling (TASK-03, TASK-04) | planned + changed |
| `Assets/Scripts/Network/{PacketReader,PacketWriter}.cs` | A | backend | length-prefixed framing (TASK-05, TASK-06) | planned + changed |
| `Assets/Scripts/Network/{IPacketCipher,PacketSerializer,OpcodeTable}.cs` | A | backend | cipher seam, AOT-safe serialisation, data-driven opcodes (TASK-07…09) | planned + changed |
| `Assets/Resources/Network/opcodes.json` | A | data | opcode values as data, not code (TASK-09, D-09) | planned + changed |
| `Assets/Scripts/Network/{NetworkConfig,SessionStore,ReconnectPolicy}.cs` | A | backend | host/ports/framing, token storage, backoff (TASK-10…12) | planned + changed |
| `Assets/Scripts/Network/{LoginClient,GameClient}.cs` | A | backend | login handshake, character select, reconnection (TASK-13, TASK-14) | planned + changed |
| `Assets/Scripts/Network/State/{PlayerState,WorldState,ServerPlayerStateProvider}.cs` | A | backend | authoritative state behind T00003's interface (TASK-15…17) | planned + changed |
| `Assets/Scenes/{Login,CharacterSelect}.unity` | A | frontend | the two new scenes (TASK-18, TASK-19) | planned + changed |
| `Assets/Scripts/UI/Screens/{LoginScreen,CharacterSelectScreen}.cs` | A | frontend | bind the forms to the clients (TASK-18, TASK-19) | planned + changed |
| `Assets/Tests/Shared/FakeShaiyaServer.cs` | A | tests | scripted fake server (TASK-02, D-06) | planned + changed |
| 11 test files under `Assets/Tests/{EditMode,PlayMode}/Network/` | A | tests | per-AC coverage (plan §3 rows 22–32) | planned + changed |
| `CHANGELOG.md` | M | other | 0.6.0 entry (TASK-26) | planned + changed |
| `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | A | frontend | composition root; D-05's provider swap, pause/resume, return-to-login (verify v1 #1) | **changed, not planned** |
| `Assets/Scripts/UI/Screens/ScreenUi.cs` | A | frontend | runtime UI builder for both screens | **changed, not planned** |
| `Assets/Scripts/UI/Screens/UI.Screens.asmdef` | A | frontend | assembly for the new screens | **changed, not planned** |
| `Assets/Scripts/UI/Screens/AssemblyInfo.cs` | A | frontend | `InternalsVisibleTo("Tests.PlayMode")` (code-review v1 #9) | **changed, not planned** |
| `Assets/Scripts/Network/PlatformSecureStorage.cs` | A | backend | Android Keystore / iOS Keychain stores (verify v1 #2) | **changed, not planned** |
| `Assets/Plugins/iOS/ShaiyaKeychain.m` | A | native | iOS Keychain shim (verify v1 #2) | **changed, not planned** |
| `Assets/Resources/UI/Login/*.png` (18 files, 4.3 MB) | A | assets | login/character-select art extracted from the desktop client | **changed, not planned** |
| `Assets/Tests/Shared/{TestNetwork.cs,Tests.Shared.asmdef}` | A | tests | shared test helpers and assembly | **changed, not planned** |
| `Assets/Tests/PlayMode/Network/{NetFixture,DrainBudgetTests,SessionManagerWiringTests,ClientRobustnessTests}.cs` | A | tests | fixture + regression tests from the two fix passes | **changed, not planned** |
| `Assets/Tests/EditMode/Network/{OpcodeTableTests,SecureStorageFactoryTests}.cs` | A | tests | opcode-table and secure-store coverage | **changed, not planned** |
| `Assets/Tests/{EditMode,PlayMode}/Tests.*.asmdef` | M | tests | reference the new assemblies | **changed, not planned** |
| `ProjectSettings/EditorBuildSettings.asset` | M | other | register the two new scenes | **changed, not planned** |
| `ProjectSettings/ProjectSettings.asset` | M | other | 0.5.0 → 0.6.0, versionCode 5 → 6 (versioning phase) | **changed, not planned** |

**Planned but not changed:** None — all 33 plan §3 rows exist.

## 4. Architecture Decisions

- Spec the client architecture fully against a scripted fake server; gate the concrete wire values behind open questions rather than inventing them — ~80% of the ticket is independent of the wire format, and invented opcodes in a spec become a source of false truth (spec §15 D-01).
- Serialisation is hand-written per packet type, no reflection or emit — iOS IL2CPP forbids runtime code generation, and a reflection serialiser passes in the Editor and fails on device (spec §15 D-02).
- The cipher sits behind `IPacketCipher` with a pass-through default, confining the eventual answer to one file (spec §15 D-03).
- Ports live in `NetworkConfig`, not in code constants — every `ServerPort` in the server configs is blank (spec §15 D-04).
- T00005 implements T00003's `IPlayerStateProvider` rather than the UI calling the network layer, so the swap is a composition change with no UI edit (spec §15 D-05, AC-26).
- A scripted `FakeShaiyaServer` is a first-class deliverable — no live server is reachable, and adverse cases (split reads, oversize frames, dropped sockets) cannot be produced on demand against a real one (spec §15 D-06).
- An unknown opcode is skipped and logged once per value; only an oversize frame closes the connection — this build's `sdev` hooks add packets the client will not know (spec §15 D-07).
- Login `30800` / game `30810` on `NetworkConfig.Host`; `ps_session` is never a client endpoint — from `Shaiya Core Client/updater.ini`, corroborated by the dword `30810` in `ps_game.exe` (spec §15 D-08).
- The wire layout is **data, not code**: framing widths in `NetworkConfig.Framing`, opcode values in `Resources/Network/opcodes.json` — a capture later becomes a config edit with no recompile, no spec version (spec §15 D-09).
- Credentials are refused before the socket opens when `PassThroughCipher` is active and the host is not loopback — a four-line guard that stops a development default becoming a production password leak (spec §15 D-10, AC-30).
- Resume is capability-detected from the login response rather than assumed; the password is never cached either way (spec §15 D-11).
- The client connects directly to `ps_login` and `ps_game`; no gateway (spec §15 D-12).
- A test server is stood up by restoring the seven intact `Database/*.bak`, not by recovering the `RECOVERY_PENDING` MDF (spec §15 D-13).

## 5. Important Constraints

Rules any later change in this area must keep (spec §14 Review findings, unless noted):

- `GameClient.Notice` and `ReturnToLogin` must have a live subscriber in the composition root; the player is returned to the Login scene and shown the notice (verify v1 #1).
- `SessionStore` must be given a real platform store; `UnavailableSecureStorage` is the Editor fallback, never the shipped selection (verify v1 #2).
- A session token is persisted only when the login response carried `Resumable` (verify v1 #3, spec D-11).
- A token the server rejects ends the session with "Session expired" on the **first** rejection, on every path — never retried through the backoff (verify v1 #4, code-review v1 #4, spec EC-03).
- Nothing on the receive path may allocate per packet; float fields use `BitConverter.Int32BitsToSingle`, never `GetBytes` (verify v1 #5, NFR-02).
- The main-thread drain runs under a per-frame budget and continues next frame; one `Update` never processes the whole queue (verify v1 #6, NFR-02).
- No screen may fabricate a server list, character list or session token in a player build (verify v1 #7).
- An empty server list surfaces as "Cannot reach server" (verify v1 #8, EC-02); a server entry with an empty name is skipped at the parse boundary (verify v1 #9, spec §13 Validation).
- The password is cleared only when the server rejected it; an unreachable host retains the form (verify v1 #10, spec Flow 1).
- Every type in `PacketSerializer.RegisteredTypes` has a round-trip test, enforced by a guard test (verify v1 #11, AC-09).
- Assets §8 marks "unchanged by this ticket" stay unchanged, and a branch carries only its own ticket's work (verify v1 #12, #13).
- `MainThreadDispatcher.Post` never throws — socket-thread callers get `false` and stop (code-review v1 #1).
- One request/response exchange at a time, and the screen locks its buttons while one is in flight (code-review v1 #2).
- JNI calls that pass null name their exact signature; a failed bridge logs an error, not a warning (code-review v1 #3).
- Screens build their UI at runtime only; nothing writes to a scene in edit mode (code-review v1 #5).
- All UI text uses TextMeshPro, the project's stack (code-review v1 #6).
- Credentials outside ASCII are refused with a reason, never silently transliterated (code-review v1 #7).
- **Security (spec §13):** the password is never logged, stored or included in a packet dump; `MaxFrameSize` (65,535) is bounds-checked before the declared length sizes anything; only registered opcodes dispatch; every packet reader populates only its declared fields.
- **Do not change** (spec §14): `Server Files/PSM_Client/Bin/ps_*.exe`, `sdev*.dll`, `Bin/Config/`, `Bin/Data/`, `PSM_Server/`, `Shaiya Core Client/`, `Database/*.bak`, `Assets/Scripts/Data/**` (T00001), `Input/**` and `Core/**` (T00002), `Assets/Scripts/UI/Cards/**` and `Hud/**` (T00003), `Combat/**` and `Entities/**` (T00006), `Tools/`, `graphify-out/`, the ROADMAP.
- The client never connects to MSSQL; static definitions come from `gamedefs.db` (T00001), dynamic state from packets (spec §8 Database, `mobile-game.md` §2.C).

## 6. Open Items

- **AC-10 / MT-04** — IL2CPP device build never produced; the no-reflection half is proven statically (verify v1 §6, plan TASK-24).
- **MT-01 / TASK-25** — no live-server login; needs the `Database/*.bak` restores and the six services (spec D-13).
- **MT-05** — on-device secure-store inspection. The Android Keystore and iOS Keychain code compiles and is traced but **has never executed**; code-review v1 #3 found and fixed a JNI signature defect in it, and a device run is the only thing that confirms the bridge works (verify v1 #2 ✅ FIXED (traced), code-review v1 #3 ✅ FIXED (traced)).
- **MT-02, MT-03** — aeroplane-mode handover and 30 s backgrounding on a phone; both covered in the Editor, radio and OS behaviour unverified (verify v1 §6).
- **Plan Status `In Progress`** — spec Status is now `Approved` (2026-11-01), so the remaining bar to closing the ticket is TASK-24 and TASK-25 (task.md §4, ticket-numbering Closing a ticket).
- **The branch is committed but not pushed** — 1 commit (`8079acb`) against `origin/main`; no `origin/T00005` and no merge request yet.
- **Visual:** the TextMeshPro migration dropped the legacy `Shadow` effect behind status and button text, since TMP does not honour `BaseMeshEffect`; no replacement styling was invented (code-review v1 #6 Resolution). `/webkit-design-review` has not run.

**Optional, not scheduled:** verify v1 — 5 IMPROVEMENT, 1 OUT OF SCOPE; code-review v1 — 0 (all 10 fixed, including MEDIUM and LOW at the user's request).

## 7. Future Improvements

- Supply the real framing widths, opcode values and cipher from a packet capture — a data and configuration task by design, not a code change (spec §15 D-09, D-10; verify v1 Suggestion #1).
- Move the 4.3 MB of login art out of `Assets/Resources/` to Addressables or `StreamingAssets`; everything under `Resources/` is packed into every build and cannot be stripped (verify v1 Improvement #1).
- Replace `EmbeddedDemoServer` (inside `NetworkSessionManager`, Editor-only) with `FakeShaiyaServer`; two independent fake servers drift apart (verify v1 Improvement #2).
- Mark the provisional values in `opcodes.json` so a later reader can tell a captured value from a placeholder (verify v1 Improvement #3).
- Guard sends while the session is `Suspended` — the rule currently holds because no caller sends, not because the code prevents it (verify v1 Improvement #4).
- Tighten the NFR-02 test tolerances further now that both defects are fixed (verify v1 Improvement #5).
- **Deferred features** (spec §4 Not Included): Item Mall purchase transactions; combat packets, entity spawn and movement sync (T00006, consumes `WorldState`); chat, party, guild, trade and mail; a gateway or proxy (D-12, revisited only if MT-04 shows a carrier network breaks the direct path); account registration and password reset.

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.1 | Draft | The 32 acceptance criteria, the §8 frame layout contract, §11 edge cases, §13 security rules, and the D-01…D-13 reasoning in full |
| [plan.md](./plan.md) | rev 2 | In Progress (24/26) | The task-by-task build order, §3 File Change Map, §8 Acceptance Walk (AC → test), §9 Commands for the User |
| [verify.md](./verify.md) | v1.2 | ✅ PASS (1 AC pending manual check) | Per-finding evidence for the 13 spec-conformance defects and their fixes; §6 manual-check table |
| [code-review.md](./code-review.md) | v1.1 | ✅ APPROVED | Per-finding evidence for the 10 code-quality defects; the Positive Feedback list of patterns worth keeping |
| [task.md](./task.md) | — | current tracker | The full run timeline (§5) and what the ticket waits on (§4) |
| [context.md](./context.md) | v1.0 | — | The pre-spec scope map and entry points |
| [touched-files.md](./touched-files.md) | v1.0 | — | The intended modify / create / reuse / do-not-touch lists |
| [dependency-map.md](./dependency-map.md) | v1.0 | — | How the affected pieces connect |

<!-- Run history -->
- v1 — 2026-11-01 — initial; 50+ files, 13 decisions, 7 open items; spec Draft, verify ✅ PASS, code-review ✅ APPROVED
