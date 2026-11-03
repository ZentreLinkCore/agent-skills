# Implementation Plan — Unity Project Scaffold & Touch Controls

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00002 |
| Feature Name | Unity Project Scaffold & Touch Controls |
| Specification | `.agents/specs/shaiya-mobile/T00002/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-25 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — resolved from `.agents/specs/shaiya-mobile/` and `shaiya-mobile/README.md`; Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`) |
| Backend | N/A — no server-side component. The Shaiya server (`ps_login.exe`, `ps_game.exe`) is an existing binary stack this ticket does not touch |
| Frontend | Unity 6 LTS, C#, URP; scripts under `Assets/Scripts/<Module>/`, `.cs` |
| HTTP client | N/A — no network layer until T00005 |
| State | Plain Unity components; `MobileInputManager` is the input façade (`Assets/Scripts/Input/MobileInputManager.cs`) |
| Database conventions | N/A — no database work; the SQLite bridge is T00001 |
| Design system | `Assets/Prefabs/UI/` — created by this ticket; no design system exists yet |
| Reference implementation | `shaiya-mobile/README.md` Project Layout + `.agents/rules/conditional/mobile-game.md` §1 — no sibling Unity feature exists in this repository |
| Checks | Unity Editor console: 0 errors, 0 warnings from project scripts after a clean import. `node .agents/scripts/check-changed.mjs` does not apply (no JS/TS bundle in this project) |
| Tests | Unity Test Framework — EditMode: `Unity.exe -runTests -testPlatform EditMode -projectPath shaiya-mobile`; PlayMode: same with `-testPlatform PlayMode`. No runner exists yet — installed in TASK-02 and the assemblies are created in TASK-03 |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Unity project (`Assets/`, `Packages/`, `ProjectSettings/`) | `ls -d shaiya-mobile/{Assets,Packages,ProjectSettings}`; `git ls-files` in `shaiya-mobile/` → 1 file (`README.md`) | NONE | CREATE — the repository holds a README and a git history only |
| Joystick / touch control component | context.md v1.0 — `graphify explain "VirtualJoystick" --all` → no node; graph holds 0 C#/Unity nodes | NONE | CREATE — no C# exists anywhere in the repository |
| Safe-area adapter | context.md v1.0 — `Test-Path Assets/Scripts/UI` → False | NONE | CREATE — named by `mobile-game.md:38` but not implemented |
| Game manager / frame-rate policy | context.md v1.0 — `Test-Path Assets/Scripts/Core` → False | NONE | CREATE — nothing sets `targetFrameRate` |
| URP render pipeline asset | `find . -maxdepth 3 -name Assets` → no match | NONE | CREATE — URP required by `mobile-game.md:59` |
| `.gitignore` | `Test-Path shaiya-mobile/.gitignore` → False | NONE | CREATE — required by `mobile-game.md:69-70` |
| `CHANGELOG.md` | `Test-Path shaiya-mobile/CHANGELOG.md` → False | NONE | CREATE — named as the changelog target by `.agents/config/shaiya-mobile.yml` |
| Legacy desktop control scheme | `Shaiya Core Client/CONFIG.INI` `[OPTION]` KEY0–ADD_KEY9 | 30 keyboard bindings, `USE_MOUSE=TRUE` | CREATE — mouse/keyboard only; no touch input exists to reuse |
| `Assets/Scripts/Data/` assembly | T00001 `touched-files.md:20-22` | T00001 owns it, 1/5 tasks done | REUSE (leave untouched) — deliberately excluded from this ticket's `.asmdef` scope per D-04 |

---

## 3. File Change Map

All paths are relative to the Unity project root `shaiya-mobile/`.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `ProjectSettings/` (full set) | Create | TASK-01 | FR-01 |
| 2 | `Packages/manifest.json` | Create | TASK-01 | FR-01 |
| 3 | `.gitignore` | Create | TASK-01 | FR-07 |
| 4 | `Assets/Settings/URP-Mobile.asset` | Create | TASK-02 | FR-01 |
| 5 | `Assets/Settings/URP-Mobile-Renderer.asset` | Create | TASK-02 | FR-01 |
| 6 | `Assets/Tests/EditMode/Tests.EditMode.asmdef` | Create | TASK-03 | NFR-04 |
| 7 | `Assets/Tests/PlayMode/Tests.PlayMode.asmdef` | Create | TASK-03 | NFR-04 |
| 8 | `Assets/Scripts/Core/Core.asmdef` | Create | TASK-04 | FR-07 |
| 9 | `Assets/Scripts/Core/GameManager.cs` | Create | TASK-05 | FR-06 |
| 10 | `Assets/Scripts/UI/UI.asmdef` | Create | TASK-06 | FR-07 |
| 11 | `Assets/Scripts/UI/SafeAreaAdapter.cs` | Create | TASK-07 | FR-02 |
| 12 | `Assets/Scripts/Input/Input.asmdef` | Create | TASK-08 | FR-07 |
| 13 | `Assets/Scripts/Input/MobileInputManager.cs` | Create | TASK-09 | FR-05 |
| 14 | `Assets/Scripts/Input/VirtualJoystick.cs` | Create | TASK-10 | FR-03 |
| 15 | `Assets/Scripts/Input/CombatActionWheel.cs` | Create | TASK-11 | FR-04 |
| 16 | `Assets/Prefabs/UI/HUDCanvas.prefab` | Create | TASK-12 | FR-02 |
| 17 | `Assets/Prefabs/UI/VirtualJoystick.prefab` | Create | TASK-13 | FR-03 |
| 18 | `Assets/Prefabs/UI/CombatActionWheel.prefab` | Create | TASK-14 | FR-04 |
| 19 | `Assets/Scenes/Bootstrap.unity` | Create | TASK-15 | FR-01, FR-06 |
| 20 | `Assets/Tests/EditMode/Core/GameManagerTests.cs` | Create | TASK-05 | AC-18 |
| 21 | `Assets/Tests/EditMode/UI/SafeAreaAdapterTests.cs` | Create | TASK-07 | AC-03, AC-04 |
| 22 | `Assets/Tests/EditMode/Input/VirtualJoystickTests.cs` | Create | TASK-10 | AC-07, AC-08 |
| 23 | `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` | Create | TASK-11 | AC-11, AC-13 |
| 24 | `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` | Create | TASK-16 | AC-06, AC-09, AC-10, AC-12, AC-14 |
| 25 | `Assets/Tests/PlayMode/UI/SafeAreaTests.cs` | Create | TASK-17 | AC-05, AC-16 |
| 26 | `Assets/Tests/PlayMode/Core/FrameRateTests.cs` | Create | TASK-18 | AC-15, AC-17 |
| 27 | `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` | Create | TASK-19 | AC-22 |
| 28 | `CHANGELOG.md` | Create | TASK-20 | FR-01 |

---

## 4. Phase 1 — Preparation

- **Goal:** A Unity 6 URP project exists at `shaiya-mobile/`, opens without errors, and has a working test runner.
- **Exit check:** The project opens in Unity 6 with 0 compilation errors; the Test Runner window lists both EditMode and PlayMode suites; `git status --short` lists no cache directory.

- [x] **TASK-01 — Create the Unity 6 project and repository hygiene**
  - **Files:** `ProjectSettings/` (Create), `Packages/manifest.json` (Create), `.gitignore` (Create)
  - **Change:** Create a Unity 6 LTS project at `shaiya-mobile/` using the 3D (URP) template with Android and iOS build support. Set `ProjectSettings/ProjectSettings.asset` `bundleVersion` to `0.1.0` and `Android:bundleVersionCode` to `1`. Add `com.unity.inputsystem` and `com.unity.test-framework` to `Packages/manifest.json`. Write `.gitignore` excluding `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `UserSettings/`, `MemoryCaptures/`, `.vs/`.
  - **Test:** None — project generation has no behavior of its own; proven by the phase exit check and AC-01/AC-20 in TASK-21.
  - **Covers:** FR-01, FR-07
  - **Depends on:** None
  - **Done when:** The project opens in Unity 6 with 0 errors, and `git status --short` in `shaiya-mobile/` lists no path under an ignored directory.

- [x] **TASK-02 — Configure the URP mobile render pipeline**
  - **Files:** `Assets/Settings/URP-Mobile.asset` (Create), `Assets/Settings/URP-Mobile-Renderer.asset` (Create)
  - **Change:** Create a URP asset and renderer data tuned for mobile (HDR off, MSAA 2×, shadow cascades 1, shadow distance 50). Assign the asset in Project Settings → Graphics and in the Quality level used for Android and iOS.
  - **Test:** None — configuration assets carry no behavior; verified by AC-02 in TASK-21.
  - **Covers:** FR-01
  - **Depends on:** TASK-01
  - **Done when:** Project Settings → Graphics shows `URP-Mobile.asset` as the Scriptable Render Pipeline asset and the scene renders through URP.

- [x] **TASK-03 — Create the test assemblies**
  - **Files:** `Assets/Tests/EditMode/Tests.EditMode.asmdef` (Create), `Assets/Tests/PlayMode/Tests.PlayMode.asmdef` (Create)
  - **Change:** Create EditMode and PlayMode test assembly definitions referencing `UnityEngine.TestRunner`, `UnityEditor.TestRunner` (EditMode only) and `nunit.framework.dll`, with `Test Assemblies` enabled. Reference `Core`, `Input` and `UI` assemblies once they exist (added in TASK-04, TASK-06, TASK-08).
  - **Test:** A placeholder passing test in each assembly proves the runner works, replaced by real tests from TASK-05 onward.
  - **Covers:** NFR-04
  - **Depends on:** TASK-01
  - **Done when:** The Test Runner window lists both suites and the placeholder test passes in each.

---

## 5. Phase 2 — Backend

- **Goal:** N/A — this ticket has no server-side component. The core runtime layer (game manager and frame-rate policy) is built here because it is the dependency root for the UI and input layers.
- **Exit check:** `Core.asmdef` compiles in isolation and `GameManagerTests` passes.

- [x] **TASK-04 — Create the Core assembly definition**
  - **Files:** `Assets/Scripts/Core/Core.asmdef` (Create)
  - **Change:** Create `Core.asmdef` with no references to other project assemblies, scoped to `Assets/Scripts/Core/` only. Do not place an `.asmdef` at `Assets/Scripts/` level — `Assets/Scripts/Data/` belongs to T00001 and must stay in the default assembly (D-04).
  - **Test:** None — an assembly definition has no behavior; proven by AC-19 in TASK-21.
  - **Covers:** FR-07
  - **Depends on:** TASK-01
  - **Done when:** `Core.asmdef` exists, compiles, and `Assets/Scripts/Data/` is not inside its scope.

- [x] **TASK-05 — Implement GameManager and the frame-rate policy**
  - **Files:** `Assets/Scripts/Core/GameManager.cs` (Create), `Assets/Tests/EditMode/Core/GameManagerTests.cs` (Create)
  - **Change:** `GameManager.Awake()` sets `Application.targetFrameRate = 60` and `QualitySettings.vSyncCount = 0`. Add `SetBatterySaver(bool)` setting `30` when true and `60` when false, exposing `IsBatterySaver`. XML docstrings on all public members.
  - **Test:** `Assets/Tests/EditMode/Core/GameManagerTests.cs` — asserts `SetBatterySaver(true)` yields `targetFrameRate == 30` and `SetBatterySaver(false)` yields `60`.
  - **Covers:** FR-06, AC-18
  - **Depends on:** TASK-04, TASK-03
  - **Done when:** `GameManagerTests` passes in the EditMode suite.

- [x] **TASK-06 — Create the UI assembly definition**
  - **Files:** `Assets/Scripts/UI/UI.asmdef` (Create)
  - **Change:** Create `UI.asmdef` referencing `Core`, scoped to `Assets/Scripts/UI/`.
  - **Test:** None — an assembly definition has no behavior; proven by AC-19 in TASK-21.
  - **Covers:** FR-07
  - **Depends on:** TASK-04
  - **Done when:** `UI.asmdef` exists, references `Core`, and compiles.

- [x] **TASK-07 — Implement SafeAreaAdapter**
  - **Files:** `Assets/Scripts/UI/SafeAreaAdapter.cs` (Create), `Assets/Tests/EditMode/UI/SafeAreaAdapterTests.cs` (Create)
  - **Change:** Component computing `anchorMin = safeArea.position / screenSize` and `anchorMax = (safeArea.position + safeArea.size) / screenSize`, applied in `OnEnable` and re-applied in `Update` only when the cached rect or orientation changed. Expose `ComputeAnchors(Rect safeArea, Vector2 screenSize)` as a pure static method so it is testable without a device. Fall back to the full-screen rect when width or height is 0.
  - **Test:** `Assets/Tests/EditMode/UI/SafeAreaAdapterTests.cs` — asserts anchors for a full-screen rect (0,0)–(1,1), a 100 px top inset, a bottom home-bar inset, and a landscape inset; asserts the zero-size fallback.
  - **Covers:** FR-02, AC-03, AC-04
  - **Depends on:** TASK-06, TASK-03
  - **Done when:** `SafeAreaAdapterTests` passes in the EditMode suite.

- [x] **TASK-08 — Create the Input assembly definition**
  - **Files:** `Assets/Scripts/Input/Input.asmdef` (Create)
  - **Change:** Create `Input.asmdef` referencing `Core` and `Unity.InputSystem`, scoped to `Assets/Scripts/Input/`.
  - **Test:** None — an assembly definition has no behavior; proven by AC-19 in TASK-21.
  - **Covers:** FR-07
  - **Depends on:** TASK-04
  - **Done when:** `Input.asmdef` exists, references `Core` and `Unity.InputSystem`, and compiles.

- [x] **TASK-09 — Implement MobileInputManager**
  - **Files:** `Assets/Scripts/Input/MobileInputManager.cs` (Create)
  - **Change:** Façade component exposing `Vector2 MoveInput { get; }`, `event Action PrimaryAttack`, `event Action<int> ActionSlot`, plus internal setters the joystick and wheel call. No allocation on the publish path: cache delegates, no closures, no LINQ, no string work. Provide `bool IsPointerBlocked()` wrapping `EventSystem.current.IsPointerOverGameObject()`.
  - **Test:** Covered by `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` (TASK-16) and the allocation assertion in TASK-18, because the façade has no behavior independent of its publishers.
  - **Covers:** FR-05, AC-14
  - **Depends on:** TASK-08
  - **Done when:** The component compiles and exposes the three members; its behavior is proven green in TASK-16.

- [x] **TASK-10 — Implement VirtualJoystick**
  - **Files:** `Assets/Scripts/Input/VirtualJoystick.cs` (Create), `Assets/Tests/EditMode/Input/VirtualJoystickTests.cs` (Create)
  - **Change:** Implement `IPointerDownHandler`, `IDragHandler`, `IPointerUpHandler`. Serialised `radius = 120f` and `deadzone = 0.15f`. Capture the first pointer id and ignore others until release. Expose `static Vector2 ComputeVector(Vector2 delta, float radius, float deadzone)` as a pure method. On pointer up or pointer exit, recentre and publish `Vector2.zero` to `MobileInputManager`.
  - **Test:** `Assets/Tests/EditMode/Input/VirtualJoystickTests.cs` — asserts below-deadzone → `Vector2.zero`, at radius → magnitude `1.0`, beyond radius → clamped to `1.0`, and the exact deadzone boundary.
  - **Covers:** FR-03, AC-07, AC-08
  - **Depends on:** TASK-09, TASK-03
  - **Done when:** `VirtualJoystickTests` passes in the EditMode suite.

- [x] **TASK-11 — Implement CombatActionWheel**
  - **Files:** `Assets/Scripts/Input/CombatActionWheel.cs` (Create), `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` (Create)
  - **Change:** Six slot buttons plus a primary attack button. `RaisePrimaryAttack()` publishes once per tap. `RaiseActionSlot(int index)` validates `0 ≤ index ≤ 5`, publishing on success and calling `Debug.LogWarning` with the index on failure. A pointer released outside the control it started on publishes nothing (handle `IPointerExitHandler`).
  - **Test:** `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` — asserts indices 0–5 publish the matching value, index 6 and index −1 are rejected with no event raised and a warning logged.
  - **Covers:** FR-04, AC-11, AC-13
  - **Depends on:** TASK-09, TASK-03
  - **Done when:** `CombatActionWheelTests` passes in the EditMode suite.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** The prefabs and scene wire the components together so both thumbs drive the input façade inside the safe area.
- **Exit check:** Bootstrap scene runs in Play Mode; all PlayMode tests green; every interactive rect meets its dp minimum.

- [x] **TASK-12 — Build the HUDCanvas prefab**
  - **Files:** `Assets/Prefabs/UI/HUDCanvas.prefab` (Create)
  - **Change:** Root `Canvas` (Screen Space – Overlay) with `CanvasScaler` set to Scale With Screen Size, reference resolution `1920 × 1080`, Match `0.5`. Child `SafeAreaPanel` carrying `SafeAreaAdapter`. Include an `EventSystem` with the Input System UI Input Module.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/SafeAreaTests.cs` (TASK-17) — a prefab has no behavior of its own.
  - **Covers:** FR-02
  - **Depends on:** TASK-07
  - **Done when:** The prefab instantiates with the scaler values above and the safe-area panel resizes under an injected inset.

- [x] **TASK-13 — Build the VirtualJoystick prefab**
  - **Files:** `Assets/Prefabs/UI/VirtualJoystick.prefab` (Create)
  - **Change:** Background and handle images with `VirtualJoystick` attached, anchored bottom-left inside the safe-area panel, interactive rect ≥ 48 × 48 dp with ≥ 8 dp margin.
  - **Test:** Covered by `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` (TASK-19) and `TouchFlowTests.cs` (TASK-16).
  - **Covers:** FR-03
  - **Depends on:** TASK-10, TASK-12
  - **Done when:** Dragging the handle in Play Mode changes `MobileInputManager.MoveInput`.

- [x] **TASK-14 — Build the CombatActionWheel prefab**
  - **Files:** `Assets/Prefabs/UI/CombatActionWheel.prefab` (Create)
  - **Change:** Primary attack button ≥ 72 × 72 dp with six slot buttons ≥ 48 × 48 dp on an arc within right-thumb reach, anchored bottom-right inside the safe-area panel, ≥ 8 dp margins, `CombatActionWheel` attached and slots wired to indices 0–5.
  - **Test:** Covered by `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` (TASK-19) and `TouchFlowTests.cs` (TASK-16).
  - **Covers:** FR-04
  - **Depends on:** TASK-11, TASK-12
  - **Done when:** Tapping the attack button and slot 3 in Play Mode raises `PrimaryAttack` and `ActionSlot(3)`.

- [x] **TASK-15 — Assemble the Bootstrap scene**
  - **Files:** `Assets/Scenes/Bootstrap.unity` (Create)
  - **Change:** Scene containing a `GameManager` object, the `HUDCanvas` prefab instance with the joystick and wheel prefabs parented into the safe-area panel, and a `MobileInputManager`. Set it as the first entry in Build Settings → Scenes In Build.
  - **Test:** Covered by every PlayMode test (TASK-16 to TASK-19), all of which load this scene.
  - **Covers:** FR-01, FR-06
  - **Depends on:** TASK-05, TASK-13, TASK-14
  - **Done when:** Entering Play Mode shows both controls inside the safe area and `Application.targetFrameRate` is `60`.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task EditMode tests already exist; this phase adds the PlayMode tests that span components and runs everything together.
- **Exit check:** Both suites green; AC walk in §8 complete; MT-01 to MT-03 run.

- [x] **TASK-16 — PlayMode touch flow tests**
  - **Files:** `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` (Create)
  - **Change:** Load the Bootstrap scene and simulate pointers: joystick origin follows pointer down at `(200, 300)`; drag publishes the expected vector; a second pointer id is ignored; one tap raises `PrimaryAttack` exactly once; slot 3 raises `ActionSlot(3)`; a pointer released outside slot 2 raises nothing.
  - **Covers:** AC-06, AC-09, AC-10, AC-12, AC-14
  - **Depends on:** TASK-15
  - **Done when:** `Unity.exe -runTests -testPlatform PlayMode` reports all `TouchFlowTests` passing.

- [x] **TASK-17 — PlayMode safe-area and input-blocking tests**
  - **Files:** `Assets/Tests/PlayMode/UI/SafeAreaTests.cs` (Create)
  - **Change:** Inject a safe-area rect with a 100 px top inset and assert no UI rect falls outside it; change orientation and assert re-fit within 1 frame; place a non-control UI element over the joystick and assert no capture occurs.
  - **Covers:** AC-05, AC-16, SC-02
  - **Depends on:** TASK-15
  - **Done when:** All `SafeAreaTests` pass in the PlayMode suite.

- [x] **TASK-18 — PlayMode frame-rate and allocation tests**
  - **Files:** `Assets/Tests/PlayMode/Core/FrameRateTests.cs` (Create)
  - **Change:** Assert `Application.targetFrameRate == 60` and `QualitySettings.vSyncCount == 0` after scene load. Hold the joystick at full deflection for 300 frames under `Unity.Profiling.Recorder` for GC allocation and assert 0 B attributable to the input layer.
  - **Covers:** AC-15, AC-17, SC-03, SC-05
  - **Depends on:** TASK-15
  - **Done when:** All `FrameRateTests` pass in the PlayMode suite.

- [x] **TASK-19 — PlayMode touch target audit**
  - **Files:** `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` (Create)
  - **Change:** Enumerate every `Selectable` and pointer-handling rect in the Bootstrap scene, convert each to dp using `Screen.dpi`, and assert ≥ 48 × 48 dp, attack button ≥ 72 × 72 dp, and ≥ 8 dp margin between neighbouring interactive rects.
  - **Covers:** AC-22, SC-04
  - **Depends on:** TASK-15
  - **Done when:** All `TouchTargetTests` pass in the PlayMode suite.

- [x] **TASK-20 — Initialise CHANGELOG and version fields**
  - **Files:** `CHANGELOG.md` (Create)
  - **Change:** Create `CHANGELOG.md` with a `0.1.0` entry describing the scaffold and touch control layer, per `conditional/versioning.md` and `.agents/config/shaiya-mobile.yml`. Confirm `bundleVersion` is `0.1.0` and `Android:bundleVersionCode` is `1`.
  - **Test:** None — a changelog entry has no runtime behavior.
  - **Covers:** FR-01
  - **Depends on:** TASK-19
  - **Done when:** `CHANGELOG.md` contains the `0.1.0` entry and the two version fields match it.

- [x] **TASK-21 — Full suite run and project integrity check**
  - **Files:** None — manual plus existing suites
  - **Change:** Run both test suites. Verify AC-01 (0 errors, 0 warnings on clean import), AC-02 (URP asset assigned, three packages present), AC-19 (`.asmdef` references), AC-20 (`git status --short` clean of cache dirs) and AC-21 (every new asset has a tracked `.meta`). Run MT-01 to MT-03.
  - **Covers:** AC-01, AC-02, AC-19, AC-20, AC-21, SC-01, SC-06
  - **Depends on:** TASK-20
  - **Done when:** Both suites report 100% pass and all five checks above hold.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Manual | MT-03 — clean clone, open in Unity 6, read the console | TASK-21 |
| AC-02 | Manual | Inspect Project Settings → Graphics and `Packages/manifest.json` | TASK-21 |
| AC-03 | Automated | EditMode — `SafeAreaAdapterTests` (100 px top inset case) | TASK-07 |
| AC-04 | Automated | EditMode — `SafeAreaAdapterTests` (full-screen rect case) | TASK-07 |
| AC-05 | Automated | PlayMode — `SafeAreaTests` (orientation change case) | TASK-17 |
| AC-06 | Automated | PlayMode — `TouchFlowTests` (pointer down at 200,300) | TASK-16 |
| AC-07 | Automated | EditMode — `VirtualJoystickTests` (at and beyond radius) | TASK-10 |
| AC-08 | Automated | EditMode — `VirtualJoystickTests` (below deadzone) | TASK-10 |
| AC-09 | Automated | PlayMode — `TouchFlowTests` (second pointer ignored) | TASK-16 |
| AC-10 | Automated | PlayMode — `TouchFlowTests` (single tap raises once) | TASK-16 |
| AC-11 | Automated | EditMode — `CombatActionWheelTests` (slot 3) | TASK-11 |
| AC-12 | Automated | PlayMode — `TouchFlowTests` (release outside slot 2) | TASK-16 |
| AC-13 | Automated | EditMode — `CombatActionWheelTests` (index 6 rejected) | TASK-11 |
| AC-14 | Automated | PlayMode — `TouchFlowTests` (façade value matches joystick) | TASK-16 |
| AC-15 | Automated | PlayMode — `FrameRateTests` (300-frame allocation recorder) | TASK-18 |
| AC-16 | Automated | PlayMode — `SafeAreaTests` (UI element blocks capture) | TASK-17 |
| AC-17 | Automated | PlayMode — `FrameRateTests` (targetFrameRate and vSync) | TASK-18 |
| AC-18 | Automated | EditMode — `GameManagerTests` (battery saver toggle) | TASK-05 |
| AC-19 | Manual | Inspect the three `.asmdef` files and their references | TASK-21 |
| AC-20 | Manual | `git status --short` in `shaiya-mobile/` after a build | TASK-21 |
| AC-21 | Manual | Confirm a tracked `.meta` beside every created asset | TASK-21 |
| AC-22 | Automated | PlayMode — `TouchTargetTests` (dp audit) | TASK-19 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | Install Unity 6 LTS with Android Build Support and iOS Build Support via Unity Hub | Before TASK-01 | Uninstall the editor module |
| 2 | Create the Unity 6 project at `shaiya-mobile/` from the 3D (URP) template (Unity Hub cannot be driven by the implementing skill) | TASK-01 | Delete `Assets/`, `Packages/`, `ProjectSettings/` — the git repo and `README.md` survive |
| 3 | `git checkout -b T00002` in `shaiya-mobile/` (the repo is currently on branch `T00001`) | Before the first edit, per the Mandatory Branch Gate | `git checkout T00001 && git branch -D T00002` |
| 4 | In the Editor: Window → Package Manager → install Input System (accept the editor restart prompt) and Test Framework | After TASK-01 | Remove the package entries from `Packages/manifest.json` |
| 5 | Run both suites: `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` then `-testPlatform PlayMode` | TASK-21 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan | All |
