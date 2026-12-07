# Ticket Summary — Android Combat VFX Magenta Quads, Missing Catalog Materials, Night Lamp Orbs & Gatekeeper Teleport Lock

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00023 (shaiya-mobile) |
| Feature | Android Combat VFX Magenta Quads, Missing Catalog Materials, Night Lamp Orbs & Gatekeeper Teleport Lock |
| Branch | `T00023` (base `main` at `6690cf8`) |
| Spec | None — bug ticket |
| Plan | None — bug ticket (fix plan tracked in `investigation.md` §7) |
| Summary Run | v1 — 2026-12-08 — initial |
| Sources | investigation v1.1, code-review v1.1 |

---

## 1. Feature Purpose

Resolves two combined production defects reported on Android APK builds (`shaiya-eternal-reign.apk`) and live Map 1 sessions: (1) giant solid magenta (`#FF00FF`) quads flashing on lethal combat hits, combat skill VFX flickering, and oversized blinding night-lamp orbs caused by stripped URP shaders falling back to Built-in `Legacy Shaders/*`, 105 broken material references (4 missing GUIDs) in `PcCombatEffects.asset` with no null guard before `Graphics.DrawMesh`, and `renderQueue = 1080` / `2.2m` night-lamp quads (`investigation.md` §1–§3); and (2) Gatekeeper teleportation hanging indefinitely on `_awaitingTeleport = true` when opcode `1624` (`GatekeeperTeleportResponse`) is not received, misclassifying Map 1 Gatekeepers in fallback lookup (`model == 28`), and rejecting valid near-range teleports on 10 Hz movement lag (`investigation.md` §1–§3).

## 2. Status

- Investigation: ✅ ROOT CAUSE CONFIRMED, fixed in pass `v1.1` (7/7 §7 Fix Plan steps ticked; Unity `6000.6.8f1` EditMode `26/26` passed; DevServer gatekeeper tests `2/2` passed) (`investigation.md` §1, §7, §9).
- Code review: APPROVED (after fix pass `v1.1`) — 0 CRITICAL, 0 HIGH; Findings #1 (MEDIUM) and #2 (LOW) closed (`code-review.md` Summary, Findings).
- Verification (`/webkit-verify`): N/A — bug ticket with no `spec.md`.
- Waiting on: Commit & merge on branch `T00023`, `dev_server.py` restart, and Android APK rebuild + in-game smoke check (`investigation.md` §7 Verification Checklist).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaWorldVfx.cs` | M | frontend | Add `ResolveParticleShader()` (`URP/Particles/Unlit` → `Shaiya/PcCombatEffect` → `Sprites/Default`) and remove Built-in `Legacy Shaders/Particles/Additive` (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | M | frontend | Remove Built-in `Legacy Shaders/Particles/Alpha Blended` & `Unlit/Texture`; reuse `ShaiyaWorldVfx.ResolveParticleShader()` (`investigation.md` §7, `code-review.md` v1 #1) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | M | frontend | Remove `Unlit/Transparent`; move lamp glow to `Transparent + 4` additive, shrink scale (`2.2m → 0.65m`, alpha `0.38f`), move billboarding to `LateUpdate()` (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | M | frontend | Add `if (material == null) return;` guard before `Graphics.DrawMesh` (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/Assets/Resources/PcCombatEffects.asset` | M | frontend | Relink 105 broken emitter references (4 missing GUIDs) to valid additive `PcCombatEffect.shader` materials (`missing_guids=0`) (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` | M | frontend | Reuse `ShaiyaWorldVfx.ResolveParticleShader()`, add `5.0s` `TickTeleportTimeout`, reset `_awaitingTeleport` & `_teleportRequestElapsed` in `CloseIfOpen()` & `OnClientStateChanged()` (`investigation.md` §7, `code-review.md` v1 #2) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | M | frontend | Check `"Gate"` title and actual Map 1 Gatekeeper models (`10, 24, 28, 47, 66`) in `OpenNpcDialogForEntity` fallback (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/tools/DevServer/world.py` | M | backend | Widen `_check_npc_proximity` `max_dist` from `7.5` to `9.5` for 10 Hz movement lag tolerance (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs` | M | tests | Add zero-missing-materials & URP-safe shader regression test; align `MountTransition` 1.0x upright ray bound (`22.0f`) to `Game.exe:0x58d5bc` rotation (`investigation.md` §7, §9) | planned + changed |
| `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` | M | tests | Add Gatekeeper teleport URP shader & timeout recovery regression test (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/tools/DevServer/test_world.py` | M | tests | Add `8.5m` lag-buffer accept and `> 9.5m` reject Gatekeeper proximity tests (`investigation.md` §7) | planned + changed |
| `shaiya-mobile/ProjectSettings/ProjectSettings.asset` | M | config | PATCH version bump `0.11.0 → 0.11.1`, `AndroidBundleVersionCode 11 → 12` (`investigation.md` §9) | changed, not planned (versioning phase) |
| `shaiya-mobile/CHANGELOG.md` | M | docs | Add `## [0.11.1] - 2026-12-07` `Fixed` entries for T00023 (`investigation.md` §9) | changed, not planned (versioning phase) |

## 4. Architecture Decisions

- Use `ShaiyaWorldVfx.ResolveParticleShader()` (`URP/Particles/Unlit` → always-bundled `Shaiya/PcCombatEffect` → `Sprites/Default`) instead of hand-editing `ProjectSettings/GraphicsSettings.asset` — guarantees Android URP compatibility while obeying `code-quality.md §6` (`investigation.md` §7, `code-review.md` Positive Feedback).
- Keep Gatekeeper teleport server-authoritative (opcodes `1623`/`1624`) and add a `5.0s` client timeout instead of reverting `9d50c33` — preserves authoritative Gold deduction and proximity validation (`investigation.md` §5 Alternatives Considered).

## 5. Important Constraints

- Never fall back to Built-in `Legacy Shaders/*` or `Unlit/*` shaders in URP runtime VFX scripts; always route particle shaders through `ShaiyaWorldVfx.ResolveParticleShader()` (`investigation.md` §3, `code-review.md` v1 #1).
- Never pass an unguarded `Material` to `Graphics.DrawMesh` in `PcCombatEffectPlayer`, and keep `PcCombatEffects.asset` at 0 missing material GUIDs (enforced by `PcCombatEffectsTests`) (`investigation.md` §3, §7).
- Both the Android APK (`0.11.1`, build `12`) and the running `dev_server.py` process must be rebuilt/restarted together so opcodes `1623`/`1624` and the `9.5m` proximity check are active (`investigation.md` §6).

## 6. Open Items

- Manual on-device verification: rebuild Android APK, restart `dev_server.py`, and confirm mob kills, Fighter skills, night lamps, and Map 1 Gatekeeper teleports in-game (`investigation.md` §7 Verification Checklist).

**Optional, not scheduled:** None

## 7. Future Improvements

- `WeaponSwingTrail.cs:122-124` still resolves `URP/Particles/Unlit` → `Sprites/Default` → `URP/Unlit` (URP-safe, never magenta); switching it to `ShaiyaWorldVfx.ResolveParticleShader()` would restore additive glow blending on Android (`investigation.md` §8, `code-review.md` INFO).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [investigation.md](./investigation.md) | v1.1 | ✅ ROOT CAUSE CONFIRMED (FIXED) | Full root-cause evidence, shader/GUID/svmap audit outputs, and §7 verification checklist |
| [code-review.md](./code-review.md) | v1.1 | APPROVED (after fix pass v1.1) | Diff review findings (#1–#2 closed) and positive feedback |

<!-- Run history -->
