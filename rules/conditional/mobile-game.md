# Mobile Game: Unity 3D & Mobile MMORPG Client

Applies to any Unity 3D / C# mobile client project (e.g. `shaiya-mobile`, `Assets/**`, `Packages/**`, `ProjectSettings/**`). Read [ui-design.md](./ui-design.md) for visual layer standards, [database.md](./database.md) for game definitions export from MSSQL, and [code-quality.md](./code-quality.md) for C# conventions.

---

## 1. Project Layout & Scope

| Area | Folder / Path | Conventions & Responsibilities |
| :--- | :--- | :--- |
| **Project Root** | `shaiya-mobile/` (or repository root) | Unity 6 / Unity 2022+ LTS with Android / iOS Build Support |
| **Core Architecture** | `Assets/Scripts/Core/` | Service Locator / Dependency Injection, Game Manager, Event Bus, Object Pooling |
| **Network & Packets** | `Assets/Scripts/Network/` | Authoritative socket client, packet serialization, login/auth bridge |
| **Touch Controls** | `Assets/Scripts/Input/` | Virtual Joystick (left thumb), Combat Action Wheel (right thumb), Camera Controller |
| **Mobile UI** | `Assets/Scripts/UI/`, `Assets/UI/` | Canvas Scaler, Safe Area notch adapter, card-based modals (Inventory, Character, Mall) |
| **Combat & Entities** | `Assets/Scripts/Combat/`, `Assets/Scripts/Entities/` | Player movement, Monster AI/Targeting, Skill execution, Health bars |
| **Game Data Bridge** | `Assets/Scripts/Data/`, `Assets/Data/Export/` | SQLite database / JSON definitions exported from MSSQL `PS_GameDefs` |
| **Art & Assets** | `Assets/Art/` (`Textures/`, `Models/`, `Animations/`, `Audio/`) | URP mobile shaders, ASTC texture compression, low-draw-call prefabs |

---

## 2. Core Rules for Mobile Game Development

### A. Touch-First Controls & Ergonomics
- **No Keyboard/Mouse Assumptions**: The mobile client must be 100% playable with two thumbs.
- **Left Thumb (Movement)**: Floating or dynamic Virtual Joystick with responsive deadzones.
- **Right Thumb (Combat & Interaction)**: 
  - Primary Attack button (prominent, 72x72 dp minimum).
  - Combat Action Wheel: 4-6 surrounding skill shortcut slots arranged ergonomically within thumb arc.
  - Target lock-on toggle button and quick interaction (NPC dialog / loot pickup) button.
- **Camera Gestures**: Pinch-to-zoom and one-finger swipe to rotate camera around character. Raycasting on UI elements must block gameplay touch events (`EventSystem.current.IsPointerOverGameObject()`).

### B. Mobile UI & Responsive Safe Area
- **Prefab-First Architecture (Never Hardcode UI in C#)**:
  - Screen layouts, cards, buttons, text fields, and visual hierarchies MUST be authored as **Unity Prefabs** (`Assets/UI/Prefabs/` or `Assets/Prefabs/UI/`) so they can be visually styled, animated, and edited in the Unity Scene/Inspector.
  - C# screen scripts (`MonoBehaviour`) must strictly handle presentation logic, network callbacks, state, and event bindings via `[SerializeField]` fields.
  - Procedural / code-driven UI construction (`GameObject`, `AddComponent<Image>()`, manual pixel coordinates in C#) is strictly prohibited for production game screens, except as an optional fallback for headless automated tests.
- **Resolution & Scaling**:
  - Root `Canvas` configured to `Scale With Screen Size`.
  - Reference Resolution: `1920 x 1080` (or `2400 x 1080`), Match `0.5` (or Width/Height balanced).
- **Notch / Cutout Awareness**:
  - The root UI canvas or frame must include a `SafeAreaAdapter` component calculating `Screen.safeArea` to prevent UI clipping on modern phones with camera punch-holes or rounded corners.
- **Card-Based Modals**:
  - Replace desktop multi-window clutter with clean, animated **Card Overlays** (Inventory Card, Character Profile Card, Item Mall Cards, Quest Dialogue Card).
  - Minimum touch target: **48 x 48 dp** for all interactive buttons and slot icons with at least 8 dp margin.

### C. Game Data Bridge (MSSQL to Mobile)
- **Never Connect Unity Directly to MSSQL**:
  - Mobile clients never store `sa` credentials or establish direct TCP connections to SQL Server.
- **Static vs. Dynamic Data Separation**:
  - **Static Game Data**: Export definitions from `PS_GameDefs.dbo.Items`, `PS_GameDefs.dbo.Mobs`, `PS_GameDefs.dbo.Skills` into compressed SQLite (`gamedefs.db`) or binary JSON bundled in `Assets/StreamingAssets/` or downloaded via Addressables.
  - **Dynamic State**: Character inventory, gold, health, experience, and party state are synchronized strictly over authoritative network packets.

### D. Performance & Mobile Optimization
- **Target Framerate**: Set `Application.targetFrameRate = 60;` with an optional 30 FPS battery saver mode in settings.
- **Garbage Collection (Zero-Allocation Update Loops)**:
  - Never instantiate objects, allocate new arrays, or perform string concatenations in `Update()`, `FixedUpdate()`, or `LateUpdate()`.
  - Cache `WaitForSeconds` instances in Coroutines.
  - Use `StringBuilder` or pre-allocated buffers for HUD text updates (HP/MP/EXP).
- **Object Pooling**:
  - Projectiles, damage floaters, hit effects, and mob instances must be pooled via `ObjectPool<T>` (never `GameObject.Instantiate()` / `Destroy()` at runtime).
- **Draw Calls & Batching**:
  - Universal Render Pipeline (URP) with Mobile/Lit or Simple Lit shaders.
  - Combine sprite UI into Sprite Atlases.
  - Enable GPU Instancing on repetitive environment props and character accessories.
  - Texture compression: **ASTC** (Android 8.0+ / iOS standard) or ETC2 fallback.

### E. Scripting & Asset Integrity
- **Assembly Definitions**: Divide codebase into `.asmdef` modules (`Core.asmdef`, `Network.asmdef`, `UI.asmdef`, `Combat.asmdef`) to keep compilation fast.
- **Unity Meta Files**:
  - Every asset must have its corresponding `.meta` file committed to version control.
  - Never manually alter GUIDs in `.meta` files unless resolving duplicate conflicts.
- **Git Ignore**:
  - Always ignore `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, and `.vs/`. Never track cache folders.

### F. Unity Editor & Test Runner Performance
**Purpose**: Keep Unity verification cheap. Slow EditMode runs are almost always caused by unnecessary recompilation, asset refreshes, or repeated full test runs — not by the tests themselves.

- **Avoid unnecessary recompilation**:
  - Batch related changes before triggering Unity verification. Never edit one small file, wait for compilation, run tests, and repeat for every change.
  - Wait for Unity to finish **asset importing**, **script compilation**, **assembly reload**, and **package refresh** before issuing the next command. A command sent mid-reload is discarded or queued behind the reload.
- **EditMode test execution**:
  - Never run the full EditMode suite by default during development. Run **affected tests only**, a **specific test class**, or a **test category**.
  - The full suite runs only: before final delivery, during CI validation, or after major architecture changes.
  - If EditMode tests take longer than **5 minutes**, stop and investigate the cause before continuing.
- **Assembly Definition optimization**:
  - Production code and test code must be separated by `.asmdef`. Test assemblies reference only the runtime assemblies they need.
  - A single large assembly containing all scripts is prohibited: it inflates compilation time, domain reload time, and test startup time.
  - Recommended structure:

    ```
    Assets/
     ├── Scripts/
     │    ├── Core/Core.asmdef
     │    ├── UI/UI.asmdef
     │    ├── Network/Network.asmdef
     │    └── Combat/Combat.asmdef
     │
     └── Tests/
          └── EditMode/EditModeTests.asmdef
    ```
- **Unity iteration optimization**:
  - Enable **Enter Play Mode Options** where the project is compatible.
  - Consider disabling **Domain Reload** and **Scene Reload**.
  - Before disabling Domain Reload, make sure static fields and singleton state are reset explicitly (`[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]`); otherwise stale state leaks between play sessions and tests pass or fail for the wrong reason.
- **AI Agent Unity workflow**: agents must follow this order, once per change set — not once per file:
  1. **Plan** the full set of edits before touching anything.
  2. **Apply all related edits** in one batch (scripts, prefabs, asmdefs, data).
  3. **Trigger one refresh** and wait for importing, compilation, and assembly reload to complete.
  4. **Read the compile errors** and fix them all in one pass; return to step 3 only if new errors appear.
  5. **Run the affected tests only** (class or category), never the full suite.
  6. **Run the full suite once** at the end of the ticket, or when architecture changed.
  7. **Report** the command actually run and its result; never claim a Unity run that was not completed.

---

## 3. Review & Verification Checklist
When reviewing or verifying changes to mobile game code:
1. **Touch Ergonomics**: Are buttons easily reachable with thumbs? Are touch targets >= 48dp?
2. **Safe Area**: Does the UI render cleanly without being cut off by notches or home bars?
3. **Memory & GC**: Are there per-frame allocations in `Update()` loops?
4. **Data Contract**: Are item IDs, mob IDs, and skill formulas faithful to the Shaiya server definitions?
5. **Asset Cleanliness**: Are all `.meta` files present and matched?
6. **Prefab-First UI**: Are screens built as Unity Prefabs with `[SerializeField]` bindings instead of procedurally hardcoded in C#?
7. **Assembly Boundaries**: Does each new script sit in the right `.asmdef`, and do test assemblies reference only the runtime assemblies they use?
8. **Verification Cost**: Were the edits batched into one compile cycle, and was the test run scoped to the affected tests rather than the full EditMode suite?
