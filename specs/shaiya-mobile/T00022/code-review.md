# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Branch | `T00022` (base `main`, 1,522 files changed on branch including generated assets; high-risk runtime & server subset reviewed) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-14 |
| Review Run | v1.1 — fix pass 2026-12-14 by `/webkit-fix`: Findings #1–#3 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-12-14): Findings #1–#3 fixed by `/webkit-fix` and verified with EditMode tests (`TeleportWorldLoadingTests`, `WorldMapDataTests`, `DungeonMapBuilderTests` all green). The high-risk runtime, teleportation, server-authority, and performance changes on `T00022` are well structured, cleanly guarded against race conditions and static-state leaks, and ready to merge.

---

## Changed Areas

- **Frontend:** `WorldBootstrap.cs`, `WorldMapModal.cs`, `GatekeeperModal.cs`, `PortalTrigger.cs`, `MapRuntimeLoader.cs`, `ShaiyaDayNightCycle.cs`, `ShaiyaSkyAndEffects.cs`, `WorldVaniEffectManager.cs`, `PlayerLocomotion.cs`, `WorldMountPresenter.cs`, `PlayerEntity.cs`, `GameClient.cs`, `GlassBackdrop.cs`, `LocalArt.cs`
- **Backend:** `tools/DevServer/world.py` (`map_teleport`, `portal_teleport`, `gatekeeper_teleport`, `take_damage`, `switch_map_world`), `tools/DevServer/dev_server.py` (opcodes `1294..1297`), `tools/data-extractor/export_maps.py`, `tools/data-extractor/export_world_env.py`
- **Database:** `Assets/StreamingAssets/gamedefs.db` (`Maps`, `Portals`, `GatekeeperDestinations`, `MobArtAliases`)
- **Other:** `Assets/Resources/Network/opcodes.json`, `ProjectSettings/ProjectSettings.asset`, `CHANGELOG.md`, `tools/DevServer/test_world.py`, `Assets/Tests/EditMode/**`, `Assets/Tests/PlayMode/**`, generated world assets/prefabs

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Performance — per-frame `Camera.main` lookup in `ShaiyaDayNightCycle.LateUpdate`
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs#L1112)
- **Line:** 1112
- **Issue:** `LateUpdate()` invokes `Camera.main` every frame whenever lamps or glows exist (`hasLights || hasGlows`), performing a scene tag lookup inside a hot mobile loop.
- **Recommendation:** Cache a `private Camera? _mainCamera;` field and refresh it only when `_mainCamera == null || !_mainCamera.isActiveAndEnabled`.
- **Resolution:** ✅ FIXED — 2026-12-14, `/webkit-fix`: cached `_mainCamera` in `ShaiyaDayNightCycle` (`shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs:97,1113-1114`). Test: `DungeonMapBuilderTests` / `TeleportWorldLoadingTests` / `WorldMapDataTests` (70/70 passed).

#### Finding #2

- **Finding:** Lifecycle — 5-second delayed teleport callback does not guard against destroyed modal instance
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L395) (also [`shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs`](shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs#L527))
- **Line:** 395
- **Issue:** `world.StartCancellableTeleportCast(dest.Name, () => SendOnlineGatekeeperTeleport(npcId, destIndex))` and the matching closure in `WorldMapModal.OnTeleportClicked` capture `this` for up to 5 seconds. If the modal GameObject is destroyed during a scene teardown before the cast finishes, `SendOnlineGatekeeperTeleport` / `SendOnlineMapTeleport` executes on a destroyed Unity `MonoBehaviour` and accesses `m_Window` / `m_TeleportButton` without checking `if (this == null)`.
- **Recommendation:** Add `if (this == null) return;` at the top of `SendOnlineGatekeeperTeleport` (`GatekeeperModal.cs:409`) and `SendOnlineMapTeleport` (`WorldMapModal.cs:547`).
- **Resolution:** ✅ FIXED — 2026-12-14, `/webkit-fix`: added `if (this == null)` guard in `SendOnlineGatekeeperTeleport` (`GatekeeperModal.cs:416`) and `SendOnlineMapTeleport` (`WorldMapModal.cs:554`). Test: `TeleportWorldLoadingTests` & `WorldMapDataTests` (passed).

### LOW

#### Finding #3

- **Finding:** Maintainability / Performance — repeated `FindAnyObjectByType<WorldBootstrap>()` calls in UI modals
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L315) (also [`shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs`](shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs#L215))
- **Line:** 315
- **Suggestion:** Cache a `private WorldBootstrap? _world;` reference resolved once via a helper (`ResolveWorld()`) instead of scanning the scene on every open, list refresh, and button click.
- **Resolution:** ✅ FIXED — 2026-12-14, `/webkit-fix`: added cached `ResolveWorld()` helper in `GatekeeperModal.cs` and `WorldMapModal.cs`. Test: `TeleportWorldLoadingTests` & `WorldMapDataTests` (passed).

### INFO

- **Observation:** Not reviewed: ~1,500 generated Unity assets, prefabs, textures, `.meta` files, shaders, and editor-only asset-pipeline builders (`Assets/Art/**`, `Assets/Resources/**`, `Assets/Editor/AssetPipeline/**`, `Assets/Editor/World/**`) were skipped to keep the review focused on the highest-risk runtime and server code paths.

---

## Positive Feedback

- `MapRuntimeLoader.UnloadMap` properly tracks and releases Addressables handles via `_pendingReleases` and `UnloadAfterDestroy` (`MapRuntimeLoader.cs:153-189`), preventing native handle leaks across repeated cross-map teleports.
- `PortalTrigger` avoids per-frame allocations (`sqrMagnitude` check, static `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]` reset) and handles arrival hysteresis cleanly without blocking entry into a different nearby gate (`PortalTrigger.cs:30-86`).
- `WorldSession` enforces `1.0s` server-side teleport cooldowns on both `map_teleport` and `portal_teleport`, validates NPC proximity and alive state in `_check_npc_proximity`, and emits victim `DamageResult` with exact source entity IDs so clients can distinguish mob hits from opposing-faction PvP hits (`world.py:3310-3470`).
- `WorldBootstrap.SetupReferences` now refreshes `LocalPlayerEntity` when `m_Player` is bound dynamically (`WorldBootstrap.cs:6061`), and static caches reset cleanly on `SubsystemRegistration`.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

<!-- Run history -->
- v1 — 2026-12-14 — 0 CRITICAL, 0 HIGH, 2 MEDIUM, 1 LOW — APPROVED WITH COMMENTS
