# Task Tracker — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Feature | Combat, World Scene & Entity Synchronization |
| Branch | `T00006` |
| Spec | [spec.md](./spec.md) — version 1.2 (Minor), status Done |
| Plan | [plan.md](./plan.md) — revision 6, status Done |
| Last Updated | 2026-11-18 by `/webkit-summarize` |

---

## 1. Progress

2026-11-17 mounted-glow follow-up: native 0x417859–0x417900 suppresses weapon rendering/effects for normal riding. Mobile already hid weapon MeshRenderers but the separate glow persisted. WorldBootstrap now passes IsMounted to the glow bind gate; mounting clears it and dismount restores the same enchant using the existing pool. Five focused NUnit methods compiled and passed directly in the open Editor, including the extended mount/dismount regression. No full mount/device integration rerun claimed. Details: combat-feedback.md.

2026-11-17 excessive-glow correction: owner screenshot exposed 3.33x excessive particle drift and isotropic smoke. Corrected the missing native 0.3 motion factor, mode-8 +X direction and mode-3 axial direction; added a four-second geometry-envelope regression and explicit cleanup for manually initialized Editor previews. Final verification through the open Editor relay: five focused test methods passed directly (smoke geometry envelope, allocation-free pool/RNG, original catalog, source parser, +20 mapping); compilation succeeded. Full fixture rerun requested a Save/Don't Save decision for the unsaved Login scene, so it was canceled to preserve user work. No full-fixture rerun pass claimed. See combat-feedback.md for native evidence.

2026-11-17 +20 spear follow-up: imported PC Weapon.Seff spear profiles, added persistent pooled weapon-mounted glow, and sent the DB enchant over existing PlayerInfoUpdate. Native +20 maps to capped record 36. Dev-server tests 30/30; focused EditMode effects/glow 18/18; real packet-to-World glow and spear hit tests passed. The existing broad FrameBudget allocation assertion failed and is being isolated; do not report a full performance pass. Other weapon types, trails, full Seff motion parity, skills, monster/environment effects and device checks remain pending. Details: combat-feedback.md.

Follow-up 2026-11-17: original PC normal/critical EFT hit sequences now play through a pooled mobile renderer. Focused checks: EditMode 25/25, PlayMode combat/frame budget 9/9, actual World spear/basic-attack integration 1/1. Fighter's equipped spear was set to +20 in the local DB and read back; gems unchanged. Enchant data transmission and Seff weapon glow remain pending, along with skill/monster/environment VFX and device parity. See combat-feedback.md for evidence and limitations.

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-18 | Spec v1.2 (Minor: `D-17`/`D-20`/`AC-54` `MountSummon` `PresentationScale = 1f` + `Emitters[0].EmitterScale = 0.22f`; `LoadingOverlayView`/`LoadingOverlay.prefab`, `AutoTickCamera`, `ResetForTests`, HUD ergonomics, `ShieldMount` layer `8` synced) · plan rev 5, 52 tasks |
| Implement | plan.md | 2026-11-18 | 49/52 tasks ticked · HUDCanvas restored to pre-A1 design per owner request; EditMode **840/851** (all 11 failures are legacy `T00002`/`T00003` HUD/wheel assertions against the kept `HUDCanvas` layout); `DevServer` **74/74** |
| Verify | [verify.md](./verify.md) | 2026-11-18 | v2.1 (fix pass) → ✅ PASS (`2` AC pending manual check) · `Finding #1` fixed (`58/60` ACs met, `2` manual `AC-31`/`AC-58`; `3` `DemoServerFactionWalkTests` skipped on busy port `30800`) |
| Code review | [code-review.md](./code-review.md) | 2026-11-18 | v1.1 (fix pass) → APPROVED WITH COMMENTS (after fix pass v1.1) · Findings `#1`–`#2` fixed (`0` CRITICAL, `0` HIGH open; `2` MEDIUM, `1` LOW optional) |
| Design review | design-review.md | — | — |
| Fix | [code-review.md](./code-review.md) | 2026-11-18 | `code-review v1` Findings `#1`–`#2` fixed (`EditMode !ArtPipeline` `751/751`, `PlayMode` `227/230` [`0` failed, `3` skipped port `30800`]) |
| Refactor | [refactor.md](./refactor.md) | 2026-11-18 | v1 → ✅ BEHAVIOR PRESERVED (`ShaiyaPcInventoryModal` prefab + `WorldBootstrap` subsystems; `EditMode 855/855`, `PlayMode 232/232`, `DevServer 74/74`) |
| Summary | [summary.md](./summary.md) | 2026-11-18 | v1 — compressed ticket history (spec Done, plan Done `52/52`) |

**Done:** 52/52 tasks ticked (`EditMode` **855/855** incl. `ArtPipeline`, `PlayMode` **232/232** with port `30800` free and `0` skipped, `DevServer` **74/74**; manual `TASK-49` `AC-58` and Android device `TASK-26` `MT-01`–`MT-05` confirmed complete by owner; `CHANGELOG.md` `[0.10.0]` finalized in `TASK-27`)

**Next step:** None — ticket `T00006` is Done (ready to commit closeout edits and merge `T00006` into `main`).

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Create the Combat and Entities assembly definitions
- [x] TASK-02 — Create the World scene with the starter map — BLOCKED (Q-01, real terrain only)
- [x] TASK-03 — Implement a generic ObjectPool
- [x] TASK-04 — Extend FakeShaiyaServer with entity and combat scripts
- [x] TASK-28 — Add the in-world opcodes
- [x] TASK-29 — Add the in-world packet structs
- [x] TASK-30 — Extend WorldState with the presentation fields
- [x] TASK-31 — Dispatch the in-world packets in GameClient
- [x] TASK-34 — Add Respawn packets (`1289`/`1290`) and 57-byte `CharacterListEntry` armor/cape/enchant fields
- [x] TASK-35 — Implement `.wld`, `.svmap`, and `.SMOD` binary format readers
- [x] TASK-36 — Implement `.EFT` and `Weapon.Seff` binary format readers
- [x] TASK-37 — Extend `tools/DevServer/` with Map 1 world simulation and DB weapon enchant

### Backend

- [x] TASK-05 — Implement EntityRegistry
- [x] TASK-06 — Implement MobEntity
- [x] TASK-07 — Implement PlayerEntity
- [x] TASK-08 — Implement WorldHealthBar
- [x] TASK-09 — Implement EntitySyncService
- [x] TASK-10 — Implement PositionReconciler
- [x] TASK-11 — Implement PlayerLocomotion
- [x] TASK-12 — Implement OrbitCamera
- [x] TASK-13 — Implement TargetLockController
- [x] TASK-14 — Implement SkillCaster
- [x] TASK-15 — Implement DamageFloater
- [x] TASK-16 — Implement DamageFloaterPool
- [x] TASK-32 — Add the auto-attack loop to SkillCaster
- [x] TASK-38 — Implement `DeathController` and `PlayerLocomotion` ground-following, dash, jump, strafe & `TeleportTo`
- [x] TASK-39 — Implement `TapTargetPicker` and `WorldTapInput` screen-space target selection
- [x] TASK-40 — Implement Map 1 Terrain, World Props, Atmosphere, Sky, Water, Day/Night & Grass
- [x] TASK-41 — Add Respawn packet tests (`WorldPacketTests`) and Death/Respawn PlayMode flow (`DeathRespawnTests`)
- [x] TASK-42 — Implement Monster & NPC art pipelines and Addressables mesh hosting
- [x] TASK-43 — Implement modular armor, capes, weapons & shield grip across World and Character Select
- [x] TASK-44 — Implement Mount system and PC vehicle animation synchronization
- [x] TASK-45 — Extend `FakeShaiyaServer` with death/respawn scripts and upgrade `DamageFloater` to PC `count.png` atlas
- [x] TASK-46 — Implement pooled `attack.EFT` hit effects & `DA_target_transformation.EFT` mount flash
- [x] TASK-47 — Implement shared `Weapon.Seff` spear `+5`–`+10` enchant glow across Character Select and World

### Frontend Integration

- [x] TASK-17 — Build the MobEntity prefab
- [x] TASK-18 — Build the WorldHealthBar prefab
- [x] TASK-19 — Build the DamageFloater prefab
- [x] TASK-20 — Assemble the World scene
- [x] TASK-33 — Load the World scene from Character Select
- [x] TASK-48 — Integrate PC HUD reskin, wheel badges/page nav, and `ShaiyaLoadingOverlay`
- [x] TASK-49 — Integrate `ShaiyaPcInventoryModal` and item icon extraction

### Validation

- [x] TASK-21 — PlayMode entity sync tests
- [x] TASK-22 — PlayMode locomotion and reconciliation tests
- [x] TASK-23 — PlayMode combat flow tests
- [x] TASK-24 — PlayMode camera gesture tests
- [x] TASK-25 — PlayMode frame budget test
- [x] TASK-50 — Complete or scope remaining PC VFX parity (`Q-11`, resolved by `D-20`)
- [x] TASK-52 — Fix remaining EditMode and PlayMode test failures before full sign-off (`SC-06`)
- [x] TASK-51 — Run full EditMode + PlayMode suites (`ArtPipeline` included) after `FrameBudgetTests` profiler fix
- [x] TASK-26 — Device verification
- [x] TASK-27 — Full suite run and CHANGELOG

---

## 3. Findings to Fix

From [verify.md](./verify.md) (`v1`, 2026-11-17):

- [x] **Finding #1 (BLOCKER)** — Wire `DeathController.ApplyHealth` & `ConfirmRespawn`, fix `HP = 0` server->client death trigger (or emit lethal `DamageResult` / read `ResourceUpdate` in `WorldBootstrap`), and add the death overlay / Respawn prompt UI (`AC-46`, `AC-47`, `FR-13`, `D-19`) — fixed 2026-11-17
- [x] **Finding #2 (BLOCKER)** — Bind `MobileInputManager.ActionSlot` in `WorldBootstrap.BindInput`, surface `CastRefusal` feedback, render cast progress bar from `ReadyTime`, and drive `CombatActionWheel.SetCooldown` (`AC-21`, `AC-23`–`AC-25`, `AC-27`, `AC-35`, `FR-10`) — fixed 2026-11-17
- [x] **Finding #3 (BLOCKER)** — Eliminate per-frame managed heap allocations flagged by `FrameBudgetTests.APopulatedScene_AllocatesNothingPerFrame` (`UpdateExpAndBlessHud` / `SyncTargetFrameHud` string formatting and profiler discrepancy) (`AC-31`, `AC-59`, `NFR-03`, `TASK-51`) — fixed 2026-11-17
- [x] **Finding #4 (REQUIRED FIX)** — Wire `PlayerLocomotion.ApplyServerPosition` for regular server movement updates and handle server cast rejection (`AC-13`, `AC-26`, `EC-03`) — fixed 2026-11-17
- [x] **Finding #5 (REQUIRED FIX)** — Remove/gate unconditional client-side `AwardMobKillExpAndBless` progression (`D-02`, `FR-17`) and reconcile `WorldBootstrap.Awake` entity/healthbar pool caps (`1024`/`512`) with `NFR-03` (`50`/`20`) (`AC-30`, `AC-31`) — fixed 2026-11-17
- [x] **Finding #6 (REQUIRED FIX, v1)** — Guard `ShaiyaPcHudStyler.RefreshPortraitCamera` under `GraphicsDeviceType.Null`, resolve `Q-11` / `TASK-50` VFX parity scope, and run full Unity EditMode + PlayMode suites cleanly *(superseded by `v2` Finding #1: `GraphicsDeviceType.Null` fixed, `Q-11` closed via `D-20`, `ArtPipeline` passed `104/104` on `f0da464`; only the `20` legacy `T00002`/`T00003` HUD/Input assertions and port-`30800` skips remain open)*

From [verify.md](./verify.md) (`v2`, 2026-11-18):

- [x] **Finding #1 (REQUIRED FIX)** — Align `20` legacy `T00002`/`T00003` HUD/Input test assertions (`11` EditMode + `9` PlayMode) against the owner-locked `HUDCanvas` (`§14 Do not change`), without altering `HUDCanvas.prefab` or runtime HUD controls — fixed 2026-11-18 (`EditMode !ArtPipeline` `749/749`, `PlayMode` `225/228` [`0` failed, `Input` `21/21`, `3` `DemoServerFactionWalkTests` skipped while port `30800` occupied])

From [code-review.md](./code-review.md) (`v1`, 2026-11-18):

- [x] **Finding #1 (HIGH)** — Ensure `DeathRespawnPopup` (`Popup.prefab`) exists in `World.unity` with `m_DeathPrompt` wired (`WorldSceneBuilder`) and load from `Resources` (never `#if UNITY_EDITOR` `AssetDatabase` / empty `RectTransform` fallback on device) ([WorldBootstrap.cs:614-669](../../../../../shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L614-L669)) — fixed 2026-11-18
- [x] **Finding #2 (HIGH)** — Release/destroy the portrait `RenderTexture` and cache/clean decoded `Texture2D` instances inside `ShaiyaPcHudStyler.Reset()` + `WorldBootstrap.OnDestroy()` ([ShaiyaPcHudStyler.cs:76-114,170-197,1081-1111](../../../../../shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs#L170-L197)) — fixed 2026-11-18

**Optional, not scheduled:** [verify.md](./verify.md) Improvement #1 (`ShaiyaPcInventoryModal` prefab conversion), [code-review.md](./code-review.md) `2` MEDIUM (`Finding #3` procedural `ShaiyaPcInventoryModal`, `Finding #4` per-frame `ResolveEquippedAttackRange()` & `WorldBootstrap.cs` split) + `1` LOW (`Finding #5` field layout/stale comments/dead test init), and Out-of-Scope Suggestion #1 (`T00009` / `T00010`)

---

## 4. Waiting On

- **Ticket closed (`52/52` tasks complete):** Automated `EditMode` **855/855** (all categories incl. `ArtPipeline`), `PlayMode` **232/232** (`0` failed, `0` skipped with port `30800` free), and `DevServer` **74/74** pass; owner confirmed manual `TASK-49` (`AC-58`) and device `TASK-26` (`MT-01`–`MT-05`) complete, and `CHANGELOG.md` `[0.10.0]` is finalized (`TASK-27`). Non-blocking follow-up items below remain documented for live server capture and future tickets:
- **Upstream tickets — all five have landed.** T00001, T00002, T00003 and T00004 are Done; T00005 is 32/35 with verify ✅ PASS, and its one open task (TASK-34) does not touch the entity feed. This is no longer a blocker (spec A-01, confirmed 2026-11-10).
- **Q-01 — `.svmap` / `.wld` terrain ownership — RESOLVED for Map 1 (v1.2).** Map 1 `.wld`, `.svmap`, and `.SMOD` terrain, props, spawns, and NPCs are decoded and built (`FR-12`); remaining 81 maps stay out of scope (D-01).
- **Q-04 — Pool caps (`NFR-03`) — RESOLVED (2026-11-18).** Standalone `WorldBootstrap` script defaults remain `50` entities / `20` health bars / `40` floaters (`CombatFlowTests`), while `World.unity` (`WorldSceneBuilder`) serializes `m_EntityCap = 200` / `m_HealthBarCap = 200` to match `world.py` (`MAX_VISIBLE = 120` within `170 m`, `200-cap client pool`).
- **Q-09 — RESOLVED in v1.2.** `ROADMAP.md` updated to align `T00006` (Combat, World Scene & Entity Synchronization) and `T00007` (Character Creation & Deletion).
- **Q-07 — RESOLVED in v1.2 (FR-13, D-19).** Player death & server-authoritative respawn (`DeathController`, `RespawnRequest`/`RespawnResponse`) implemented.
- **Q-10 — RESOLVED in v1.2 (FR-17).** `tools/DevServer/world.py` and `dev_server.py` now simulate Map 1 entities, NPCs, combat, respawn, equipment, and DB weapon enchant.
- **Q-11 — RESOLVED (2026-11-18, `D-20`).** (a) User locked `T00006` at current PC VFX scope (`count.png` atlas, `attack.EFT` hits, `DA_target_transformation.EFT` mount flash with `PresentationScale = 1f` and `Emitters[0].EmitterScale = 0.22f`, and `Weapon.Seff` spear `+5`–`+10` glow) and deferred non-spear `Weapon.Seff` types, weapon trails, skill/buff/monster/environment `.EFT`s, and exact native EFT scale/transform parity to follow-up ticket `T00020` (`TASK-50` ticked). (b) `FrameBudgetTests.APopulatedScene_AllocatesNothingPerFrame` profiler discrepancy diagnosed and fixed in `/webkit-fix` (`3/3` standalone pass at `0 B` GC; full suites cleared in `TASK-51`).
- Q-02 — explicit entity state and position sequence — provisional fields defined in FR-09 and exercised in `FakeShaiyaServer` and `tools/DevServer/world.py`; a live `ps_game.exe` capture may rename or re-type them
- Q-03 — Server movement tick rate and update frequency — tunes the 2.0 m / 0.2 s thresholds (A-04); does not block
- Q-05 — Are critical, miss, block and heal distinguished in the damage packet? — `Kind` byte provisional (Block/Heal retain fallback visuals)
- Q-06 — Are boss creatures (`Alcarian`, `Belizabeth`, `CrypticOne`) in scope? — out of scope here; a follow-up ticket
- Q-08 — What unit are `SkillDef.ReadyTime` (byte) and `ResetTime` (short)? — unconfirmed against live `ps_game.exe` (A-08)
- **TASK-26 — device verification is not possible in this environment.** MT-01 to MT-05 need a mid-range Android device; none is attached. The frame-rate halves of SC-01 and AC-31 are unproven — `FrameBudgetTests` asserts the allocation and no-instantiation halves, which are measurable headless, and says so in its own docstring.
- **TASK-27 — CHANGELOG and version bump deliberately not applied.** Versioning is `auto`, and the level is **MINOR** (`0.9.0 -> 0.10.0`, build 9 -> 10, from base `origin/main`). Not written yet while `TASK-52`, `TASK-51`, and `TASK-26` remain open. Note T00007's branch also bumps 0.9.0 -> 0.10.0, so whichever merges second must recompute.
- **Generated art & Addressables prerequisite:** `Assets/Art/Generated/` is gitignored; run `Shaiya > Build Character Prefabs`, `Build Weapon Art`, and Map 1 `Shaiya > ...` builders before running `ArtPipeline` or non-fast full suites.
- Plan §9 Commands for the User: Q-08 / live `ps_game.exe` capture (non-blocking), Map 1 + T00004 generated art/Addressables build, full suite run (`TASK-51`), and mid-range Android device verification for `MT-01` to `MT-05` (`TASK-26`).

---

## 5. Activity Log

- 2026-11-18 · `/webkit-summarize T00006` · Wrote `summary.md` v1 (reconciled `813` branch diff files with `plan §3`, architecture decisions `D-01`–`D-20`, review constraints, open items, future improvements, source index) · spec Done, plan Done

- 2026-11-18 · Ticket closeout (`TASK-49`, `TASK-26`, `TASK-27`) · Stopped port-`30800` listener (`PID 14513`) and verified full suites (`EditMode` **855/855** incl. `ArtPipeline`, `PlayMode` **232/232** `0` failed / `0` skipped, `DevServer` **74/74**); owner confirmed manual `TASK-49` (`AC-58`) & Android device `TASK-26` (`MT-01`–`MT-05`); finalized `CHANGELOG.md` `[0.10.0]` (`TASK-27`); marked `spec.md`, `plan.md` (`52/52`), `ROADMAP.md`, and `task.md` **Done**

- 2026-11-18 · `/webkit-refactor T00006` · v1 (`code-review` MEDIUM `#3`–`#4`): authored `Resources/UI/ShaiyaPcInventoryModal.prefab` (`PcInventoryModalBuilder`) + `DeathPromptView`/`OfflineWorldSimulation`/`WorldMountPresenter` + cached `PrimaryAttack.AttackRange` outside `Update()`; `refactor.md` → **✅ BEHAVIOR PRESERVED** (`EditMode !ArtPipeline` `751/751`, `PlayMode` `229/232`, `graphify update .` `6066` nodes / `17591` edges)

- 2026-11-18 · `/webkit-fix T00006 --code-review` · Findings `#1`–`#2` fixed (`DeathRespawnPopup` wired in `World.unity` + `Resources/UI/DeathRespawnPopup.prefab`; `ShaiyaPcHudStyler` portrait `RenderTexture` release & `Texture2D`/`Sprite` cache + `WorldBootstrap.OnDestroy()` cleanup) · `EditMode !ArtPipeline` **751/751 passed** (`0` failed), `PlayMode` **227/230 passed** (`0` failed, `3` `DemoServerFactionWalkTests` skipped on busy port `30800`); `code-review.md` → **APPROVED WITH COMMENTS (after fix pass v1.1)** · `spec.md` §14/§16 updated · `graphify update .` (`5995` nodes / `17378` edges) · spec Draft, plan In Progress

- 2026-11-18 · `/webkit-code-review T00006` · v1 full branch review (`origin/main` `2301c6c` .. `HEAD` `ee09de1`, `774` files): **CHANGES REQUIRED** — 0 CRITICAL, 2 HIGH (`#1` `DeathRespawnPopup` missing from `World.unity` / `#if UNITY_EDITOR` device fallback; `#2` `ShaiyaPcHudStyler` `RenderTexture`/`Texture2D` leak on reload), 2 MEDIUM (`#3` procedural `ShaiyaPcInventoryModal`, `#4` per-frame `ResolveEquippedAttackRange()` / `WorldBootstrap.cs` size), 1 LOW (`#5` style/stale comments/dead test var), 1 INFO (`>40`-file `Not reviewed:` boundary); `task.md` updated · spec Draft, plan In Progress

- 2026-11-18 · `/webkit-fix T00006 --verify` · Finding #1 (`20` legacy `T00002`/`T00003` HUD/Input test assertions across 8 test files) fixed without modifying `HUDCanvas.prefab` or runtime HUD controls · `EditMode !ArtPipeline` **749/749 passed** (`0` failed), `PlayMode` **225/228 passed** (`0` failed; `Input` `21/21`, `3` `DemoServerFactionWalkTests` skipped while port `30800` listener held socket); `verify.md` → **✅ PASS (2 AC pending manual check) (after fix pass v2.1)** · `spec.md` §14/§16 updated · `graphify update .` (`5980` nodes / `17319` edges) · spec Draft, plan In Progress

- 2026-11-18 · `/webkit-verify T00006` · v2 full against `f0da464` (`spec.md` v1.2): **⚠ PASS WITH FIXES** — 0 BLOCKER, 1 REQUIRED FIX (`Finding #1`: `20` legacy `T00002`/`T00003` HUD/Input test assertions against owner-locked `HUDCanvas` + `3` port-`30800` PlayMode skips blocking `SC-06`); verified `EditMode !ArtPipeline` **738/749** (`10/10` `WorldSceneTests`, `0` non-HUD failures), `EditMode ArtPipeline` **104/104**, `PlayMode` **216/228** (`Combat` `35/35`, `Entities` `19/19`, `UI` `51/51`, `Art` `2/2`, `Core` `1/1`, `Network` `96/96` executed / `3` skipped port `30800`, `Input` `12/21`), and `DevServer` **74/74**; `58/60` ACs met, `2` pending §6 manual checks (`AC-31` FPS half / `MT-05`, `AC-58` `TASK-49`). Phase 7 Case 1 spec consistency sync applied to `spec.md` (`FR-15`–`FR-17`, `NFR-03`, `AC-60`, `§16`) and `plan.md` rev 6 (`TASK-27`, `§9`, `§10`) · spec Draft, plan In Progress

- 2026-11-18 · NPC walk & nameplate fix · Fixed `World.unity` `[WorldBootstrap]` caps (`m_EntityCap: 50 -> 200`, `m_HealthBarCap: 20 -> 200`) and `WorldSceneBuilder.cs` to match DevServer `MAX_VISIBLE = 120` (stopping `EntitySyncService.Sync()` per-frame shell eviction/rebind that snapped walking NPCs back to `Idle` and exhausted NPC nameplates), while keeping `WorldBootstrap` standalone defaults at `50/20` (`NFR-03`); added `TakeHealthBar()` stale-alias cleanup in `WorldBootstrap.cs` + `WorldBootstrap_Map1StreamedNpcs_KeepNamesAndWalkSmoothlyWith200Cap` regression in `CombatFlowTests.cs`. Verified `CombatFlowTests` **8/8** PlayMode and `WorldSceneTests` **8/8** EditMode

- 2026-11-18 · Owner restore request · Restored `HUDCanvas` and HUD sub-prefabs/scripts/scenes/tests (`CombatActionWheel.cs`, `SideUtilityBar.cs`, `HudStyleBuilder.cs`, `ScaffoldBuilder.cs` excl. `BuildLoadingOverlayPrefab()`, `HUDCanvas.prefab`, `CombatActionWheel.prefab`, `SideUtilityBar.prefab`, `QuickPotionBar.prefab`, `VirtualJoystick.prefab`, `Bootstrap.unity`, `World.unity`, plus the 7 HUD test files) back to the pre-A1 custom design (`162/264`, `1/5`, 6 utility buttons, `Joystick (123, 166) 210x210`), keeping `LoadingOverlay.prefab`/`LoadingOverlayView` and all non-HUD fixes intact. Verified `EditMode` **`840/851`** (`0` non-HUD failures; `11` legacy `T00002`/`T00003` HUD/wheel assertion mismatches against the kept HUD layout)

- 2026-11-18 · `/webkit-specify T00006` · Spec v1.2 (**Minor** drift sync) and plan rev 5 (52 tasks, 57 file rows): updated `D-17`/`D-20`/`AC-54` (`MountSummon` `PresentationScale = 1f` + `Emitters[0].EmitterScale = 0.22f`), recorded `LoadingOverlayView` + authored `Resources/UI/LoadingOverlay.prefab` (`ScaffoldBuilder.BuildLoadingOverlayPrefab()`), `PcWeaponGlowPlayer.AutoTickCamera`, `GameDatabase.ResetForTests()`, `CharacterSelect.unity` `ShieldMount` layer `8`, ergonomic HUD prefabs, and `TASK-52` test alignments; left all `49` ticked `[x]` tasks untouched · spec Draft, plan In Progress

- 2026-11-18 · `/webkit-implement T00006` · Cleared `TASK-52` & `TASK-51` (`49/52` tasks ticked; resolved HUD/wheel 18 failures per A1, `PcCombatEffectsTests` MountTransition per A2, `ShaiyaLoadingOverlay` -> `LoadingOverlay.prefab` + `LoadingOverlayView` / `CharacterDaisPreview` + `PcWeaponGlowPlayer.AutoTickCamera` / `CharacterSelect.unity` `ShieldMount` layer / `DemoServerFactionWalkTests` roster `3 -> 4` per A3, plus `PlayerEntity` headless stance timer, `PcWeaponGlowTests` Spear `+20` lookup, `WeaponArtTests`/`ScreenPrefabTests` non-shield mount filter, and `GameDatabase.ResetForTests()`). Verified full `EditMode` **853/853** (incl. `ArtPipeline`), full `PlayMode` **227/227**, and `DevServer` **74/74**; updated `graphify update .` (`17040` nodes / `32334` edges) and `ROADMAP.md`. Open: `TASK-49` (`AC-58` manual), `TASK-26` (device), `TASK-27` (SemVer/CHANGELOG recommended — not bumped yet) · spec Draft, plan In Progress

- 2026-11-18 · `/webkit-specify T00006` · Spec v1.2 (**Minor**) and plan rev 4 (+1 task `TASK-52`, 51 → 52, 56 → 57 file rows): resolved `Q-11` (`TASK-50` ticked via `D-20`, deferring non-spear `Weapon.Seff` / trails / skill-buff-monster `.EFT`s / native transform parity to `T00020` and recording `FrameBudgetTests` profiler resolution), locked `NFR-03` caps at `50/20/40` (`Q-04`), added `TASK-52` to clear the remaining 9 EditMode + 11 PlayMode failures inside `T00006` (`SC-06`), documented `/webkit-fix` additions (`SkillCastReject` `1291`, `GameClient.LocalPlayerMoved`, `DeathRespawnPopup`, `PcCastBar`) and `SideUtilityBar`/`HudIcons` HUD updates in `spec.md`, cleaned stale v1.1 `Not Included` items, and updated `ROADMAP.md` (`T00006` status + `T00020` follow-up row) · spec Draft, plan In Progress

- 2026-11-17 · `/webkit-fix T00006 --verify` · Fixed Findings `#1`–`#5` and partial `#6` (`ShaiyaPcHudStyler` `GraphicsDeviceType.Null` guard + `GameDatabase` CWD fallback + `WorldBootstrap` death/ActionSlot/cast-bar/cooldown/reconcile/cast-reject/caps/EXP gating + `FrameBudgetTests` retirement warmup + `GameClient`/`PacketSerializer`/`DevServer` `SkillCastReject` `1291`). Verified: `DevServer` **74/74**, `EditMode Combat+Network` **240/240**, `PlayMode.Combat` **34/34**, `FrameBudgetTests` **3/3**, `TerrainTests -nographics` **2/2**, full `PlayMode` **213/227** (`0` Combat/Entities/Network/HUD-visual failures). Closed `#1`–`#5` in `verify.md` → **⚠ PASS WITH FIXES (after fix pass v1.1)**; ticked `TASK-34`, `TASK-38`, `TASK-39`, `TASK-41`, `TASK-45`, `TASK-48` (`38/51`); Finding `#6` (`Q-11`/`TASK-50` VFX scope & full `ArtPipeline` EditMode run) open · spec Draft, plan In Progress

- 2026-11-17 · `/webkit-verify T00006` · v1 full (spec v1.2): **❌ FAILED** — 3 BLOCKER (`#1` DeathController wiring/prompt, `#2` ActionSlot/cast-bar/cooldown/refusal wiring, `#3` `FrameBudgetTests` GC alloc + per-frame HUD strings) and 3 REQUIRED FIX (`#4` `ApplyServerPosition`/cast rejection, `#5` client-side EXP & pool cap override, `#6` Q-11 VFX/`TerrainTests -nographics`/full suite re-run); DevServer tests **74/74 OK**; ticked `TASK-37` in `plan.md` & `task.md`; Unity suites not run (Editor lockfile open) · spec Draft, plan In Progress

- 2026-11-17 · `/webkit-specify T00006` · Spec v1.2 (**Major**) and plan rev 3 (+18 tasks, 33 → 51, 44 → 56 file rows) reconciled with all new `T00006` branch & working-tree work: Map 1 `.wld`/`.svmap`/`.SMOD` terrain/props/grass/sky/day-night/water/monsters/NPCs (FR-12), death/respawn (FR-13), armor/cape/weapon/shield/mount visuals & `Weapon.Seff` spear glow (FR-14), PC HUD/inventory/loading overlay (FR-15), PC `count.png` & `attack.EFT`/`DA_target_transformation.EFT` feedback (FR-16), and DevServer simulation (FR-17). Resolved Q-01 (Map 1), Q-07, Q-09 (`ROADMAP.md` updated), and Q-10; opened Q-11 for remaining VFX & frame-budget check · spec Draft, plan In Progress

- 2026-11-17 · oversized mount flash correction · Owner's live screenshot disproved the adequacy of the prior preview. Added mount-only 0.15 presentation scale, preserving source timing/textures and combat/weapon scales. Four focused Unity methods passed, including a new full-lifetime ray-bounds regression. Exact PC mesh transform parity remains unverified; this is an explicitly documented mobile containment adjustment.

- 2026-11-17 · owner-requested Character Select and mount effects · Added owned roster enchant with older-packet compatibility and shared preview-layer Seff glow. Inspected native SetVehicle/RemoveVehicle, then imported original effect 124 (`DA_target_transformation.EFT`) for successful mount and dismount. Fixed mesh selection to use the EFT mesh index, preserving original transformation 3DE rays. Server tests **31/31**; **8 focused Unity methods passed** through the open Editor; Character Select and mount GPU previews captured. No full button/device or live PC side-by-side validation claimed. Details and source addresses in `combat-feedback.md`.

- 2026-11-17 · final combat display validation · **18/18** damage-display tests pass, including managed allocations through the actual atlas prefab after warm-up. PlayMode combat **28/29**: combat flow **6/6** and frame budget **3/3** pass; the remaining failure is an existing portrait RenderTexture creation under `-nographics`. Full test commands, result paths and unfinished VFX scope are recorded in `combat-feedback.md`.

- 2026-11-17 · owner-requested PC combat feedback extension on `T00006` · Inspected the bundled PC executable and atlas before editing mobile, then checked the supplied Spelunkern/Shaiya-Core repository. Documented native renderer addresses and remaining effect-format gaps in `combat-feedback.md`. Reused the existing fixed floater pool and prefab pipeline; added original silver digits, gold Critical/red Miss artwork, 1.5× critical size, immediate one-second fade, 0.3-unit rise, camera facing, bounded per-target spacing and mesh-height positioning. Server values and combat calculations are unchanged. Damage display tests: **17/17 pass**; combat EditMode: **137/138**, with the existing default database-path test unable to locate `gamedefs.db`. Full EditMode attempt stopped at the required five-minute limit while art fixtures regenerated. Full particle/VFX parity and device FPS remain unverified and unfinished; no version bump applied to this partial extension.

- 2026-11-12 · weapon stance **reverted**, shield grip fixed (owner correction) · The owner checked Shaiya Core PC: a character stands in the plain `_000_normal` after entering the game whatever it carries, and the weapon simply hangs — the `*ready` clips are combat stances, not the standing idle. The stance picker added earlier the same day was wrong and is gone (`WeaponStance`, `PlayerEntity.SetWeaponStance`, the `WorldBootstrap` call and the four stance fixtures); `PlayerEntity` resolves `_000_normal` / `_002_run` again as it did before. **The real defect was the grip, not the pose.** A shield's `.3DO` puts its origin on the plate's *rim*, not its boss, so hung straight off the hand mount the plate floated a radius clear of the hand and read as unheld in the plain stand — the owner's "lapas". `WeaponArming.ShieldGripOffset` now pulls the mount back by the plate's own centre turned into the hand's frame, which lands the boss in the fist for any shield look, and `ShieldMountRotation` is a plain half-turn about Z (0, 0, 180) so the face leaves the arm. Checked on `Human` and `HumanFemale` in stand, walk, run, the one-handed combat stance and both Character Select dais poses · EditMode 787/787, PlayMode 219/222

- 2026-11-12 · weapon and HUD display pass (owner request) · **Weapon stance.** Added `WeaponStance` (`Assets/Scripts/Data/`): the item's `Type` picks the body's idle and run clips, the way Shaiya PC does it — a drawn weapon is never sheathed, so a spear stands in `048_spready` / `054_sprun`, one hand in `034_onready` / `040_onrun`, two in `023_thready` / `029_thrun`, dual in `041_duready` / `047_durun`; staff and bow keep `000_normal`, whose only ready clips are cast and draw wind-ups. `PlayerEntity.SetWeaponStance` resolves those first and falls back to the empty-handed pair, which the Vail, Elf and Ranger rigs need (their classes cannot hold those weapons). `WorldBootstrap.EquipLocalPlayer` sets it. This is what made the Fighter's spear lie flat through the body: the mesh was right, the pose was the empty-handed idle. **Shield.** `WeaponArming.ShieldMountRotation` (20, 0, 180) in the mount's own frame — the plate is authored face along +Y and rim along +X, so it needed half a turn about Z and a 20° tilt; measured on `Human` and `HumanFemale` in `_034_onready` and verified on both. The per-scene `shieldRotation` / `shieldOffset` fields were never tuned and are gone from `CharacterDaisPreview` and `WorldBootstrap`. **HUD.** `ShaiyaPcHudStyler` now scales every piece by one factor that fits the whole sprite in the rect the prefab budgets (`FitScale`) instead of magic 0.5 / 0.65 halves, and fits every label to its box (auto-size, no wrap, ellipsis) — the prefab's fixed type was sized for the 260 dp frames and spilled out of every groove and off the target plate. The minimap ring is cropped whole at 189 x 159 (a square 172 crop cut off its zoom cluster), the radar sits on the ring's real hole, the plate under it keeps `main_servertime`'s own 144 x 33 aspect, the dead "Keo / Illin Lake" placeholder is hidden, and the radar scrolls by the map's real size and steps zoom on a tap (the PC + / - buttons are far under 48 dp). Tests: `WeaponStanceTests`, `WeaponStanceClipTests`, `WeaponStancePlaybackTests`, `WeaponArmingShieldTests`, `PcHudLayoutTests` · EditMode 809/809, PlayMode 223/226

- 2026-11-10 · `/webkit-implement T00006` · Built 31 of 33 tasks on branch `T00006` (worktree, based on `origin/main` 2301c6c). Added the in-world packet surface (FR-09: 6 packets, opcodes, `WorldState` fields, `GameClient` dispatch and sends), pooling, entity projection, reconciliation, orbit camera, targeting, casting, auto-attack (FR-10), pooled floaters and bars, the generated World scene and 3 prefabs, and the Character Select -> World entry (FR-11). EditMode **587/596**, PlayMode **203/206**; all 11 failures pre-existing (generated art absent from a fresh clone). Four defects found and fixed by the new tests: a stale move sequence logged as an unknown entity; a `m_Name` serialized field colliding with `UnityEngine.Object`; a boxed dictionary enumerator allocating every frame; a camera raycast firing before physics synced. **TASK-26 (device) not possible here; TASK-27 (version/CHANGELOG) deliberately not applied** · spec Draft, plan In Progress
- 2026-11-10 · `/webkit-specify T00006` · Re-ran against `main` at 0.10.0. Spec v1.1 (**Major**): T00005 ships only `EntityUpdate` and `EntityRemove`, so the in-world packet surface v1.0 assumed does not exist — added FR-09 (the client builds it, provisional opcodes, D-08), FR-10 auto-attack and FR-11 world entry, with AC-33 to AC-42 and EC-06; corrected §8 Database to the real `skill_defs` columns (`ReadyTime`, `ResetTime`, `AttackRange`, `SP`, `MP` — v1.0's `CastTime`/`CoolTime`/`Range`/`Use*` do not exist) and entity ids to `uint`; narrowed §14's network ban to additive work. Plan rev 2: +6 tasks (27 → 33), TASK-10 unblocked, every Reuse Map row re-verified · spec Draft, plan Draft
- 2026-10-25 · `/webkit-specify T00006` · Created spec v1.0 and plan rev 1 (27 tasks, 33 files) from context.md v1.0; scoped to a one-map vertical slice (D-01) with the server authoritative over all damage and spawning (D-02), 25 of 27 tasks executable against a blockout map · spec Draft, plan Draft
