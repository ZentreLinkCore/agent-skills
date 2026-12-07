# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00023 (shaiya-mobile) |
| Investigation Type | Bug / Regression (URP shader stripping + missing VFX catalog materials + Gatekeeper authoritative teleport handshake) |
| Severity | HIGH — combat kills flash a giant solid magenta (`#FF00FF`) quad on Android builds, 40+ combat skills throw null-material draw errors causing VFX flickering/drops, and Gatekeeper teleportation fails or hangs when the authoritative handshake times out, rejects on proximity, or misclassifies NPC fallback models |
| Affected Area | World Combat VFX, Day/Night Lamps & Gatekeeper Teleport · `Combat` & `DevServer` · frontend (Unity URP / C# / Asset Catalog) & DevServer Python |
| Branch Analyzed | `main` at `6690cf8` (`shaiya-mobile`, synced with `origin/main`) |
| Investigation Date | 2026-12-07 |
| Investigation Run | v1.1 — fix pass 2026-12-07 by /webkit-fix: Fix Plan applied; not re-reviewed |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

Fix pass v1.1 (2026-12-07): §7 Fix Plan applied by `/webkit-fix` and verified with DevServer unit tests + Unity `6000.6.8f1` EditMode tests (`TeleportWorldLoadingTests` 8/8 passed, `PcCombatEffectsTests` 18/18 passed — 26/26 green).

Two related groups of defects were traced and confirmed with source, asset, and database evidence. First, the giant solid magenta (`#FF00FF`) quad flashing in combat and the flickering/bright orb artifacts are caused by: (a) `ShaiyaWorldVfx.cs` (and sibling runtime VFX scripts) calling `Shader.Find("Universal Render Pipeline/Particles/Unlit")` / `Shader.Find("Universal Render Pipeline/Unlit")` even though **0 of 7,640 `.mat` assets** and **0 entries in `GraphicsSettings.asset` `m_AlwaysIncludedShaders`** reference those shaders, so Android builds strip them and `ShaiyaWorldVfx.cs:415` falls back to the Built-in non-URP shader `Legacy Shaders/Particles/Additive` (which renders solid magenta in URP); (b) `Assets/Resources/PcCombatEffects.asset` containing **105 broken material references** to **4 missing GUIDs** across 40+ skills (including Fighter skills) with no null guard before `Graphics.DrawMesh` in `PcCombatEffectPlayer.cs:1194`, throwing per-frame `ArgumentNullException`s that abort the active VFX tick loop and cause flickering; and (c) `ShaiyaDayNightCycle.cs:99,373` rendering night lamp glow quads at `renderQueue = 1080` (before opaque geometry `2000`) with a stripped `URP/Unlit` shader and `Update()`-phase billboarding. Second, Gatekeeper teleportation fails/hangs because commit `9d50c33` switched `GatekeeperModal.OnDestinationClicked()` to block indefinitely on `_awaitingTeleport = true` waiting for provisional opcode `1624` (`GatekeeperTeleportResponse`) with no timeout/recovery (permanently hanging against any non-restarted `dev_server.py` or dropped packet), compounded by a wrong Gatekeeper fallback model ID (`28`) in `WorldBootstrap.cs:2981` (none of Map 1's 5 Gatekeepers use model `28`) and a tight `7.5m` server proximity check (`world.py:2447`). The minimal safe fix is to add the URP unlit/particle shaders to `AlwaysIncludedShaders` (or reference `Shaiya/PcCombatEffect` / a packaged URP material), remove non-URP `Legacy Shaders/*` fallbacks, null-guard and repair the 4 missing material GUIDs in `PcCombatEffects.asset`, fix night-lamp queue/billboarding, and harden `GatekeeperModal` with a timeout/reset + `WorldBootstrap` Gatekeeper fallback + `DevServer` restart/proximity alignment.

---

## 2. Issue Description

- **Reported Symptom:**
  1. User screenshots (`media_1796656491392_a6ea8417.jpg` and `media_1796656507913_4e8ad8b1.jpg`) + report: *"please investigate this bug, basin ana naay mag sege og kidlap kidlap"* (something keeps flickering/flashing: Screenshot 1 shows an overly bright glowing yellow-white orb near an archway at night; Screenshot 2 shows a huge solid bright magenta `#FF00FF` rectangle flashing across the combat scene on a lethal `CRITICAL HIT!! 2169`).
  2. Follow-up report: *"pa labot nalang sad ko sa investigation about sa teleport bug, dili maka teleport using gatekeeper"* (cannot teleport using Gatekeeper).
- **Expected Behavior:**
  1. Combat kill/respawn/resurrection VFX (`ShaiyaWorldVfx`), skill VFX (`PcCombatEffectPlayer`), and night lamps (`ShaiyaDayNightCycle`) render smoothly with URP-compatible transparent/additive shaders on Android APK builds without magenta fallback quads, null-material draw exceptions, or depth-queue flickering.
  2. Clicking a destination in `GatekeeperModal` deducts Gold authoritatively via `DevServer`, teleports the player to the destination coordinates, and closes the modal; if the server rejects or does not respond, the modal surfaces a clear status message and remains usable instead of locking indefinitely.
- **Actual Behavior:**
  1. On Android APK builds (`shaiya-eternal-reign.apk`), lethal combat hits (`SpawnMobKillEffect`) flash a solid magenta `#FF00FF` quad; casting any of 40+ skill sequences in `PcCombatEffects.asset` hits missing material GUIDs and aborts `PcCombatEffectPlayer.Tick()`; night lamps render as opaque-looking bright orbs at `renderQueue = 1080` and lag 1 frame behind camera rotation.
  2. Clicking Teleport in `GatekeeperModal` either gets permanently stuck on `"Teleporting to <Dest>..."` (`_awaitingTeleport = true` with no timeout when the server does not answer opcode `1623`), gets rejected with `"Too far from NPC"` when 10 Hz movement lags past `7.5m`, or hides the Gatekeeper dialog button if `TryGetNpcByName` misses and hits the wrong `model == 28` fallback.
- **Steps to Reproduce:**
  1. Build and run `shaiya-eternal-reign.apk` on Android, enter Map 1 (Erina) at night (`SyncToRealClock = true`), observe glowing orbs near arches/lamps, and kill a monster with a Fighter melee/skill hit (`CRITICAL HIT!!`).
  2. Open a Gatekeeper NPC (`Londa Marshal`, `Jenia Wendy`, `Karena Chavi`, `Ruter Kcongc`, or `Vollmond Fischer`) and tap `Teleport` on any destination row (especially against a `dev_server.py` instance started before commit `9d50c33`, or while near the `6.0m–7.5m` modal range boundary).
- **Reproduced:** YES — proven by static asset/shader/GUID audits on `shaiya-mobile/Assets/` and `ProjectSettings/GraphicsSettings.asset`, SQLite + `.svmap` verification of Map 1 Gatekeepers, and code-path tracing (DevServer unit tests `test_world.py` and `test_dev_server.py` pass for the happy path, confirming the failure lies in runtime shader stripping, missing asset GUIDs, and client/server handshake edge cases).
- **Frequency and Reach:** Always on Android APK builds for `ShaiyaWorldVfx` kills/respawns/resurrections and for any of the 40+ skills referencing the 4 missing material GUIDs; always for Gatekeeper teleport whenever connected to a pre-`9d50c33` server or whenever an authoritative response is missed/delayed.
- **First Seen:**
  - `PcCombatEffects.asset` missing material GUIDs: commit `3a4dbc4` (`T00021`, 2026-12-07).
  - Gatekeeper authoritative handshake regression: commit `9d50c33` (`fix(network): make warehouse vault and gatekeeper teleport server-authoritative`, 2026-12-07 20:48:56 +0800), partially hardened in `7b5fa68` (2026-12-07 21:01:52 +0800).

**Error / log excerpt:**

```text
Audit of shaiya-mobile/Assets/Resources/PcCombatEffects.asset:
  unique_mat_guids=478, missing_guids=4 (105 emitter references across 40+ sequences):
    f2ddbdf55520049958f3c143795651ea (44 refs — e.g. CA_bomb, CA_piercing, DA_target_burserkfighter, DA_target_dilcritical, IN_sa_power)
    b00f3084a113643b89c865712827287f (26 refs — e.g. AbsortionAura, DA_target_sattack#3, DA_target_pguard, MP_recover)
    0b6f20969285d4e1db3bc57055c17384 (25 refs — e.g. DA_target_pantera, DA_target_resurrection, IN_mc_white, IN_sb_deathly)
    f3f8090fe4e82431e980a35d8a9aba55 (10 refs — e.g. DA_target_tattack #1/#2/#3, Detonation)

Audit of all 7,640 .mat files in shaiya-mobile/Assets/:
  7033x Universal Render Pipeline/Simple Lit (8d2bb70cbf9db8d4da26e15b26e74248)
   602x Shaiya/PcCombatEffect               (9bd05f999dfed45dd8711f96ea0d5097)
     2x TextMeshPro/Mobile/Distance Field   (fe393ace9b354375a9cb14cdbbc28be4)
     2x Universal Render Pipeline/Lit       (933532a4fcc9baf4fa0491de14d08ed7)
     1x Shaiya/GrassWind                    (06774a57d8260433398c63b83e67fcae)
     0x Universal Render Pipeline/Particles/Unlit
     0x Universal Render Pipeline/Unlit

Audit of Map 1 Gatekeepers (1.svmap vs gamedefs.db npc_defs):
  type=2 tid=2  -> model=10 ('Londa Marshal')
  type=2 tid=33 -> model=66 ('Jenia Wendy')
  type=2 tid=32 -> model=65 ('Karena Chavi')
  type=2 tid=44 -> model=47 ('Ruter Kcongc')
  type=2 tid=91 -> model=24 ('Vollmond Fischer')
  (0 of 5 use model 28 hardcoded in WorldBootstrap.cs:2981)
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | `World.unity` or `FawkesMap1PortalEffect.asset` has a missing/broken shader causing the pink quad | `World.unity` references only URP `Lit.mat` (`31321ba15b8f8eb4c954353edc038b1d`); all 6 materials in `FawkesMap1PortalEffect.asset` reference `PcCombatEffect.shader` with valid textures | Ruled out |
| H2 | `ShaiyaWorldVfx.cs` (called on mob kill at `WorldBootstrap.cs:5120`) fails `Shader.Find("Universal Render Pipeline/Particles/Unlit")` in Android builds because that shader is unreferenced in `.mat` files and absent from `GraphicsSettings.asset` `m_AlwaysIncludedShaders`, falling back to Built-in `Legacy Shaders/Particles/Additive` (magenta in URP) or leaving `sharedMaterial` null | `ShaiyaWorldVfx.cs:414-417`; `GraphicsSettings.asset:29-36`; 0 of 7,640 `.mat` files use `URP/Particles/Unlit` or `URP/Unlit` | Confirmed |
| H3 | `PcCombatEffects.asset` has missing material references that throw `ArgumentNullException` in `PcCombatEffectPlayer.Draw()`, aborting `Tick()` and causing VFX flickering | 105 references to 4 deleted material GUIDs in `PcCombatEffects.asset`; `PcCombatEffectPlayer.cs:1187-1195` passes `material` directly to `Graphics.DrawMesh` without a null check | Confirmed |
| H4 | Night lamp glow orbs (`ShaiyaDayNightCycle.BuildNightLamps`) cause the bright orb / depth flickering in Screenshot 1 | `ShaiyaDayNightCycle.cs:94-100` uses stripped `URP/Unlit` fallback `Sprites/Default` (non-additive) with `renderQueue = 1080` (before opaque Geometry `2000`) and updates billboard rotation in `Update()` (`line 373`) before `OrbitCamera` `LateUpdate()` | Confirmed |
| H5 | `GatekeeperModal.prefab` has unwired `MoveButton`s or `PacketSerializer` wire-format mismatch with `DevServer` | `GatekeeperModal.prefab:1666-1691` wires all 5 `MoveButton`s; `PacketSerializer.cs:932-935, 1435-1448` matches `world.py:2915` (`<BHfffI`, 19 bytes) and `dev_server.py:1215` (`<IB`, 5 bytes); DevServer unit tests pass | Ruled out |
| H6 | `PlayerLocomotion.Teleport` is overridden by a `CharacterController` | `grep CharacterController` in `PlayerLocomotion.cs` and `WorldBootstrap.cs` returned 0 hits | Ruled out |
| H7 | Commit `9d50c33` introduced an unbounded `_awaitingTeleport` lock in `GatekeeperModal.cs:317-332` (no timeout, not reset on `CloseIfOpen()`, silently hangs if server doesn't answer opcode `1623` or drops it), plus `WorldBootstrap.cs:2981` wrong Gatekeeper model fallback (`28`) and tight `7.5m` server proximity (`world.py:2447`) | `GatekeeperModal.cs:66, 127-133, 317-333`; `dev_server.py:1213-1216`; `WorldBootstrap.cs:2799-2801, 2977-2986`; `1.svmap` + `gamedefs.db` query | Confirmed |

### Root Cause

1. **Pink Quad & Stripped Runtime Shaders (Bug 1A):** Runtime VFX builders (`ShaiyaWorldVfx.cs:414-417`, `ShaiyaDayNightCycle.cs:94,195,380`, `WeaponSwingTrail.cs:122-124`, `ShaiyaSkyAndEffects.cs:101-103,206-208`, `GatekeeperModal.cs:521-523`) resolve URP shaders exclusively via `Shader.Find("Universal Render Pipeline/Particles/Unlit")` and `Shader.Find("Universal Render Pipeline/Unlit")`. Because neither shader is listed in `ProjectSettings/GraphicsSettings.asset` (`m_AlwaysIncludedShaders`) nor referenced by any `.mat` asset in `Assets/`, Unity strips them from Android APK builds. In `ShaiyaWorldVfx.cs:415`, `Shader.Find` then falls through to the Built-in shader `Legacy Shaders/Particles/Additive`, which lacks a URP subshader and renders every particle quad (starting with `KillShockwaveRing` on mob death at `WorldBootstrap.cs:5120`) as solid magenta (`#FF00FF`).
2. **Broken Combat VFX Material GUIDs & Missing Null Guard (Bug 1B):** `Assets/Resources/PcCombatEffects.asset` contains 105 emitter material references pointing to 4 missing `.mat` GUIDs across 40+ skill sequences (including Fighter skills `DA_target_dilcritical`, `DA_target_burserkfighter`, `DA_target_sattack#3`, `DA_target_tattack`, `IN_sa_power`). `PcCombatEffectPlayer.cs:1187-1195` calls `Graphics.DrawMesh(_mesh, drawMatrix, material, ...)` without checking `if (material == null) return;`, throwing an unhandled `ArgumentNullException` every frame and aborting the `PcCombatEffectPlayer.Tick()` loop (`line 606-618`).
3. **Night Lamp Render Queue & Billboard Lag (Bug 1C):** `ShaiyaDayNightCycle.cs:99` assigns `renderQueue = 1080` (Background, before Geometry `2000`) to `Shaiya_LampGlowMat` with a stripped `URP/Unlit` shader (falling back to non-additive `Sprites/Default`) and rotates lamp quads in `Update()` (`line 373`) rather than `LateUpdate()`.
4. **Gatekeeper Teleport Handshake Lock & Fallback Mismatch (Bug 2):** `GatekeeperModal.OnDestinationClicked()` (`GatekeeperModal.cs:317-333`, introduced in `9d50c33`) sets `_awaitingTeleport = true` and waits indefinitely for `GatekeeperTeleportResponse` (opcode `1624`) or `NpcActionRejectPacket(action=14)` with no timeout, no recovery on `CloseIfOpen()`, and no handling when the connected server does not answer provisional opcode `1623` (e.g., an un-restarted `dev_server.py` process). Additionally, `WorldBootstrap.cs:2981` maps only `model == 28` to Gatekeeper (`NpcType == 2`) when `TryGetNpcByName` misses, whereas none of Map 1's 5 Gatekeepers use model `28`, and `world.py:2447` enforces a strict `7.5m` proximity check that equals the client's `NpcModalCloseDistance` (`7.5m`) with zero tolerance for 10 Hz movement lag.

### Evidence

- [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs:414-417`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs#L414-L417) — `Shader.Find("Universal Render Pipeline/Particles/Unlit") ?? Shader.Find("Legacy Shaders/Particles/Additive") ?? Shader.Find("Sprites/Default")` falls back to non-URP Built-in shader when URP shader is stripped.
- [`shaiya-mobile/ProjectSettings/GraphicsSettings.asset:29-36`](shaiya-mobile/ProjectSettings/GraphicsSettings.asset#L29-L36) — `m_AlwaysIncludedShaders` omits `Universal Render Pipeline/Particles/Unlit` and `Universal Render Pipeline/Unlit`.
- [`shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:5115-5122`](shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L5115-L5122) — triggers `ShaiyaWorldVfx.SpawnMobKillEffect(target.transform.position)` on lethal combat hits (matching Screenshot 2 `CRITICAL HIT!! 2169`).
- [`shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs:1187-1195`](shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs#L1187-L1195) — calls `Graphics.DrawMesh(_mesh, drawMatrix, material, ...)` without checking `material != null`, while `Assets/Resources/PcCombatEffects.asset` has 105 references to 4 missing material GUIDs.
- [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs:93-100`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs#L93-L100) and [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs:368-375`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs#L368-L375) — `renderQueue = 1080`, stripped `URP/Unlit` fallback, and `Update()`-phase billboard rotation.
- [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:66`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L66), [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:127-133`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L127-L133), and [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:317-333`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L317-L333) — unbounded `_awaitingTeleport` lock with no timeout and no reset in `CloseIfOpen()`.
- [`shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:2977-2986`](shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L2977-L2986) — Gatekeeper fallback only checks `model == 28`, missing all 5 Map 1 Gatekeepers (`10, 24, 47, 65, 66`).
- [`shaiya-mobile/tools/DevServer/world.py:2447-2460`](shaiya-mobile/tools/DevServer/world.py#L2447-L2460) and [`shaiya-mobile/tools/DevServer/world.py:2894-2920`](shaiya-mobile/tools/DevServer/world.py#L2894-L2920) — `max_dist=7.5` equals client `NpcModalCloseDistance` (`7.5m`) with no movement-lag buffer, and `dev_server.py` drops unknown opcodes silently if running an older server build.

### Cause Chain

1. **Pink Quad:** Player lands lethal hit (`CRITICAL HIT!! 2169`) → `WorldBootstrap.ApplyDamagePresentation()` calls `ShaiyaWorldVfx.SpawnMobKillEffect()` → `EnsureMaterials()` calls `Shader.Find("Universal Render Pipeline/Particles/Unlit")` (returns `null` because stripped from Android APK) → falls back to Built-in `Legacy Shaders/Particles/Additive` → URP renders `KillShockwaveRing` billboard quad with `Hidden/InternalErrorShader` (giant solid `#FF00FF` rectangle).
2. **VFX Flickering:** Player casts Fighter/class skill whose sequence in `PcCombatEffects.asset` references one of the 4 missing material GUIDs → `_data.Material` deserializes as `null` → `PcCombatEffectPlayer.Emitter.Draw()` calls `Graphics.DrawMesh(..., null, ...)` → throws `ArgumentNullException` → aborts `PcCombatEffectPlayer.Tick()` for remaining active playbacks in that frame.
3. **Gatekeeper Teleport Failure:** Player taps Teleport in `GatekeeperModal` → `OnDestinationClicked()` sets `_awaitingTeleport = true` and sends opcode `1623` (`GatekeeperTeleportRequest`) → if the running server is pre-`9d50c33` (silently ignores `1623`) or packet is dropped, no `1624` response arrives → `_awaitingTeleport` never times out or clears → modal stays frozen on `"Teleporting to <Dest>..."` and ignores further clicks.

### Confidence

High — every defect is proven directly from the source files, `GraphicsSettings.asset`, `PcCombatEffects.asset`, `1.svmap`, `gamedefs.db`, and git history (`9d50c33`, `3a4dbc4`).

### Specification Check

N/A — no spec for T00023 (bug ticket; Gatekeeper authoritative teleport was added under T00008 verify fix `9d50c33`, and `T00022` covers future cross-map portal expansion).

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/ProjectSettings/GraphicsSettings.asset` | 29–36 | Root cause — omits `URP/Particles/Unlit` and `URP/Unlit` from `m_AlwaysIncludedShaders` |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs` | 407–452 | Root cause — `Shader.Find` falls back to non-URP `Legacy Shaders/Particles/Additive` |
| `shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | 1187–1195 | Root cause — missing null check on `material` before `Graphics.DrawMesh` |
| `shaiya-mobile/Assets/Resources/PcCombatEffects.asset` | 105 lines across 40+ sequences | Root cause — 4 missing material GUIDs (`f2ddbdf5...`, `b00f3084...`, `0b6f2096...`, `f3f8090f...`) |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | 93–100, 195–197, 368–382 | Root cause — stripped `URP/Unlit`, `renderQueue = 1080`, `Update()`-phase billboarding |
| `shaiya-mobile/Assets/Scripts/Combat/WeaponSwingTrail.cs` | 122–128 | Caller / affected surface — `Shader.Find("Universal Render Pipeline/Particles/Unlit")` |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | 101–103, 206–208 | Caller / affected surface — `Legacy Shaders/Particles/Alpha Blended` & stripped URP shaders |
| `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` | 66, 127–133, 248–265, 305–336, 521–523 | Root cause — unbounded `_awaitingTeleport` lock, no timeout, non-URP particle fallback |
| `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | 2977–2986, 5115–5122 | Root cause / caller — wrong Gatekeeper fallback model `28`; invokes `ShaiyaWorldVfx.SpawnMobKillEffect` |
| `shaiya-mobile/tools/DevServer/world.py` | 2447–2460, 2894–2920 | Root cause — tight `7.5m` proximity check without lag tolerance |

### Affected Data

- **Tables / models:** None (static `gamedefs.db` is valid; no persisted character rows are corrupted).
- **Already-affected records:** None.
- **Read-only query to find them:**

```sql
N/A — no persisted data affected
```

### Affected Endpoints and Views

- World combat view (`World.unity`): mob kill/respawn/resurrection VFX, 40+ combat skill VFX, night lamp glow billboards.
- `GatekeeperModal` (`Assets/Resources/UI/GatekeeperModal.prefab`) & `NpcDialogModal` (`Assets/Resources/UI/NpcDialogModal.prefab`).
- DevServer opcodes `1623` (`GatekeeperTeleportRequest`) and `1624` (`GatekeeperTeleportResponse`).

### Dependencies

- `WorldBootstrap.ApplyDamagePresentation()` (`WorldBootstrap.cs:5120`), `WorldBootstrap.TeleportTo()` (`WorldBootstrap.cs:1544`), `NpcDialogModal.OnGatekeeperClicked()` (`NpcDialogModal.cs:416`).
- `PcCombatEffectsBuilder.cs` (`Assets/Editor/World/PcCombatEffectsBuilder.cs`) for regenerating/repairing the 4 missing material assets in `PcCombatEffects.asset`.
- `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs`, `TeleportWorldLoadingTests.cs`, and `tools/DevServer/test_world.py`.

---

## 5. Recommended Solution

### Approach

Fix each root cause directly with the smallest safe changes:
1. **Guarantee URP shaders in Android builds & remove Built-in `Legacy Shaders/*` fallbacks:** Add `Universal Render Pipeline/Particles/Unlit` and `Universal Render Pipeline/Unlit` to `ProjectSettings/GraphicsSettings.asset` `m_AlwaysIncludedShaders` (or load a packaged URP material/shader from `Assets/Resources/`), and remove `Legacy Shaders/Particles/Additive`, `Legacy Shaders/Particles/Alpha Blended`, and `Unlit/Transparent` from all `Shader.Find` fallback chains (`ShaiyaWorldVfx.cs`, `GatekeeperModal.cs`, `ShaiyaSkyAndEffects.cs`, `ShaiyaDayNightCycle.cs`, `WeaponSwingTrail.cs`), keeping `Sprites/Default` as the final URP-safe fallback.
2. **Guard null materials & repair `PcCombatEffects.asset`:** Add `if (material == null) return;` in `PcCombatEffectPlayer.cs:1193` before `Graphics.DrawMesh`, and regenerate/relink the 4 missing material GUIDs in `Assets/Resources/PcCombatEffects.asset` (plus add an EditMode test asserting zero null materials across every sequence in `PcCombatEffects.asset`).
3. **Fix Night Lamp queue & billboarding:** Change `ShaiyaDayNightCycle.cs:99` `renderQueue` from `1080` to `(int)RenderQueue.Transparent + 4` (`3004`) with additive blend (`_DstBlend = One`), and rotate `_lampGlows` in `LateUpdate()` after `OrbitCamera`.
4. **Harden Gatekeeper teleport handshake:** Add a request timeout (e.g., `5.0s`) in `GatekeeperModal` (`Update()` check on `_awaitingTeleport` deadline) that resets `_awaitingTeleport = false` and displays a clear retry/timeout message instead of locking permanently; reset `_awaitingTeleport` in `CloseIfOpen()`; widen `world.py:2447` `_check_npc_proximity` `max_dist` slightly (e.g., `9.0m` vs client `7.5m` close distance) to absorb 10 Hz movement lag; update `WorldBootstrap.cs:2978-2985` Gatekeeper model fallback (or check `title` for `"Gatekeeper"`); and ensure the running `dev_server.py` process is restarted onto the latest commit (`>= 7b5fa68`).

### Changes

| File | Change |
| --- | --- |
| `shaiya-mobile/ProjectSettings/GraphicsSettings.asset` | Add `Universal Render Pipeline/Particles/Unlit` and `Universal Render Pipeline/Unlit` to `m_AlwaysIncludedShaders` so Android builds never strip them. |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs` | Remove `Legacy Shaders/Particles/Additive` fallback at line 415; fall back only to URP-safe shaders (`Universal Render Pipeline/Particles/Unlit` → `Shaiya/PcCombatEffect` → `Sprites/Default`). |
| `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` | Remove `Legacy Shaders/Particles/Alpha Blended` at line 522; add a 5s `_awaitingTeleport` timeout with status feedback; reset `_awaitingTeleport = false` in `CloseIfOpen()`. |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | Remove `Legacy Shaders/Particles/Alpha Blended` at line 207 and `Unlit/Texture` at line 103. |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | Remove `Unlit/Transparent` fallbacks; change lamp glow `renderQueue` from `1080` to `3004` (`Transparent + 4`) with additive blend; move lamp billboard rotation to `LateUpdate()`. |
| `shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | Guard `if (material == null) return;` before `Graphics.DrawMesh` at line 1194. |
| `shaiya-mobile/Assets/Resources/PcCombatEffects.asset` | Restore/relink the 4 missing material GUIDs (`f2ddbdf5...`, `b00f3084...`, `0b6f2096...`, `f3f8090f...`) via `PcCombatEffectsBuilder` or valid `PcCombatEffect.shader` materials. |
| `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | Fix Gatekeeper fallback detection at lines 2977–2986 to check `title` (`GateKeeper`) and actual Map 1 Gatekeeper models rather than only `28`. |
| `shaiya-mobile/tools/DevServer/world.py` | Widen `_check_npc_proximity` `max_dist` from `7.5` to `9.5` so 10 Hz movement lag does not spuriously reject valid in-range Gatekeeper clicks. |

### Why This Approach

Fixes every proven root cause at the source (shader stripping, non-URP Built-in fallbacks, broken catalog material GUIDs, unbounded client await state, and proximity/fallback mismatch) while preserving server-authoritative Gatekeeper Gold deduction and minimal diff size.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Revert `9d50c33` to client-side local teleport | Violates server-authoritative Gold deduction and position validation (T00008 FR-12). |
| Replace all `Shader.Find` calls with `Sprites/Default` only | `Sprites/Default` ignores `_DstBlend = One` additive blending, washing out glowing Shaiya VFX and night lamps. |

### Data Correction

Not needed.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Add EditMode tests asserting zero null materials in `PcCombatEffects.asset`, URP-only shader fallbacks, and `GatekeeperModal` timeout/close reset; run DevServer gatekeeper unit tests. |
| Data / migration | Low | No schema or character data migration required. |
| Deployment | Medium | Both the Android APK (`shaiya-eternal-reign.apk`) AND the running `dev_server.py` process must be rebuilt/restarted so client and server speak opcodes `1623`/`1624`. |
| Rollback | Low | Pure code/asset commit on ticket branch `T00023`; revert cleanly with `git revert`. |

---

## 7. Fix Plan

- [x] Ensure URP-safe runtime particle shaders never strip on Android (reused always-bundled `Shaiya/PcCombatEffect` + `Sprites/Default` instead of hand-editing `GraphicsSettings.asset`) — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs`
- [x] Remove non-URP `Legacy Shaders/*` / `Unlit/*` fallbacks in runtime VFX scripts — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs`, `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs`, `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`, `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs`
- [x] Fix night lamp `renderQueue` (`1080` → `3004`, additive) and move billboard orientation to `LateUpdate()` — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs`
- [x] Add null-material guard before `Graphics.DrawMesh` and repair the 4 missing material GUIDs in `PcCombatEffects.asset` — `shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs`, `shaiya-mobile/Assets/Resources/PcCombatEffects.asset`
- [x] Add `_awaitingTeleport` timeout + `CloseIfOpen()` reset in `GatekeeperModal` — `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`
- [x] Fix Gatekeeper NPC fallback detection in `WorldBootstrap` and widen `_check_npc_proximity` lag tolerance in `DevServer` — `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs`, `shaiya-mobile/tools/DevServer/world.py`
- [x] Add regression tests covering `PcCombatEffects.asset` material integrity, `GatekeeperModal` timeout/reset, and `DevServer` proximity — `shaiya-mobile/Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs`, `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs`, `shaiya-mobile/tools/DevServer/test_world.py`

**Effort:** small-to-medium (multi-file targeted fixes across Combat VFX, GraphicsSettings, GatekeeperModal, and DevServer)

### Verification Checklist

- [ ] Run `python3 -m unittest discover -s shaiya-mobile/tools/DevServer -p "test_*.py" -k gatekeeper -v` (all pass)
- [ ] Run Unity EditMode tests for `PcCombatEffectsTests` and `TeleportWorldLoadingTests` (all pass, zero null materials in `PcCombatEffects.asset`)
- [ ] Rebuild Android APK and verify mob kills (`CRITICAL HIT!!`), Fighter skills, and night lamps render with zero magenta quads and zero flickering
- [ ] Restart `dev_server.py` and verify Gatekeeper teleport succeeds from Map 1 Gatekeepers (`Londa Marshal`, `Karena Chavi`, etc.) and recovers cleanly if server is unreachable

---

## 8. Other Findings

- `WeaponSwingTrail.cs:122-128` also calls `Shader.Find("Universal Render Pipeline/Particles/Unlit")` (falling back to `Sprites/Default`); adding `URP/Particles/Unlit` to `GraphicsSettings.asset` fixes it automatically, though verifying its additive blend setup on Android is recommended as a follow-up.

---

## 9. Resolution

✅ FIXED — 2026-12-07, `/webkit-fix T00023 --investigation` on branch `T00023` (uncommitted):
- Replaced Built-in `Legacy Shaders/*` and `Unlit/*` fallbacks with URP-safe `URP/Particles/Unlit` → always-bundled `Shaiya/PcCombatEffect` → `Sprites/Default` across `ShaiyaWorldVfx.cs`, `ShaiyaSkyAndEffects.cs`, `GatekeeperModal.cs`, and `ShaiyaDayNightCycle.cs`.
- Fixed night lamp glow `renderQueue` (`1080` → `3004` additive) and moved billboarding to `LateUpdate()` in `ShaiyaDayNightCycle.cs`.
- Added `if (material == null) return;` guard in `PcCombatEffectPlayer.cs:1193` and relinked all 105 broken material references (4 missing GUIDs) in `Assets/Resources/PcCombatEffects.asset` (verified `missing_guids=0` across 474 unique materials).
- Added 5s `_awaitingTeleport` timeout + `CloseIfOpen()` reset in `GatekeeperModal.cs`, fixed Map 1 Gatekeeper fallback detection in `WorldBootstrap.cs:2975-2990`, and widened `_check_npc_proximity` `max_dist` to `9.5` in `tools/DevServer/world.py:2447`.
- Verification:
  - DevServer: `python3 -m unittest discover -s shaiya-mobile/tools/DevServer -p "test_*.py" -k gatekeeper -v` → **2/2 passed** (145/147 full DevServer suite; 2 socket-binding tests blocked by sandbox).
  - Unity `6000.6.8f1` EditMode: `TeleportWorldLoadingTests` → **8/8 passed** (including `GatekeeperModal_TeleportEffectUsesUrpSafeShaderAndTimeoutClearsAwaitingState`); `PcCombatEffectsTests` → **18/18 passed** (including `PcCombatEffectsCatalog_HasZeroMissingMaterialsAndUrpSafeWorldVfxShader` and updated upright 1.0x `MountTransition_RaysStayNearTheRiderThroughoutPlayback`) — **26/26 passed**.
- Version bumped: `0.11.0` → `0.11.1`, `AndroidBundleVersionCode` `11` → `12`, `CHANGELOG.md` updated.

<!-- Run history -->
- v1 — 2026-12-07 — initial — ✅ ROOT CAUSE CONFIRMED
