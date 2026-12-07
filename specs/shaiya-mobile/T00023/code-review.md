# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00023 (shaiya-mobile) |
| Branch | `T00023` (base `main` at `6690cf8`, 13 files changed, +279/-142 lines) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-08 |
| Review Run | v1.1 — fix pass 2026-12-08 by /webkit-fix: Findings #1–#2 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-12-08): Findings #1–#2 fixed by `/webkit-fix` and confirmed by Unity `6000.6.8f1` EditMode tests (`26/26 passed`).

The T00023 diff cleanly resolves the Android URP magenta particle quad regression, the 105 broken material references in `PcCombatEffects.asset`, the oversized night-lamp glow orbs, and the unbounded `GatekeeperModal` authoritative teleport lock, with 26/26 Unity EditMode tests and DevServer gatekeeper tests passing. There are no CRITICAL or HIGH issues; only one minor shader-lookup duplication (`ShaiyaSkyAndEffects.cs`) and one timer-reset consistency nit (`GatekeeperModal.cs`) are noted.

---

## Changed Areas

- **Frontend:** Runtime VFX shader resolution (`ShaiyaWorldVfx.cs`, `ShaiyaSkyAndEffects.cs`, `GatekeeperModal.cs`, `ShaiyaDayNightCycle.cs`), null-material draw guard (`PcCombatEffectPlayer.cs`), `PcCombatEffects.asset` material relinking, night-lamp queue/scale/billboarding (`ShaiyaDayNightCycle.cs`), and Gatekeeper timeout/fallback handling (`GatekeeperModal.cs`, `WorldBootstrap.cs`).
- **Backend:** DevServer NPC proximity lag tolerance widened from `7.5m` to `9.5m` (`tools/DevServer/world.py`).
- **Database:** None.
- **Other:** Regression tests (`PcCombatEffectsTests.cs`, `TeleportWorldLoadingTests.cs`, `tools/DevServer/test_world.py`), version bump (`ProjectSettings/ProjectSettings.asset` `0.11.0 → 0.11.1`, `AndroidBundleVersionCode` `11 → 12`), and `CHANGELOG.md`.

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Maintainability — duplicated URP particle shader fallback chain in `ShaiyaSkyAndEffects`
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs#L205-L207)
- **Line:** 205–207
- **Issue:** `ShaiyaSkyAndEffects` repeats the exact 3-step shader resolution (`Universal Render Pipeline/Particles/Unlit` → `Shaiya/PcCombatEffect` → `Sprites/Default`) inline instead of calling `ShaiyaWorldVfx.ResolveParticleShader()` as `GatekeeperModal.cs:556` does, violating `system-awareness.md §4` (no duplicate logic) and `code-quality.md §1` (DRY).
- **Recommendation:** Replace lines 205–207 with `Shader? pShader = ShaiyaWorldVfx.ResolveParticleShader();`.
- **Resolution:** ✅ FIXED — 2026-12-08, /webkit-fix: replaced inline shader chain with `ShaiyaWorldVfx.ResolveParticleShader()` (`ShaiyaSkyAndEffects.cs:205`). Test: Unity EditMode `PcCombatEffectsTests` & `TeleportWorldLoadingTests` (26/26 passed).

### LOW

#### Finding #2

- **Finding:** State hygiene — `_teleportRequestElapsed` not reset alongside `_awaitingTeleport` in `OnClientStateChanged`
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L248-L255)
- **Line:** 248–255
- **Issue:** Every other site that clears `_awaitingTeleport` (`CloseIfOpen`, `Unbind`, `OnGatekeeperTeleported`, `OnNpcActionRejected`) also resets `_teleportRequestElapsed = 0f`, whereas `OnClientStateChanged` only clears `_awaitingTeleport = false`. While `OnDestinationClicked` currently resets `_teleportRequestElapsed = 0f` before arming a new request, keeping all reset paths uniform prevents stale timer carry-over (`code-quality.md §1`).
- **Suggestion:** Add `_teleportRequestElapsed = 0f;` right after `_awaitingTeleport = false;` inside `OnClientStateChanged`.
- **Resolution:** ✅ FIXED — 2026-12-08, /webkit-fix: reset `_teleportRequestElapsed = 0f` in `OnClientStateChanged` (`GatekeeperModal.cs:254`). Test: Unity EditMode `TeleportWorldLoadingTests` (8/8 passed).

### INFO

- **Observation:** Pre-existing: [`shaiya-mobile/Assets/Scripts/Combat/WeaponSwingTrail.cs`](shaiya-mobile/Assets/Scripts/Combat/WeaponSwingTrail.cs#L122-L124) also calls `Shader.Find("Universal Render Pipeline/Particles/Unlit") ?? Shader.Find("Sprites/Default") ?? Shader.Find("Universal Render Pipeline/Unlit")` (URP-safe because `Sprites/Default` is second, so it never renders magenta, though reusing `ShaiyaWorldVfx.ResolveParticleShader()` in a later cleanup would restore additive blending on Android).

---

## Positive Feedback

- `ShaiyaWorldVfx.ResolveParticleShader()` centralizes URP-safe particle shader fallback using the always-bundled `Shaiya/PcCombatEffect` shader without hand-editing Unity-owned `ProjectSettings/GraphicsSettings.asset` (`code-quality.md §6`).
- `PcCombatEffectPlayer.cs:1193` guards `if (material == null) return;` in addition to repairing all 105 broken material references in `PcCombatEffects.asset`, defending against any future catalog drift with zero per-frame allocations.
- `GatekeeperModal.cs` preserves server-authoritative Gold deduction and position validation while adding a deterministic `5.0s` timeout (`TickTeleportTimeout`) covered by a dedicated EditMode regression test, and `test_world.py` verifies both the `8.5m` lag-buffer accept and `> 9.5m` reject boundaries.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No open findings (Findings #1–#2 closed in fix pass v1.1).

<!-- Run history -->
- v1 — 2026-12-08 — initial — APPROVED WITH COMMENTS
