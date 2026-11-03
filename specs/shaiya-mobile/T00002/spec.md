# Feature Specification — Unity Project Scaffold & Touch Controls

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00002 |
| Feature Name | Unity Project Scaffold & Touch Controls |
| Created Date | 2026-10-25 |
| Specification Version | 1.0 |
| Status | Done |

---

## 1. Overview

- **What is being built:** A Unity 6 URP mobile project at the `shaiya-mobile/` repository root with a safe-area root canvas, a left-thumb virtual joystick, a right-thumb combat action wheel with a primary attack button, a central input manager, and a 60 FPS frame-rate policy.
- **Problem it solves:** The repository has a documented layout and a git remote but no Unity project at all, so no later ticket has anywhere to put code.
- **Why this feature exists:** Every subsequent milestone (card UI, asset pipeline, network bridge, combat) compiles into the assemblies, mounts on the canvas, and consumes the input events this ticket creates.

---

## 2. Objective

### Main Goals

1. Produce a buildable Unity 6 URP project targeting Android and iOS at the `shaiya-mobile/` repository root.
2. Deliver a root canvas that keeps all UI inside `Screen.safeArea` on notched and punch-hole devices.
3. Deliver a two-thumb touch control layer emitting movement and action events, with no gameplay logic attached.
4. Establish the assembly, test and frame-rate foundations the remaining five tickets build on.

### Expected Outcome

A developer can open `shaiya-mobile/` in Unity 6, enter Play Mode in `Assets/Scenes/Bootstrap.unity`, drag the left-thumb joystick and see a normalised direction vector published, tap the attack button and the action-wheel slots and see action events published, and observe `Application.targetFrameRate == 60`. The project builds for Android and iOS without compilation errors.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Project compiles in Unity 6 with no errors or warnings in project scripts | 0 errors, 0 warnings | Unity Editor console after a clean import |
| SC-02 | All UI stays inside the safe area on a simulated notch device | 0 px of UI outside `Screen.safeArea` | `Assets/Tests/PlayMode/UI/SafeAreaTests.cs` |
| SC-03 | Frame-rate target applied at startup | `Application.targetFrameRate == 60` | `Assets/Tests/PlayMode/Core/FrameRateTests.cs` |
| SC-04 | Every interactive touch control meets the minimum target size | ≥ 48 dp, attack button ≥ 72 dp | `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` |
| SC-05 | Input layer allocates nothing per frame while held | 0 B GC alloc per frame over 300 frames | `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` |
| SC-06 | EditMode and PlayMode suites pass | 100% pass | Unity Test Runner, both suites |

---

## 3. Background and Motivation

- **Current limitation:** `shaiya-mobile/` contains a git repository and `README.md` only; `Assets/`, `Packages/` and `ProjectSettings/` do not exist — `git ls-files` in `shaiya-mobile/` returns 1 file.
- **Business or technical reason:** The ROADMAP sequences T00003–T00006 after this milestone, and each one names paths inside `Assets/Scripts/` that cannot exist until the project does.
- **Why this solution is needed:** The legacy desktop client is mouse-and-keyboard driven (`USE_MOUSE=TRUE`, 30 bound keys in `CONFIG.INI`), so no touch input exists to port; the control layer is new code, and it must exist before anything can be played on a phone.

---

## 4. Scope

### Included

- Unity 6 project creation at `shaiya-mobile/` with URP, Android and iOS build support.
- `Packages/manifest.json` declaring URP, the Input System and the Unity Test Framework.
- URP mobile render pipeline and renderer assets, assigned in Graphics and Quality settings.
- `Assets/Scenes/Bootstrap.unity` entry scene.
- `GameManager` applying the 60 FPS target and the 30 FPS battery-saver mode.
- `SafeAreaAdapter` on the root canvas.
- `VirtualJoystick`, `CombatActionWheel` and `MobileInputManager`.
- Assembly definitions for `Core`, `Input`, `UI` and the two test assemblies.
- `.gitignore` covering Unity cache and build directories.
- `CHANGELOG.md` and the initial `bundleVersion` / `Android:bundleVersionCode` values.

### Not Included

- Player locomotion, character movement and the orbit camera — deferred to T00006; this ticket publishes input events and moves nothing.
- Card modals, inventory, equipment and the HP/MP/SP HUD — deferred to T00003.
- Character art, meshes and animation — deferred to T00004.
- Network connection, login and character select — deferred to T00005.
- Binding wheel slots to real skills — the slots publish slot indices; `SkillDef` binding is T00006.
- Player-configurable control layout and keybinding — not in the ROADMAP for this milestone.
- Audio, settings screens and localisation — no ROADMAP milestone covers them.

---

## 5. User Flow

### Flow 1 — Move the character with the left thumb (Player)

**Entry point:** `Assets/Scenes/Bootstrap.unity` in Play Mode, or a device build.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Presses a thumb inside the joystick region | `VirtualJoystick` captures the pointer and places the stick origin at the touch point | Joystick handle appears under the thumb |
| 2 | Drags the thumb | `VirtualJoystick` computes a direction vector clamped to radius `120` px and applies a deadzone of `0.15` | `MobileInputManager.MoveInput` publishes a `Vector2` of magnitude `0.0`–`1.0` |
| 3 | Releases the thumb | `VirtualJoystick` resets the handle and publishes `Vector2.zero` | Handle returns to centre; movement input stops |

**Failure paths:**

- Step 1, when the touch starts over a UI element that is not the joystick: `EventSystem.current.IsPointerOverGameObject()` blocks the capture → joystick does not activate.
- Step 2, when the drag magnitude is below the deadzone: the vector is reported as `Vector2.zero` → no movement is published, so a resting thumb does not drift.
- Step 2, when a second finger touches the joystick region: the second pointer is ignored → the original pointer keeps control.

### Flow 2 — Trigger an action with the right thumb (Player)

**Entry point:** `Assets/Scenes/Bootstrap.unity` in Play Mode, or a device build.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the primary attack button | `CombatActionWheel` raises the primary action | `MobileInputManager.PrimaryAttack` publishes once per tap |
| 2 | Taps a wheel slot | `CombatActionWheel` resolves the slot index from the tapped button | `MobileInputManager.ActionSlot` publishes slot index `0`–`5` |
| 3 | Holds a slot and releases outside it | `CombatActionWheel` cancels on pointer exit before release | No action event is published |

**Failure paths:**

- Step 1, when a card overlay covers the button (a later ticket): the pointer is consumed by the overlay → no action event, and gameplay touch is blocked.
- Step 2, when the slot index is outside `0`–`5`: the wheel rejects it and logs a warning → no event is published.

### Flow 3 — Run on a notched device (Player)

**Entry point:** Application start on a device whose `Screen.safeArea` is smaller than `Screen.width × Screen.height`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Launches the app | `SafeAreaAdapter` reads `Screen.safeArea` and sets the panel's `anchorMin` / `anchorMax` | All UI renders inside the safe area |
| 2 | Rotates the device or the inset changes | `SafeAreaAdapter` detects the changed rect and re-applies the anchors | Layout re-fits without a restart |

**Failure paths:**

- Step 1, when `Screen.safeArea` equals the full screen (no cutout): anchors are set to the full rect → layout is unchanged and no padding is introduced.

---

## 6. Functional Requirements

### FR-01 — Unity 6 URP project at the repository root

- **Requirement ID:** FR-01
- **Description:** The system must provide a Unity 6 project at `shaiya-mobile/` configured for URP with Android and iOS build support.
- **Expected Behavior:** `ProjectSettings/ProjectSettings.asset` exists with `bundleVersion` `0.1.0` and `Android:bundleVersionCode` `1`; `Packages/manifest.json` declares `com.unity.render-pipelines.universal`, `com.unity.inputsystem` and `com.unity.test-framework`; the URP asset at `Assets/Settings/URP-Mobile.asset` is assigned in Graphics settings. The project opens and compiles with 0 errors.
- **Verified by:** AC-01, AC-02

### FR-02 — Safe-area root canvas

- **Requirement ID:** FR-02
- **Description:** The system must keep all UI inside the device safe area.
- **Expected Behavior:** The root `Canvas` uses `Scale With Screen Size`, reference resolution `1920 × 1080`, Match `0.5`. A `SafeAreaAdapter` on the child panel sets `anchorMin = safeArea.position / screenSize` and `anchorMax = (safeArea.position + safeArea.size) / screenSize`, re-applying whenever `Screen.safeArea` or orientation changes.
- **Verified by:** AC-03, AC-04, AC-05

### FR-03 — Virtual joystick (left thumb)

- **Requirement ID:** FR-03
- **Description:** The system must provide a floating virtual joystick publishing a normalised movement vector.
- **Expected Behavior:** On pointer down inside its region the joystick origin moves to the touch point. On drag it publishes a `Vector2` whose magnitude is `0.0`–`1.0`, clamped to a `120` px radius, with a `0.15` deadzone below which it publishes `Vector2.zero`. On pointer up it publishes `Vector2.zero` and recentres. It ignores a second concurrent pointer.
- **Verified by:** AC-06, AC-07, AC-08, AC-09

### FR-04 — Combat action wheel and primary attack (right thumb)

- **Requirement ID:** FR-04
- **Description:** The system must provide a primary attack button and 4–6 radial slots publishing action events.
- **Expected Behavior:** The wheel renders `6` slots arranged on an arc within the right-thumb reach. **— superseded, see D-07.** Tapping the attack button publishes `PrimaryAttack` exactly once per tap. Tapping slot *n* publishes `ActionSlot(n)` for `n` in `0`–`5`. A pointer released outside the control it started on publishes nothing. A slot index outside `0`–`5` is rejected and logged.
- **Verified by:** AC-10, AC-11, AC-12, AC-13

### FR-05 — Central mobile input manager

- **Requirement ID:** FR-05
- **Description:** The system must expose all touch input through one component so later tickets subscribe to it rather than to individual widgets.
- **Expected Behavior:** `MobileInputManager` exposes `MoveInput` (`Vector2`), `PrimaryAttack` (event) and `ActionSlot` (`int` event). It allocates no memory per frame while input is held. It blocks gameplay input when `EventSystem.current.IsPointerOverGameObject()` is true for a non-control UI element.
- **Verified by:** AC-14, AC-15, AC-16

### FR-06 — Frame-rate policy

- **Requirement ID:** FR-06
- **Description:** The system must target 60 FPS with a 30 FPS battery-saver mode.
- **Expected Behavior:** `GameManager.Awake()` sets `Application.targetFrameRate = 60` and `QualitySettings.vSyncCount = 0`. `GameManager.SetBatterySaver(true)` sets `Application.targetFrameRate = 30`; `SetBatterySaver(false)` restores `60`.
- **Verified by:** AC-17, AC-18

### FR-07 — Assembly definitions and repository hygiene

- **Requirement ID:** FR-07
- **Description:** The system must split compilation into assembly modules and exclude Unity cache directories from version control.
- **Expected Behavior:** `Core.asmdef`, `Input.asmdef` and `UI.asmdef` exist; `Input` and `UI` reference `Core`; `Core` references neither. `Assets/Scripts/Data/` is left inside the default assembly so T00001's code is unaffected. `.gitignore` excludes `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `UserSettings/`, `MemoryCaptures/` and `.vs/`. Every created asset has a committed `.meta` file.
- **Verified by:** AC-19, AC-20, AC-21

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | No credentials, tokens or PII are introduced by the scaffold; details in §13 | 0 secrets in tracked files |
| NFR-02 | Performance | Input layer produces no per-frame garbage while input is held | 0 B GC alloc per frame over 300 frames |
| NFR-03 | Scalability | Assembly layout permits adding `Network` and `Combat` modules without editing existing `.asmdef` files | New module compiles without modifying `Core.asmdef` |
| NFR-04 | Maintainability | Folder layout matches the documented project layout | `shaiya-mobile/README.md` Project Layout section and `conditional/mobile-game.md` §1 |
| NFR-05 | Reliability | Repeated or concurrent touches cannot desynchronise the joystick state | A second concurrent pointer leaves the first pointer in control; pointer-up always recentres |

---

## 8. Technical Design

### Architecture

- **Where it fits:** The Unity client at `shaiya-mobile/`, layers `Core`, `Input` and `UI`.
- **Pattern followed:** Unity component architecture with assembly-definition modules per `conditional/mobile-game.md` §1 and §2.E — reference: `shaiya-mobile/README.md` Project Layout (no sibling Unity feature exists yet in this repository).

| Component | Status | Path |
| --- | --- | --- |
| `GameManager` | New | `Assets/Scripts/Core/GameManager.cs` |
| `Core.asmdef` | New | `Assets/Scripts/Core/Core.asmdef` |
| `MobileInputManager` | New | `Assets/Scripts/Input/MobileInputManager.cs` |
| `VirtualJoystick` | New | `Assets/Scripts/Input/VirtualJoystick.cs` |
| `CombatActionWheel` | New | `Assets/Scripts/Input/CombatActionWheel.cs` |
| `Input.asmdef` | New | `Assets/Scripts/Input/Input.asmdef` |
| `SafeAreaAdapter` | New | `Assets/Scripts/UI/SafeAreaAdapter.cs` |
| `UI.asmdef` | New | `Assets/Scripts/UI/UI.asmdef` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `Bootstrap` scene | `Assets/Scenes/Bootstrap.unity` | New | Entry scene hosting `GameManager` and the HUD canvas |
| `HUDCanvas` prefab | `Assets/Prefabs/UI/HUDCanvas.prefab` | New | Root canvas, scaler and safe-area panel |
| `VirtualJoystick` prefab | `Assets/Prefabs/UI/VirtualJoystick.prefab` | New | Joystick background and handle, ≥ 48 dp |
| `CombatActionWheel` prefab | `Assets/Prefabs/UI/CombatActionWheel.prefab` | New | Attack button ≥ 72 dp and 6 slots ≥ 48 dp |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `MoveInput` | `MobileInputManager` (singleton component) | `Vector2` | Joystick pointer down, drag, up |
| `BatterySaver` | `GameManager` | `bool` | `SetBatterySaver(bool)` is called |
| `ActivePointerId` | `VirtualJoystick` (private) | `int` | Pointer down and up |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| N/A — this ticket makes no network calls; the packet bridge is T00005 | N/A | N/A | N/A | N/A |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| N/A — no server-side component; the Shaiya server is an existing binary stack this ticket does not touch | N/A | N/A | N/A | N/A |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no backend classes; all classes are listed under Architecture | N/A | N/A | N/A |

**Request / response contract** — N/A — no endpoint is defined or called by this ticket.

```jsonc
// Request
// N/A — no network contract in T00002.
```

```jsonc
// 200 Success
// N/A — no network contract in T00002.
```

```jsonc
// 4xx Error
// N/A — no network contract in T00002.
```

**Processing logic**

1. `GameManager.Awake()` sets `Application.targetFrameRate = 60` and `QualitySettings.vSyncCount = 0`.
2. `SafeAreaAdapter.OnEnable()` reads `Screen.safeArea` and applies the computed anchors to its `RectTransform`.
3. `SafeAreaAdapter.Update()` re-applies only when the cached `Rect` or orientation differs from the current one.
4. `VirtualJoystick` handles `IPointerDownHandler`, `IDragHandler` and `IPointerUpHandler`, computing the clamped, deadzoned vector and pushing it to `MobileInputManager`.
5. `CombatActionWheel` handles per-button pointer events and raises `PrimaryAttack` or `ActionSlot(index)` on `MobileInputManager`.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| N/A — this ticket persists nothing; the SQLite bridge is T00001 | N/A | N/A |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| N/A — no table is created or changed | N/A | N/A | N/A | N/A | N/A |

**Relationships:** N/A — no database work in this ticket.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — no database work in this ticket | N/A | N/A |

**Data backfill / seed:** N/A — no database work in this ticket.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| N/A — no external service is contacted by this ticket | N/A | N/A | N/A | N/A | N/A |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | A clean clone of `shaiya-mobile/` | The project is opened in Unity 6 | The Editor console shows 0 compilation errors and 0 warnings from project scripts |
| AC-02 | FR-01 | The project is open | Graphics settings are inspected | The Scriptable Render Pipeline asset is `Assets/Settings/URP-Mobile.asset`, and `Packages/manifest.json` lists `com.unity.render-pipelines.universal`, `com.unity.inputsystem` and `com.unity.test-framework` |
| AC-03 | FR-02 | A simulated device with `Screen.safeArea` inset 100 px at the top | The Bootstrap scene loads | The safe-area panel's `anchorMin.y` and `anchorMax.y` match the inset ratio, and no UI rect extends outside `Screen.safeArea` |
| AC-04 | FR-02 | A simulated device with no cutout (`safeArea` equals the full screen) | The Bootstrap scene loads | `anchorMin` is `(0,0)` and `anchorMax` is `(1,1)`; no padding is added |
| AC-05 | FR-02 | The app is running on a notched device | The device is rotated | The safe-area anchors are recomputed within 1 frame and the layout fits the new inset |
| AC-06 | FR-03 | The Bootstrap scene is in Play Mode | A pointer goes down at `(200, 300)` inside the joystick region | The joystick origin is set to `(200, 300)` and the handle renders there |
| AC-07 | FR-03 | The joystick is active | The pointer is dragged 300 px from the origin | `MoveInput.magnitude` equals `1.0` (clamped at the 120 px radius) |
| AC-08 | FR-03 | The joystick is active | The pointer is dragged 10 px from the origin (below the 0.15 deadzone) | `MoveInput` equals `Vector2.zero` |
| AC-09 | FR-03 | The joystick is active with pointer id `0` | A second pointer id `1` goes down in the same region | The joystick keeps following pointer `0` and ignores pointer `1` |
| AC-10 | FR-04 | The Bootstrap scene is in Play Mode | The primary attack button is tapped once | `PrimaryAttack` is raised exactly once |
| AC-11 | FR-04 | The Bootstrap scene is in Play Mode | Wheel slot `3` is tapped | `ActionSlot` is raised once with value `3` |
| AC-12 | FR-04 | A pointer went down on slot `2` | The pointer is released outside slot `2` | No `ActionSlot` event is raised |
| AC-13 | FR-04 | The wheel is configured | `ActionSlot(6)` is requested programmatically | The call is rejected, a warning is logged, and no event is raised |
| AC-14 | FR-05 | The Bootstrap scene is in Play Mode | A subscriber reads `MobileInputManager.MoveInput` | It returns the same `Vector2` the joystick last published |
| AC-15 | FR-05 | The joystick is held at full deflection | 300 frames elapse | Total GC allocation attributable to the input layer is 0 B |
| AC-16 | FR-05 | A non-control UI element covers the touch point | A pointer goes down on it | `IsPointerOverGameObject()` is true and no joystick capture occurs |
| AC-17 | FR-06 | The Bootstrap scene loads | `GameManager.Awake()` has run | `Application.targetFrameRate` equals `60` and `QualitySettings.vSyncCount` equals `0` |
| AC-18 | FR-06 | The app is running at 60 FPS target | `GameManager.SetBatterySaver(true)` is called, then `SetBatterySaver(false)` | `Application.targetFrameRate` is `30`, then `60` |
| AC-19 | FR-07 | The project is open | The assembly definitions are inspected | `Core.asmdef`, `Input.asmdef` and `UI.asmdef` exist; `Input` and `UI` reference `Core`; `Core` references neither |
| AC-20 | FR-07 | A clean clone with a built `Library/` | `git status --short` is run in `shaiya-mobile/` | No path under `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `UserSettings/`, `MemoryCaptures/` or `.vs/` is listed |
| AC-21 | FR-07 | The project is open | Every asset created by this ticket is inspected | Each has a sibling `.meta` file tracked in git |
| AC-22 | NFR-04, FR-04 | The Bootstrap scene is in Play Mode | Every interactive control rect is measured in dp | Each is ≥ 48 × 48 dp, the attack button is ≥ 72 × 72 dp, and each has ≥ 8 dp margin |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A slot index outside `0`–`5` is requested | Rejected, warning logged, no event raised | AC-13 |
| EC-02 | Empty data | `Screen.safeArea` equals the full screen (device has no cutout) | Anchors set to full rect; no padding introduced | AC-04 |
| EC-03 | Permission | N/A — this ticket requests no OS permission (no camera, location, microphone or storage access) | No permission prompt is shown at startup | AC-01 |
| EC-04 | Failure | A pointer-up event is never delivered (touch cancelled by an OS interruption such as an incoming call) | `OnPointerUp` recentres the joystick and publishes `Vector2.zero`. `OnPointerExit` recentres only when no drag is active, so a drag that crosses the touch region keeps control until pointer-up. An OS interruption is caught by `OnApplicationFocus(false)` and `OnDisable()`, which both recentre and publish `Vector2.zero` | AC-09 |
| EC-05 | Unexpected behavior | Two fingers land in the joystick region, or the attack button is double-tapped rapidly | The joystick honours only the first pointer id; each discrete tap raises exactly one event | AC-09, AC-10 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `VirtualJoystick.ComputeVector` | Below deadzone → zero; at radius → magnitude 1.0; beyond radius → clamped to 1.0; exact deadzone boundary | AC-07, AC-08 |
| `CombatActionWheel.ResolveSlot` | Valid indices 0–5; index 6 and index −1 rejected | AC-11, AC-13 |
| `SafeAreaAdapter.ComputeAnchors` | Full-screen rect; 100 px top inset; bottom home-bar inset; landscape inset | AC-03, AC-04 |
| `GameManager.SetBatterySaver` | true → 30; false → 60 | AC-18 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Joystick drag flow | Bootstrap scene in PlayMode, simulated pointer | `MobileInputManager.MoveInput` matches the expected vector at each step; second pointer ignored | AC-06, AC-07, AC-09, AC-14 |
| Action wheel flow | Bootstrap scene in PlayMode, simulated taps | `PrimaryAttack` once per tap; `ActionSlot(3)` on slot 3; nothing on release-outside | AC-10, AC-11, AC-12 |
| Safe area flow | Bootstrap scene with an injected safe-area rect | No UI rect outside the safe area; re-fit on orientation change | AC-03, AC-05 |
| Frame rate and allocation | Bootstrap scene in PlayMode, joystick held 300 frames | `targetFrameRate == 60`; 0 B GC alloc attributable to input | AC-15, AC-17 |
| Touch target audit | Bootstrap scene in PlayMode | Every interactive rect ≥ 48 dp; attack ≥ 72 dp | AC-22 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Unity 6 with Android Build Support, a connected Android device | Build and run the Bootstrap scene on the device | App launches, joystick and wheel respond to both thumbs, no UI under the cutout | AC-01, AC-03, AC-22 |
| MT-02 | Unity 6 with iOS Build Support | Build the Xcode project and run on an iPhone with a notch | App launches; UI clears the notch and the home indicator | AC-03, AC-05 |
| MT-03 | A clean clone of the repository | Open in Unity 6, let it import, run `git status --short` | 0 compilation errors; no cache directory listed as untracked | AC-01, AC-20 |

**Test command:** Unity Test Runner — EditMode and PlayMode suites (`Window > General > Test Runner`), or `Unity.exe -runTests -testPlatform EditMode` and `-testPlatform PlayMode` in batch mode.

---

## 13. Security Considerations

### Authentication

- N/A — this ticket adds no authentication. The client does not connect to any server until T00005; no login screen, credential field or token exists in the scaffold.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Player (local device user) | Open the app, use the on-screen controls | N/A — no privileged action exists in this ticket |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `CombatActionWheel.ActionSlot(index)` | Integer, `0 ≤ index ≤ 5` | Call rejected; `Debug.LogWarning` with the offending index; no event raised |
| `VirtualJoystick` pointer id | Must equal the captured pointer id | Non-matching pointer ignored silently |
| `SafeAreaAdapter` safe-area rect | Width and height > 0 | Falls back to the full-screen rect |

### Data Protection

- **Sensitive fields:** N/A — the scaffold stores no user data, credentials or PII.
- **Exposure rules:** No input values are logged in release builds; the slot-rejection warning logs only the integer index.
- **Write protection:** N/A — no persistence layer exists in this ticket.

### API Security

- **Object access (IDOR):** N/A — no record ID crosses any boundary in this ticket.
- **Mass assignment:** N/A — no request binding exists in this ticket.
- **Rate limits:** N/A — no network route exists in this ticket.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §1, §2.A, §2.B, §2.D, §2.E; `conditional/code-quality.md` for C# naming and XML docstrings; `shaiya-mobile/README.md` Project Layout.
- **Do not change:** `Server Files/` (binaries, `Bin/Config/*.ini`, `Bin/Data/`), `Shaiya Core Client/` (including `data.saf`, `data.sah`, `CONFIG.INI`), `Database/*.bak`, `Tools/` and `tools/` executables, `graphify-out/`, `.agents/specs/shaiya-mobile/ROADMAP.md`. Inside the Unity project, do not place scripts in `Assets/Scripts/Data/` — T00001 owns that folder, and the assembly layout must leave it compiling in the default assembly.
- **Known pitfalls:** `Screen.safeArea` returns the full screen in the Editor unless a device simulator profile is active — the safe-area tests must inject the rect rather than read the real screen. `Application.targetFrameRate` is ignored when `vSyncCount` is non-zero, so both must be set. Creating an `.asmdef` that covers `Assets/Scripts/` wholesale would pull T00001's `Data/` folder into the `Core` assembly and break its build; scope each `.asmdef` to its own folder. `.meta` files must be committed with their assets or GUID references break for every other developer.
- **Config / environment:** Unity 6 LTS with Android Build Support and iOS Build Support; URP; Input System package. `ProjectSettings/ProjectSettings.asset` `bundleVersion` starts at `0.1.0`, `Android:bundleVersionCode` at `1`. No environment variable or secret is introduced.
- **Deployment / rollback:** Not deployed — this ticket produces no release artefact. Rollback is `git revert` of the T00002 branch merge; because the Unity project is created wholesale, reverting removes the whole project directory and no later ticket's work can survive it.
- **Review findings:**
  - code-review v1 #1 — dragging beyond joystick 300x300 touch boundary must not reset active drag; OnApplicationFocus(false) and OnDisable() handle interruption resets → fixed 2026-10-25
  - design-review v1 #1 — interactive buttons must provide tactile scale punch feedback (0.92x on pointer down) → fixed 2026-10-25
  - design-review v1 Ideas #1 & #2 — radial cooldown sweep overlays and dynamic alpha joystick fading (0.25 to 0.85) applied → 2026-10-25
  - verify v2 #1 — radial slots and the primary attack button must clear 48 / 72 dp with >= 8 dp spacing on a 1080x2340 @ 400 dpi reference device, measured through CanvasScaler rather than Screen.dpi -> fixed 2026-10-26
  - verify v2 #2 — the project must compile with 0 errors and 0 warnings from project scripts -> fixed 2026-10-26
  - verify v2 #3 — the 0 B per-frame guarantee must be measured across 300 real held frames, in Assets/Tests/PlayMode/Input/InputAllocationTests.cs -> fixed 2026-10-26
  - verify v2 #4 — the safe-area PlayMode tests must assert the computed anchors and the one-frame re-fit, not Clamp01 output -> fixed 2026-10-26
  - verify v2 #5 — the wheel's AC-10/AC-11/AC-12 tests must tap the real buttons through pointerClickHandler, exercising BindButtons() -> fixed 2026-10-26
  - code-review v3 #1 — the managed SQLite assemblies must stay in Assets/link.xml: IL2CPP strips the SQLitePCLRaw provider registration otherwise, and SqliteConnection.Open() then fails only on device -> fixed 2026-10-26
  - code-review v3 #2 — the joystick and the wheel must keep a usable gap on the narrow axis; the wheel arc is sized for it (radius 380 u, 20 deg steps from 85 deg) and guarded by a portrait clearance test -> fixed 2026-10-26
  - code-review v3 #3 — Assets/csc.rsp suppresses CS8632 for the whole predefined assembly only because Assets/Scripts/Data/GameDatabase.cs belongs to T00001; DELETE IT once T00001 adds '#nullable enable' to that file (Unity's csc.rsp cannot carry a comment saying so) -> fixed 2026-10-26
  - design-review v2 #1 — no HUD control may sit within ~30 dp of a safe-area edge: the app runs full-screen, so Android's gesture strips stay live over it and Screen.safeArea does not report them; the bottom home gesture cannot be excluded at all, so clearance must come from layout -> fixed 2026-10-26
  - design-review v2 #2 — the joystick's CanvasGroup alone carries the idle/active fade; its images stay opaque so IdleAlpha is what actually renders -> fixed 2026-10-26
  - design-review v2 #3 — the ready slot fill must stay light enough for the radial cooldown sweep to read as a state change (>= ~2.2:1) -> fixed 2026-10-26
  - design-review v2 #4 — every visible HUD image carries a sprite; only the joystick's invisible touch catcher is unsprited -> fixed 2026-10-26

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | The Unity project root is `shaiya-mobile/`, not the outer repository root | Every path in this spec and in T00003–T00006 shifts; T00001's `touched-files.md` would also need re-mapping | Confirmed — `shaiya-mobile/.git` exists with remote `ZentreLinkCore/shaiya-mobile`, and `shaiya-mobile/README.md` documents this exact layout |
| A-02 | Unity 6 LTS is installed and licensed on the build machine | The project cannot be created or opened; the whole ticket stalls | User decision, 2026-10-25 |
| ~~A-03~~ | ~~A six-slot wheel satisfies the "4–6 radial slots" range in the README and `mobile-game.md` §2.A~~ (retired 2026-10-31, D-07) | Slot count changes the prefab layout and `ResolveSlot` bounds; a one-line constant and prefab change | Confirmed by user, 2026-10-25 |
| A-04 | A 120 px radius and 0.15 deadzone are acceptable joystick defaults for first playtest | Feel is wrong on some screen densities; tuning is two serialised fields, no structural change | Confirmed by user, 2026-10-25 |
| A-05 | `Assets/Scenes/Bootstrap.unity` is an acceptable entry scene name alongside the README's Login, CharacterSelect and World scenes | A rename only; those three scenes belong to T00005 and T00006 | Unconfirmed — README names three scenes, none of them a boot scene |
| A-06 | The 1920 × 1080 reference resolution is preferred over 2400 × 1080 | Canvas scaling constant changes; no structural impact | Unconfirmed — `mobile-game.md:36` permits either |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Unity 6 LTS with the Input System package | Unity 2022.3 LTS; legacy `Input` class | User decision, 2026-10-25. The Input System has first-class touch, Enhanced Touch and gesture support, which T00006's pinch-zoom and swipe-orbit camera will need |
| D-02 | Joystick and wheel are built on UGUI pointer interfaces (`IPointerDownHandler`, `IDragHandler`, `IPointerUpHandler`) rather than raw `Touch` polling | Polling `Touch.touches` each frame; Input System `OnScreenStick` | Pointer interfaces integrate with `EventSystem`, which is what makes `IsPointerOverGameObject()` blocking work (FR-05); raw polling would bypass the UI raycaster and let touches fall through card overlays in T00003 |
| D-03 | Input is exposed through a single `MobileInputManager` façade rather than letting consumers subscribe to widgets directly | Each consumer references `VirtualJoystick` and `CombatActionWheel` | Later tickets must not depend on the widget layout; the façade lets the control scheme change without touching T00006 |
| D-04 | One `.asmdef` per folder (`Core`, `Input`, `UI`), with `Assets/Scripts/Data/` deliberately left out | A single `Scripts.asmdef` covering everything | T00001 owns `Data/` and is mid-implementation; pulling it into a new assembly would change its compilation context without its consent |
| D-05 | `bundleVersion` starts at `0.1.0` rather than `1.0.0` | Starting at `1.0.0` | Nothing is shippable until T00006; `0.x` signals pre-release, and `conditional/versioning.md` governs the bump from here |
| D-06 | The scaffold publishes input events but moves nothing on screen | Including a placeholder capsule driven by the joystick | The ROADMAP assigns locomotion and the camera to T00006; a placeholder would create throwaway code and blur the ticket boundary. Tests assert the published vector, which is verifiable without a moving object |
| D-07 | T00002's six-slot wheel is **superseded by R00001** and is not the current design; this spec stands as the record of what T00002 shipped, not as a build target for the wheel | Editing T00002's requirements to match R00001; deleting the superseded text | Recorded 2026-10-31. R00001 (Combat Action Wheel & HUD Layout Redesign, spec v1.2 Done) merged on 2026-10-31 as PR #6 and modified `CombatActionWheel.cs` and `MobileInputManager.cs` to a dual arc of 9 slots across 3 pages with an Auto-Attack toggle, because T00002's wheel "had only 6 slots and no paging, auto-attack or shortcuts" (R00001 spec section 3). Q-01's answer of "6 slots, confirmed 2026-10-25" was true then and is obsolete now. A Done ticket's requirements are not rewritten to match later work -- the history is what makes the change legible -- so the supersession is recorded instead |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~Is 6 the intended wheel slot count?~~ | -- | Resolved 2026-10-25: 6 slots. **Obsolete since 2026-10-31** -- R00001 replaced the wheel with 9 slots across 3 pages (D-07) |
| ~~Q-02~~ | ~~Are the joystick radius (120 px) and deadzone (0.15) acceptable?~~ | -- | Resolved 2026-10-25: 120 px and 0.15. Still current -- R00001 did not change the joystick, only made its movement cancel Auto-Attack |

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-31 | Minor | **R00001 supersession recorded** as D-07: the six-slot single arc described in FR-04 and section 8 is no longer the shipped design. Q-01 marked obsolete, A-03 retired | R00001 merged 2026-10-31 (PR #6) and rebuilt the wheel as 9 slots across 3 pages with Auto-Attack. Minor: nothing is required of T00002, which stays Done -- the entry exists so a reader does not build a six-slot wheel from a spec that reads as current | FR-04, 15, 16 |
| 1.0 | 2026-10-25 | Initial | Created specification | — | All |
| 1.0 | 2026-10-25 | Minor | Review findings recorded — /webkit-fix T00002 --design-review (run v1.1): #1 & Ideas #1–#2 | Tactile scale punch and modern visual enhancements applied | §14 |
| 1.0 | 2026-10-26 | Minor | EC-04 no longer names `OnPointerExit` as an interruption recentre path; it now states the guarded-exit plus `OnApplicationFocus(false)` / `OnDisable()` behaviour | Spec error found by verify run v2 (Case 1): EC-04 as written contradicted the code-review v1 Finding #1 fix that §14 already records as accepted, and implementing it literally would re-introduce that defect | §11 |
| 1.0 | 2026-10-26 | Minor | Review findings recorded — /webkit-fix T00002 --verify (run v2.1): #1-#5 fixed, Improvements #1-#4 and Suggestion #1 applied | Touch target sizing, warning-free compile, real-frame allocation measurement, and non-vacuous safe-area and wheel tests | §14 |
| 1.0 | 2026-10-26 | Minor | Review findings recorded — /webkit-fix T00002 --code-review (run v3.1): #1-#6 (all MEDIUM/LOW, applied at the user's request) | link.xml stripping guard, portrait control clearance, and the csc.rsp removal condition recorded as rules the code must keep | §14 |
| 1.0 | 2026-10-26 | Minor | Review findings recorded — /webkit-fix T00002 --design-review (run v2.1): #1-#4 fixed, Ideas #1-#3 applied at the user's request | Gesture-inset clearance, joystick idle opacity, cooldown readability and HUD sprites recorded as rules the code must keep | §14 |
