# Touched Files — Unity Project Scaffold & Touch Controls

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

Paths below assume the Unity project sits at the **repository root**, matching the paths T00001 already committed to its map. This is unresolved — see `context.md` §6 Open Questions; if `/webkit-specify` places the project in `shaiya-mobile/` instead, every row here gains that prefix and T00001's map must be re-run.

## 1. Modify

None. No Unity project, script, asset, or build file exists in this repository: `Assets/`, `Packages/`, `ProjectSettings/`, `shaiya-mobile/`, `.gitignore` and `CHANGELOG.md` all checked → `ABSENT`.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `ProjectSettings/ProjectSettings.asset` | Unity project settings; holds the `bundleVersion` and `Android:bundleVersionCode` the version step writes | `find . -maxdepth 3 -name ProjectSettings` → no match |
| `ProjectSettings/` (remaining editor assets) | Quality, graphics, input and player settings generated with the project | `find . -maxdepth 3 -name ProjectSettings` → no match |
| `Packages/manifest.json` | Declares URP, the input backend and the Unity Test Framework packages | `find . -maxdepth 3 -name manifest.json` → only `graphify-out/manifest.json` |
| `Assets/Settings/URP-Mobile.asset` | URP render pipeline asset for the mobile tier | `find . -maxdepth 3 -name Assets` → no match |
| `Assets/Settings/URP-Mobile-Renderer.asset` | Renderer data for the mobile URP asset | `find . -maxdepth 3 -name Assets` → no match |
| `Assets/Scenes/Bootstrap.unity` | Entry scene wiring the game manager and the HUD canvas | `find . -maxdepth 3 -name Assets` → no match |
| `Assets/Scripts/Core/GameManager.cs` | Sets `Application.targetFrameRate = 60` and owns startup | `Test-Path Assets/Scripts/Core` → False |
| `Assets/Scripts/Core/Core.asmdef` | Assembly definition module required by `mobile-game.md` §2.E | `Test-Path Assets/Scripts/Core` → False |
| `Assets/Scripts/Input/MobileInputManager.cs` | Central touch input manager, the ROADMAP's first deliverable | `Test-Path Assets/Scripts/Input` → False |
| `Assets/Scripts/Input/VirtualJoystick.cs` | Left-thumb movement joystick with deadzone | `Test-Path Assets/Scripts/Input` → False |
| `Assets/Scripts/Input/CombatActionWheel.cs` | Right-thumb 4–6 slot action wheel and primary attack button | `Test-Path Assets/Scripts/Input` → False |
| `Assets/Scripts/Input/Input.asmdef` | Assembly definition for the touch control module | `Test-Path Assets/Scripts/Input` → False |
| `Assets/Scripts/UI/SafeAreaAdapter.cs` | Applies `Screen.safeArea` to the root canvas for notches and home bars | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/UI.asmdef` | Assembly definition for the UI module | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Prefabs/UI/HUDCanvas.prefab` | Root canvas prefab: Scale With Screen Size, reference `1920×1080`, Match `0.5` | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/VirtualJoystick.prefab` | Joystick visual with a ≥ 48 dp touch target | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/CombatActionWheel.prefab` | Action wheel with a 72×72 dp primary attack button | `Test-Path Assets/Prefabs` → False |
| `.gitignore` | `Library/ Temp/ Obj/ Build/ Builds/ Logs/ .vs/` must never be tracked | `Test-Path .gitignore` → False |
| `CHANGELOG.md` | Changelog target named by the project versioning config | `Test-Path CHANGELOG.md` → False |

Every new asset also ships its generated `.meta` file ([.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)); the `.meta` files are not listed row by row.

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Shaiya Core Client/CONFIG.INI` `[OPTION]` | 30 bound desktop actions (`KEY0`–`KEY19`, `ADD_KEY0`–`ADD_KEY9`) | The authoritative action set the wheel's 4–6 slots are chosen from — [Shaiya Core Client/CONFIG.INI:68-98](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L68-L98) |
| `Shaiya Core Client/CONFIG.INI` `[INTERFACE_1920X1200]` | Every desktop HUD element with its pixel anchor (quickslot, revolver slot, minimap, status and party bars, chat, buff bar) | Enumerates the on-screen surface the mobile layout must replace — [Shaiya Core Client/CONFIG.INI:116-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L116-L168) |
| `Shaiya Core Client/CONFIG.INI` `[VIDEO]` / `[USER]` | Legacy resolution `1360×768`, windowed, `USE_MOUSE=TRUE` | Confirms no touch input exists to port; the mobile input layer is new code — [Shaiya Core Client/CONFIG.INI:2-7](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L2-L7) |
| `.agents/config/shaiya-mobile.yml` | Version fields, watched and ignored paths, post-release checks | Defines what the implement run's version step writes — [.agents/config/shaiya-mobile.yml:19-21](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L19-L21) |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | T00002 scope and the boundary against T00003 and T00006 | Keeps card modals, HUD and the orbit camera out of this ticket — [.agents/specs/shaiya-mobile/ROADMAP.md:26](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L26) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` | T00001 owns these paths (specified, 0/5 implemented) — [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22) |
| `tools/data-extractor/` | T00001's extraction CLI — same open ticket |
| `Shaiya Core Client/` | Legacy desktop client: `Game.exe`, `sdev.dll`, `data.saf`/`data.sah` archives and `CONFIG.INI` are reference only, never edited |
| `Server Files/PSM_Client/Bin/` | Server binaries (`ps_game.exe`, `ps_login.exe`, `sdev.dll`) must not be modified |
| `Server Files/PSM_Client/Bin/Config/` | Production server configuration INI files must remain unaltered |
| `Database/*.bak` | Immutable server reference backups |
| `Tools/`, `tools/` | Third-party Shaiya editors (`SahEditor v2.22.exe`, `Shaiya File Converter V2.exe`, `shStudio 8.exe`): vendored binaries |
| `graphify-out/` | Generated code graph; refreshed with `graphify update .`, never hand-edited or committed |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | The milestone plan is read-only to this skill; a scope change belongs to `/webkit-specify` |
| `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `.vs/` | Unity caches and build output: never tracked — [.agents/rules/conditional/mobile-game.md:69-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L69-L70) |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/EditMode/Input/VirtualJoystickTests.cs` | new | Deadzone threshold, normalised direction vector, clamp at the joystick radius, release returns zero |
| `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` | new | Slot count within 4–6, slot-index resolution from a thumb-arc angle, primary attack raised separately from a slot |
| `Assets/Tests/EditMode/UI/SafeAreaAdapterTests.cs` | new | Anchor min/max computed from a simulated `Screen.safeArea` (notch, home bar, no inset) |
| `Assets/Tests/PlayMode/Core/FrameRateTests.cs` | new | `Application.targetFrameRate == 60` after `GameManager` startup, and the 30 FPS battery-saver path |
| `Assets/Tests/EditMode/Tests.EditMode.asmdef`, `Assets/Tests/PlayMode/Tests.PlayMode.asmdef` | new | Test assembly definitions referencing the Unity Test Framework |

`testing.md` records no Unity Test Framework convention (its tables are PHPUnit and web-frontend only — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)), so the EditMode/PlayMode split above is a proposal for `/webkit-specify` to confirm, not an established layout. It is listed as an Open Question in `context.md` §6.
