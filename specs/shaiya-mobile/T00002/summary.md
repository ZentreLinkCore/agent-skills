# Ticket Summary — Unity Project Scaffold & Touch Controls

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Feature | Unity Project Scaffold & Touch Controls |
| Branch | `T00002` (base `origin/main`; committed through `fd8b1cf`, plus the design-review fix pass still uncommitted) |
| Spec | [spec.md](./spec.md) v1.0 — Done |
| Plan | [plan.md](./plan.md) rev 1 — Done (21/21 tasks) |
| Summary Run | v3 — 2026-10-26 — adds design-review v2 and its fix pass v2.1 (4 findings fixed, 3 Modern Enhancement Ideas applied at the user's request); every finding across all four reports is closed |
| Sources | spec v1.0, plan rev 1, task.md, verify v2.1, code-review v3.1, design-review v2.1, refactor v1 |

---

## 1. Feature Purpose

Creates the buildable Unity 6 LTS project at `shaiya-mobile/` for Android and iOS on URP, with a safe-area root canvas, a two-thumb touch control layer (left virtual joystick, right 6-slot combat wheel with a primary attack button), a central `MobileInputManager` façade, and a 60 FPS frame-rate policy with a 30 FPS battery-saver mode. Before this ticket the repository held a README and nothing else, so no later milestone had anywhere to put code (spec §1, §3). The controls publish input events and move nothing: locomotion is T00006 (spec §15 D-06).

---

## 2. Status

- **Specify:** spec v1.0 Done · plan rev 1, 21 tasks ([spec.md](./spec.md), [plan.md](./plan.md))
- **Implement:** 21/21 tasks ([task.md](./task.md) §2)
- **Verify:** `v2.1 — ✅ PASS (after fix pass v2.1)` · 22/22 ACs met, 0 open ([verify.md](./verify.md))
- **Code review:** `v3.1 — APPROVED (after fix pass v3.1)` · 0 open ([code-review.md](./code-review.md))
- **Design review:** `v2.1 — APPROVED (after fix pass v2.1)` · 0 open ([design-review.md](./design-review.md))
- **Refactor:** `v1 — ✅ BEHAVIOR PRESERVED` ([refactor.md](./refactor.md))
- **Tests:** 35 EditMode + 20 PlayMode passing, 0 compiler errors, 0 warnings (design-review fix pass v2.1)
- **Ticket:** Done. 16 findings closed across four reports, 0 open.

Two reports were overturned by a later run of themselves, and both reversals stand: verify v1 reported ✅ PASS with 22/22 ACs, which verify v2 overturned after executing both Unity suites (verify.md run history); design-review v1.1 reported APPROVED, which design-review v2 overturned after measuring the enlarged wheel geometry (design-review.md run history).

---

## 3. Files Changed

167 files: 161 committed on `6b3720e..fd8b1cf` (+9754/−205) plus the design-review fix pass still in the working tree (9 modified, 3 new sources, +420/−65). `.meta` companions included throughout.

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `ProjectSettings/**` (28 assets) | A | Config | Unity 6 project, URP assignment, `bundleVersion` 0.2.0 / code 2 (plan §3 #1) | planned + changed |
| `Packages/manifest.json`, `packages-lock.json` | A | Config | URP 17.6.0, Input System 1.20.1, Test Framework 1.8.0; six template packages later removed (plan §3 #2; verify v2 Suggestion #1) | planned + changed / not planned |
| `.gitignore` | M | Hygiene | Unity cache and build directories (plan §3 #3, FR-07) | planned + changed |
| `Assets/Settings/URP-Mobile*.asset` + global settings | A | Pipeline | Mobile URP asset and forward renderer (plan §3 #4–5) | planned + changed (2), not planned (1) |
| `Assets/Scripts/Core/{Core.asmdef,GameManager.cs}` | A | Core | Frame-rate policy, battery saver (plan §3 #8–9, FR-06) | planned + changed |
| `Assets/Scripts/UI/{UI.asmdef,SafeAreaAdapter.cs}` | A | UI | Safe-area anchors, gated `Screen.safeArea` poll (plan §3 #10–11; code-review v2 #3) | planned + changed |
| `Assets/Scripts/UI/TouchScaleFeedback.cs` | A | UI | 0.92× press feedback (design-review v1 #1) | changed, not planned |
| `Assets/Scripts/Input/{Input.asmdef,MobileInputManager.cs}` | A | Input | Input façade (plan §3 #12–13, FR-05) | planned + changed |
| `Assets/Scripts/Input/VirtualJoystick.cs` | A | Input | Deadzone, clamping, drag continuity, `StepAlphaFade`, idle alpha 0.35 (plan §3 #14; code-review v1 #1, v3 #4; design-review v2 #2) | planned + changed |
| `Assets/Scripts/Input/CombatActionWheel.cs` | A | Input | 6 slots + attack, cached listeners, serialized arc layout and left-hand mirroring (plan §3 #15; code-review v2 #2; design-review v2 Ideas #1–#2) | planned + changed |
| `Assets/Prefabs/UI/{HUDCanvas,VirtualJoystick,CombatActionWheel}.prefab` | A | Frontend | Canvas + EventSystem, joystick, wheel geometry and visual treatment (plan §3 #16–18; verify v2 #1; code-review v3 #2; design-review v2 #1–#4, Idea #3) | planned + changed |
| `Assets/Scenes/Bootstrap.unity` | A | Frontend | Entry scene; controls under `SafeAreaPanel`; wheel instance override re-synced (plan §3 #19; design-review v2 #1) | planned + changed |
| `Assets/Editor/ScaffoldBuilder.cs` | A | Tooling | Generates the prefabs and scene; now defers slot placement to `ApplyArcLayout` (design-review v2 Idea #1) | changed, not planned |
| `Assets/Editor/NativePluginSettings.cs` | A | Tooling | Sets and reports native plugin platform scoping (code-review v3 #1, #6) | changed, not planned |
| `Assets/Editor/HudStyleBuilder.cs` | A | Tooling | Applies the HUD visual treatment in place and syncs the scene instance (design-review v2 #1–#4, Idea #3) | changed, not planned |
| `Assets/Plugins/*.dll` (5), `Android/libs/**` (3 `.so`), `iOS/*.a` (2) | A | Dependency | SQLite managed + native providers for Windows, Android and iOS device/simulator (verify v2 Improvement #1; code-review v3 #6) | changed, not planned |
| `Assets/link.xml` | A | Config | Preserves the managed SQLite assemblies from IL2CPP stripping (code-review v3 #1) | changed, not planned |
| `Assets/csc.rsp` | A | Config | `-nowarn:CS8632` for the predefined assembly (verify v2 #2; code-review v3 #3) | changed, not planned |
| `Assets/Tests/EditMode/**` (8 files) | A | Testing | 35 unit tests across Core, UI, Input, incl. `CombatActionWheelArcTests` (plan §3 #6, #20–23; design-review v1.1, v2 Ideas #1–#2) | planned + changed (4), not planned (4) |
| `Assets/Tests/PlayMode/**` (7 files) | A | Testing | 20 integration tests, incl. `InputAllocationTests` and `HudVisualTests` (plan §3 #7, #24–27; verify v2 #3–#5; code-review v3 #2, #4, #5; design-review v2 #1–#4, Idea #3) | planned + changed (5), not planned (2) |
| `Assets/Tests/Data/DataParityTests.cs` | D | Testing | Invalid xUnit duplicate that would break AC-01; canonical copy in `tests/DataBridge.Tests/` (verify v2 §2) | changed, not planned |
| `Assets/Resources/BillingMode.json` | A→D | Config | Generated by the purchasing package, removed with it (verify v2 Suggestion #1) | changed, not planned |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/**` | A | Data | `.meta` companions only — T00001 owns the assets | changed, not planned |
| `CHANGELOG.md` | M | Docs | 0.2.0 entry, extended by each fix pass (plan §3 #28) | planned + changed |

All 28 plan §3 rows were changed; none is **planned, not changed**.

---

## 4. Architecture Decisions

- **D-01** Unity 6 LTS with the Input System package, for the gesture support T00006's camera needs (spec §15 D-01).
- **D-02** Controls built on UGUI pointer interfaces, not raw `Touch` polling, because `EventSystem` integration is what makes `IsPointerOverGameObject()` blocking work (spec §15 D-02).
- **D-03** All input exposed through one `MobileInputManager` façade so later tickets never depend on the widget layout (spec §15 D-03).
- **D-04** One `.asmdef` per folder (`Core`, `Input`, `UI`), with `Assets/Scripts/Data/` deliberately left in the default assembly so T00001's compilation context is untouched (spec §15 D-04).
- **D-05** `bundleVersion` starts at `0.1.0`; this milestone is `0.2.0` (spec §15 D-05).
- **D-06** The scaffold publishes input events and moves nothing on screen; locomotion is T00006 (spec §15 D-06).
- **D-07** `OnPointerExit` must not cancel an active drag; OS interruption is handled by `OnApplicationFocus(false)` and `OnDisable()` (code-review v1 #1, refactor v1; spec §11 EC-04 corrected by verify v2 Case 1).
- **D-08** Tactile polish: 0.92× scale punch on all seven buttons, Radial360 cooldown overlays, joystick alpha fade (design-review v1 #1, Ideas #1–#2).
- **D-09** The wheel's arc is a serialized parameter set on `CombatActionWheel` (`ArcCenter`, `ArcRadius`, `ArcStartDegrees`, `ArcStepDegrees`, `MirrorForLeftHand`) written by `ApplyArcLayout()`, not baked prefab coordinates; `ScaffoldBuilder` calls it rather than computing positions itself (design-review v2 Ideas #1–#2, ✅ APPLIED 2026-10-26).

---

## 5. Important Constraints

What any later change in this area must keep (spec §14 Review findings unless noted):

- **T00001 ownership.** `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` and `tests/DataBridge.Tests/**` stay untouched (spec §14).
- **Server and legacy client immutable.** `Server Files/**`, `Shaiya Core Client/**`, `Tools/` (spec §14).
- **`Assets/link.xml` must keep the four managed SQLite assemblies**, or IL2CPP strips the provider registration and `SqliteConnection.Open()` fails on device only (code-review v3 #1).
- **`Assets/csc.rsp` is temporary** — delete it once T00001 adds `#nullable enable` to `GameDatabase.cs`; Unity's `csc.rsp` cannot carry a comment saying so (code-review v3 #3).
- **Touch targets are measured against a reference device**, not `Screen.dpi`: slots ≥ 48 dp, attack ≥ 72 dp, ≥ 8 dp spacing at 1080×2340 @ 400 dpi (verify v2 #1, AC-22).
- **No HUD control may sit within ~30 dp of a safe-area edge.** The app runs full-screen, so Android's gesture strips stay live over it and `Screen.safeArea` does not report them; the bottom home gesture cannot be excluded at all, so clearance comes from layout (design-review v2 #1).
- **The joystick and wheel must stay clear on the narrow axis** — the arc is sized for it and guarded by a portrait clearance test (code-review v3 #2).
- **The joystick's `CanvasGroup` alone carries the idle/active fade**; its images stay opaque so `IdleAlpha` is what actually renders (design-review v2 #2).
- **The ready slot fill must stay light enough for the cooldown sweep to read** as a state change, ≥ ~2.2:1 (design-review v2 #3).
- **Every visible HUD image carries a sprite**; only the joystick's invisible touch catcher is unsprited (design-review v2 #4).
- **Zero per-frame allocation while input is held**, measured across 300 real frames (verify v2 #3, NFR-02).
- **`vSyncCount` must be zeroed before `targetFrameRate`** (spec §14); **every asset needs a committed `.meta`** (spec §14, AC-21); **canvas fixed at reference 1920×1080, match 0.5** (spec §6 FR-02) — every control's dp maths depends on it.

---

## 6. Open Items

No open findings. All 16 are closed: verify v2 #1–#5 plus Improvements #1–#4 and Suggestion #1, code-review v3 #1–#6, design-review v1 #1 and Ideas #1–#2, design-review v2 #1–#4 and Ideas #1–#3, code-review v1 #1 (via refactor v1).

Still outstanding, from task.md §4:

- **The work is not committed.** The design-review fix pass (9 modified files, 3 new sources) sits in the working tree on `T00002`; everything up to `fd8b1cf` is committed and merged to `main`.
- **MT-01 and MT-02 were never run** — no Android device and no macOS host were available to any session (spec §12; verify v2 §6).
- **Three closures rest on tracing, not a test**, because all are device-build behaviours: `Assets/link.xml` guarding IL2CPP stripping (code-review v3 #1), the iOS simulator archive (code-review v3 #6), and the real gesture-strip behaviour behind design-review v2 #1, whose test asserts layout rather than the system gesture.
- **Additional issue, deliberately not fixed:** the joystick root sits 48 u (21.2 dp) from the left and bottom safe-area edges — the same gesture-inset exposure as design-review v2 #1, on a control that report did not cite (task.md §4).
- **`T00002` is already merged into `main`** and is an ancestor of the current `T00003` work, so the fixes need merging forward (task.md §4).

---

## 7. Future Improvements

- Player locomotion, physics and the swipe-orbit camera — T00006 (spec §4 Not Included).
- Card modals, inventory, equipment and the HP/MP/SP HUD — T00003 (spec §4).
- Character art, meshes and animation — T00004 (spec §4); network, login and character select — T00005 (spec §4).
- Binding the radial cooldown overlays to real `SkillDef` data — T00006 (spec §4; design-review v1 Idea #1).
- Player-configurable control layout and keybinding; audio, settings and localisation — no ROADMAP milestone covers them (spec §4). The left-hand mirror flag exists but has no settings UI to surface it (design-review v2 Idea #2).
- **A design-token source of truth before T00003.** The project has none: `ui-design.md` §2–§4 are (Vue)-only and `mobile-game.md` specifies sizes but no colours, so every HUD colour is a raw value in prefab YAML and T00003 will invent a second palette beside it. Proposed as a `ShaiyaTheme` ScriptableObject under `Assets/Settings/` (design-review v2 Design-System Drift).
- **Target lock-on toggle and quick-interaction buttons**, which `mobile-game.md` §2.A mandates alongside the attack button and slots; spec §4 lists them under neither Included nor Not Included (design-review v2 INFO — specification clarification required).
- **HUD art has no owning ticket**; the built-in `Knob` sprite is an interim (design-review v2 INFO — specification clarification required).
- **Whether portrait is a supported orientation** for a two-thumb HUD is an open requirement question (code-review v3 INFO).
- A build-size pass trimming further Unity template packages before store submission (verify v2 Suggestion #1).

---

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.0 | Done | FR-01..FR-07, AC-01..AC-22, EC-01..EC-05, §13 security rules, §14 constraints (15 review-finding rules) |
| [plan.md](./plan.md) | rev 1 | Done | The 21 build-order tasks and the 28-row file change map |
| [task.md](./task.md) | — | Done | Stage-by-stage history and the full 16-entry activity log |
| [verify.md](./verify.md) | v2.1 | ✅ PASS (after fix pass v2.1) | The AC traceability matrix and why verify v1's PASS was overturned |
| [code-review.md](./code-review.md) | v3.1 | APPROVED (after fix pass v3.1) | The IL2CPP stripping reasoning and the six MEDIUM/LOW findings |
| [design-review.md](./design-review.md) | v2.1 | APPROVED (after fix pass v2.1) | Gesture-inset measurements, contrast numbers, the Design-System Drift note and the three applied Ideas |
| [refactor.md](./refactor.md) | v1 | ✅ BEHAVIOR PRESERVED | The joystick boundary-drag and focus-loss refactor record |
| [context.md](./context.md) | v1.0 | — | The pre-spec map of the repository and its constraints |
| [touched-files.md](./touched-files.md) | v1.0 | — | The intended modify / create / reuse / do-not-touch lists |

<!-- Run history -->
- v2 — 2026-10-26 — added verify v2 and code-review v3 with their fix passes: 161 files, 8 decisions, 0 open findings
- v1.1 — 2026-10-25 — fix pass for design-review Finding #1 & Ideas #1–#2
- v1 — 2026-10-25 — initial compression: 32 files, 7 decisions, 0 required open items
