# Ticket Summary — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Feature | Faction Selection (Alliance of Light / Union of Fury) |
| Branch | `T00018` — **merged into `main` 2026-11-08** as `2301c6c` (fast-forward). 6 commits, 50 files, +8859 / −3032 |
| Spec | [spec.md](./spec.md) v1.2 — **Done** |
| Plan | [plan.md](./plan.md) rev 8 — **Done** (21/21 tasks) |
| Summary Run | v2 — 2026-11-08 — after verify v3 / fix pass v3.1 and the merge |
| Sources | spec v1.2, plan rev 8, task.md, verify v3.1, code-review v1.1, design-review v1.1, test-cases v1 |

---

## 1. Feature Purpose

A faction step between server selection and the character roster. On entering a realm the client asks the server for the account's faction there; with none, the player chooses **Alliance of Light** or **Union of Fury** before reaching the roster, and the roster's **Change Faction** reopens the step while the account still has no characters (spec §1, §2). It exists because the server keeps one faction per account per server in `PS_GameData.dbo.UserMaxGrow.Country`, and without this step T00007's creation screen would let one account make Light and Fury characters on the same realm (spec §1, §3).

## 2. Status

- **Specify:** spec v1.2 Done · plan rev 8 Done (spec Metadata, plan Metadata)
- **Implement:** 21/21 tasks (plan §4–§7)
- **Verify:** ✅ PASS (after fix pass v3.1) — **READY FOR MERGE**, **30/30 active AC met** (AC-23 retired) (verify.md §1, §2, §8)
- **Code review:** APPROVED WITH COMMENTS (after fix pass v1.1) (code-review.md)
- **Design review:** APPROVED (after fix pass v1.1) (design-review.md)
- **Manual tests:** test-cases v1 — 16 cases written; MT-01 / MT-02 since **automated** as `DemoServerFactionWalkTests` (verify v3 §6)
- **Tests at close:** EditMode **489/489**, dev server **26/26**, PlayMode **157/158 with 0 skipped** — the one failure a pre-existing `InputAllocationTests` flake belonging to R00001 / T00017 (verify v3.1 §6)

**Done and merged.** Five findings were raised across three verify runs and all five are closed. The remaining items are MT-03 (a notched-device walk the spec records as not gating, spec §12) and A-02 (§6).

## 3. Files Changed

Grouped; 50 paths in the branch diff including `.meta` files. Every row is **planned + changed** unless noted.

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Resources/Network/opcodes.json` | M | data | Opcodes 781 – 784 (plan TASK-01, spec D-06) | planned + changed |
| `Assets/Scripts/Network/OpcodeTable.cs` | M | network | The four opcode names (TASK-01) | planned + changed |
| `Assets/Scripts/Network/PacketSerializer.cs` | M | network | Four packet structs, readers bounds-check every faction byte (TASK-02, FR-07) | planned + changed |
| `Assets/Scripts/Network/GameClient.cs` | M | network | `RequestAccountFactionAsync`, `SelectFactionAsync`, `AccountFaction`, `IsConnected` (TASK-04, TASK-12) | planned + changed |
| `Assets/Scripts/UI/Screens/FactionSelectionView.cs` | A | frontend | The panel's presentation logic (TASK-06, FR-03) | planned + changed |
| `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | M | frontend | Routing, Change Faction, the roster's faction, the roster Back (TASK-07, TASK-08) | planned + changed |
| `Assets/Scripts/UI/Screens/CharacterActionsView.cs` | M | frontend | Change Faction leaves `UnimplementedActions()` (TASK-08) | planned + changed |
| `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` | M | frontend | `factionLabel`, `FactionLabel`, `ShowFaction(string?)` — FR-06's renderer (verify v2 #3, D-26) | **changed, not planned** |
| `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | M | frontend | `EmbeddedDemoServer` faction branches (TASK-05, FR-08); `#if UNITY_EDITOR` keeps it out of device builds | planned + changed |
| `Assets/Scripts/UI/SafeAreaAdapter.cs` | M | shared UI | `SafeAreaChanged` for the panel's full-screen fit | **changed, not planned** — added to plan §3 row 38 by verify v1 (Case 1) |
| `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` | A | frontend | The panel (TASK-06, TASK-21, TASK-22) | planned + changed |
| `Assets/Prefabs/UI/CharacterSelect/ChangeFactionPopup.prefab` | A | frontend | The sysmsg 10098 question (TASK-17, D-14) | planned + changed |
| `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | M | frontend | Nests the panel; gained a real Back button (verify v1 #1) and a `FactionLabel` TMP (verify v2 #3, D-26) | planned + changed |
| `Assets/Scenes/CharacterSelect.unity` | M | scene | Panel wiring; stray `m_RemovedGameObjects` cleared (spec §14 pitfall) | planned + changed |
| `Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_{Backdrop.png, Bleed.jpg, Header.png}` | A | art | Owner's backdrop, the pre-blurred bleed, the header banner (D-20, D-22) | planned + changed |
| `tools/DevServer/dev_server.py` | M | dev tool | Answers both faction requests from `PS_GameData`; the one sanctioned write (TASK-18, TASK-19, FR-09) | planned + changed |
| `tools/DevServer/test_dev_server.py` | M | tests | 26 tests incl. `FactionLookup`, `FactionChange` | planned + changed |
| 11 Unity test files, incl. `DemoServerFactionWalkTests.cs` (A) | A/M | tests | Per-AC coverage; the demo-server walk automating MT-01 / MT-02 | `DemoServerFactionWalkTests` **changed, not planned** — plan §3 row 39 |
| `CHANGELOG.md`, `ProjectSettings/ProjectSettings.asset` | M | release | 0.9.0 / versionCode 9 (versioning phase) | planned + changed |
| `.gitignore`, `ProjectSettings/EditorBuildSettings.asset` | M | repo | `UpgradeLog*.htm` ignored (code-review v1 #5); Addressables guid **kept**, not reverted (code-review v1 #6) | **changed, not planned** |

**Planned but not changed:** none — TASK-10 (emblem art) was retired in plan rev 2 when spec v1.1 D-15 removed the emblem slots.

## 4. Architecture Decisions

- The panel is a prefab inside `CharacterSelect.unity`, not its own scene — the connection, server list and Back already live on that screen (spec §15 D-04).
- A separate faction request/response pair, mirroring the server's two procedures, rather than a field on `CharacterListResponse` (D-05).
- The client caches the server's answer for the session and stores nothing; only the server's reply sets the faction (D-07, D-09).
- An unanswered lookup on a **live** connection means "faction unknown" and lets the player into the roster; only a dropped socket bounces to the server list (D-11). Change Faction is disabled whenever the faction is unknown (D-12).
- Both halves stay shaded until one is chosen, and Confirm is gated on a selection — retiring the original client's sysmsg 5124 (D-13).
- `dev_server.py` writes the chosen faction for real, through the server's own `usp_Save_Char_Country_E`, leaving `MaxGrow` to the procedure (D-17, D-18); it refuses a change when the account has characters (D-19).
- An account with characters but no `UserMaxGrow` row is answered from its characters' `Chars.Family`, because "no row = never chosen" and D-19 cannot both hold (D-23 — **added by verify v1 as a Case 1 spec error**).
- **FR-06 renders the faction from the roster's own `CharacterSelectionView.factionLabel`, not `CharacterInformationView`** — T00017 D-14 records that the owner deleted that panel from the screen, so the requirement moved rather than being dropped. Rejected: reviving the panel (built, then failed `EveryInspectorReference_IsWired` with 21 unwired fields — T00017's unbuilt stats panel) and `CharacterSidePanel.prefab` (D-11 pins it to exact row heights in owner-built art) (spec §15 **D-26**, verify v2 #3).
- Both Back buttons are the game's painted bronze plate in a 300 × 126 hit area, drawn `preserveAspect` (D-24); T00017's empty-roster popup is retired and the roster carries a real Back instead (D-25).

## 5. Important Constraints

Any later change in this area must keep these (spec §14 **Review findings**):

- **The roster must always have a way back to server selection.** Removing T00017's popup once left a new account unable to leave Character Select at all (verify v1 #1).
- **A dev-server database failure leaves the faction lookup unanswered**, never `HasFaction = 0` — answering it opens a panel whose Confirm the same broken database refuses (verify v1 #2, EC-13).
- **The prefab is the single source of the panel's geometry.** The device fit may move only what depends on the device; it must never write a size, offset or vertical band over the prefab (code-review v1 #1, NFR-04).
- **`FactionSelectionView` must not be `[ExecuteAlways]`; `SafeAreaAdapter` must keep its.** Removing the latter failed R00001's AC-17 zero-allocation budget twice and passed 4/4 once restored (code-review v1 #2). **That evidence is weaker than it reads:** the same fixture is now known to fail about one run in three, so two failures and four passes are what chance alone produces. The attribute is kept as the status quo; the causal claim is unestablished (verify v3.1 §6).
- **A disabled plate button dims its label with its plate** — Unity's ColorTint tints only the target graphic, so the label needs a `PlateButton` (design-review v1 #1, D-21).
- **UI textures shipping in `Resources/` need an Android ASTC override**; the backdrop uses `textureFormat: 50` (ASTC_6x6), the project's standard across 509 art textures (design-review v1 #2). **Takes effect only on a clean APK/AAB rebuild.**
- **Do not edit prefab YAML while the Unity Editor holds a scene that instances it** — it once saved `Bleed` and `BackButton` into `m_RemovedGameObjects` (spec §14 pitfalls).
- **A dev-server code change needs `build_exe.py`**: `dist/ShaiyaDevServer.exe` freezes `dev_server.py`, while only `opcodes.json` resolves live (spec §14 pitfalls).
- **An AC worded about what the player sees is verified against the rendered text, never the model.** This failed twice: AC-20's test asserted `SelectedProfile.Faction` while the label did not exist at all (verify v2 #3), and AC-21's end-to-end walk repeated it (verify v3 #5). A green suite proved nothing either time.
- **Local debugging scaffolding never reaches a commit, and a guard is never deleted to make testing easier.** Four files were edited together to let a phone reach a PC's dev server; three of the five hunks removed a guard and two turned suites red (verify v3 #4). Where device testing needs a different host it belongs behind a build-mode gate.
- The client never opens a database connection; the faction is held in memory only, nothing in `PlayerPrefs` (spec §13, NFR-01).

## 6. Open Items

- **A-02 is probably wrong and deliberately unchanged.** The server's only written legend is `Obelisk.ini:3` — `0=Neutral, 1=Light, 2=Fury` — against this client's `Light = 0, Fury = 1`. It describes territory ownership, and `usp_Create_Char_R` takes no `@Country`, so SQL cannot settle it. Unobservable until a real server answers the opcodes; the correction is one line at `PacketSerializer.cs:13` (spec §15 A-02, task.md §4).
- **MT-03** — the notched-device walk, recorded as not gating (spec §12).
- **AC-21 is walked.** `DemoServerFactionWalkTests` ran against the real `EmbeddedDemoServer` in a 0-skipped PlayMode run and passes on the **rendered** label (verify v3.1 §6). It skips by design whenever a live server holds port 30800.
- **AC-27, AC-28, AC-29** remain evidenced partly by the owner's database walk rather than their literal Given (verify v3 §6). AC-28's remaining clause is A-02.
- **`InputAllocationTests` is flaky** — six distinct control/frame failures on 2026-11-08, and three filtered runs of one unchanged tree gave pass, pass, fail. It belongs to **R00001 / T00017 AC-15 and AC-17**, not this ticket, and nothing here touches the input path (verify v3.1 §6).
- **No Open Questions remain** — Q-01 and Q-04 were answered by the owner's artwork; Q-02 and Q-03 were retired into spec §14 **Known limitations** at close.

**Optional, not scheduled:** code-review v1 — 1 MEDIUM part-open (#2's `SafeAreaAdapter` half, deliberately not applied). design-review v1 — none open. verify v1 — 1 IMPROVEMENT (#1), superseded and answered by code-review v1 #2.

> **Source disagreement:** `code-review.md`'s Metadata run row still reads "#6 declined", while Finding #6's own Resolution reads ✅ ALREADY RESOLVED (the Addressables guid is correct and must be kept). **The Resolution line wins**; the run row was written before that evidence came in.

## 7. Future Improvements

- **Fill the sprite atlas.** `Assets/UI/Atlases/UI-Cards.spriteatlas` is configured correctly — it carries the Android/ASTC override the loose textures lack — but packs nothing (`m_PackedSprites: []`). Folder packables would atlas the whole pre-game UI and close the compression gap in one file (design-review v1 Design-System Drift + Idea #1).
- **No UI texture has an Android override** — 0 of 60 under `Resources/UI/`; the backdrop is now the only exception (design-review v1 INFO).
- **Give `PlateButton` the disabled-label contract by default**, so a new plate button is correct by construction (design-review v1 Idea #2).
- **Reduced-motion and haptics on the two faction halves** (design-review v1 Idea #3).
- Not in scope by decision: race/class/name choice (T00007), game mode `MaxGrow`, changing faction while characters exist, separate emblem art, real opcode values (spec §4 Not Included).
- The populated roster still has no Back (design-review/code-review OUT OF SCOPE — T00017's layout).
- **Investigate the `InputAllocationTests` flake** and re-test the `SafeAreaAdapter` `[ExecuteAlways]` conclusion with it (verify v3.1 §6 hand-off). R00001 / T00017 work.
- **LAN device testing as a supported mode** — a build-mode-gated host setting, rather than the deleted guards verify v3 #4 found in the working tree.

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.2 | Done | The AC table (AC-01 – AC-32), the packet and procedure contracts (§8), every decision D-01 – D-25, §14 pitfalls and known limitations |
| [plan.md](./plan.md) | rev 8 | Done | The 21 tasks with their Done When, the 39-row file map, §9 commands for the user |
| [verify.md](./verify.md) | v3.1 | ✅ PASS — READY FOR MERGE | Per-AC results, **Findings #1 – #5** with their evidence and Resolution lines, §7's spec-impact decisions across four runs |
| [code-review.md](./code-review.md) | v1.1 | APPROVED WITH COMMENTS | Findings #1 – #6 with fixes; why `SafeAreaAdapter` keeps `[ExecuteAlways]` |
| [design-review.md](./design-review.md) | v1.1 | APPROVED | Why `mobile-game.md` §2.B/§2.D is the yardstick here and not the Vue/React design system; the atlas drift |
| [task.md](./task.md) | — | ✅ Ready for merge | The full run-by-run timeline, including what each run found |
| [test-cases.md](./test-cases.md) | v1 | ⏳ Not run | The 16 manual cases; MT-01 / MT-02 are now automated |

<!-- Run history -->
- v1 — 2026-11-08 — initial
- v2 — 2026-11-08 — after verify v3 (Findings #4, #5), fix pass v3.1 and the merge into `main`
