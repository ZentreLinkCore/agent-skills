# Ticket Context — Unity Project Scaffold & Touch Controls

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Feature | Unity Project Scaffold & Touch Controls |
| Request | /webkit-context T00002 base on ROADMAP.md |
| Context Run | v1.0 — 2026-10-25 — initial |
| Graphify | used — no match for the Unity client layer (graph holds 0 C#/Unity nodes; only server Lua, AI `.H`, JSON and `.mjs`) · commands: `explain "VirtualJoystick" --all` ×1 (no node found), graph composition scan ×1 |

---

## 1. Purpose (as requested)

Stand up the Shaiya Mobile Unity client from nothing: initialise a URP mobile project (Unity 2022+ LTS / Unity 6 with Android and iOS build support), a root Canvas that respects the device safe area, and the two-thumb touch control layer — a left-thumb virtual joystick for movement and a right-thumb combat action wheel with a primary attack button — driven by a central mobile input manager, with the client locked to a 60 FPS target frame rate. This is the ROADMAP milestone that turns the repository from a server-and-legacy-desktop-client tree into an actual buildable mobile client, and it is what every later ticket (card UI, asset pipeline, network bridge, combat) is built on top of.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile); specs live in `.agents/specs/shaiya-mobile/` — [.agents/rules/core/project-gate.md:13](file:///C:/ShaiyaServer/.agents/rules/core/project-gate.md#L13)
- Required Unity folder layout: `Assets/Scripts/Core/`, `Assets/Scripts/Input/`, `Assets/Scripts/UI/` + `Assets/UI/`, `Assets/Art/` — [.agents/rules/conditional/mobile-game.md:12-18](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L12-L18)
- Touch layer contract: floating/dynamic virtual joystick (left thumb), 4–6 slot action wheel plus a 72×72 dp primary attack button (right thumb) — [.agents/rules/conditional/mobile-game.md:26-30](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L26-L30)
- Canvas contract: Scale With Screen Size, reference resolution `1920×1080` (or `2400×1080`), Match `0.5`, plus a `SafeAreaAdapter` reading `Screen.safeArea`; min touch target 48×48 dp with 8 dp margin — [.agents/rules/conditional/mobile-game.md:35-41](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L35-L41)
- Performance contract: `Application.targetFrameRate = 60;` with an optional 30 FPS battery saver, zero per-frame allocations, `ObjectPool<T>` instead of runtime `Instantiate`/`Destroy` — [.agents/rules/conditional/mobile-game.md:51-58](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L51-L58)
- Compilation is split by assembly definition (`Core.asmdef`, `Network.asmdef`, `UI.asmdef`, `Combat.asmdef`), every asset ships its `.meta`, and `Library/ Temp/ Obj/ Build/ Builds/ Logs/ .vs/` are never tracked — [.agents/rules/conditional/mobile-game.md:65-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L65-L70)
- Versioning targets are Unity-specific: `ProjectSettings/ProjectSettings.asset` keys `bundleVersion` and `Android:bundleVersionCode`, changelog `CHANGELOG.md`, watched paths `Assets/ Packages/ ProjectSettings/` — [.agents/config/shaiya-mobile.yml:19-21](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L19-L21)
- Render pipeline is URP with Mobile/Lit or Simple Lit shaders and ASTC (ETC2 fallback) texture compression — [.agents/rules/conditional/mobile-game.md:59-63](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L59-L63)

## 3. Key Findings

- **Entry point:** none exists — there is no Unity project in this repository. `Assets/`, `Packages/`, `ProjectSettings/`, `shaiya-mobile/`, `.gitignore` and `CHANGELOG.md` are all absent at the root — existence check on each path → `ABSENT`
- Graphify holds no client code to build on: all 205 nodes come from server-side Lua (81), AI `.H` headers (54), JSON (48) and kit `.mjs` (15); zero `.cs`, `.unity`, `.prefab` or `.asmdef` nodes — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json)
- The repository root today is a **server + legacy desktop client** tree: `Server Files/`, `Shaiya Core Client/`, `Database/`, `Tools/`, `tools/` — root listing
- The legacy desktop client's keybinding block (`KEY0`–`KEY19` plus `ADD_KEY0`–`ADD_KEY9`, 30 bound actions) is the authoritative action set the mobile action wheel must select its 4–6 slots from — [Shaiya Core Client/CONFIG.INI:68-98](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L68-L98)
- The legacy client's resolution-keyed HUD blocks (`[INTERFACE_1920X1200]`, `[INTERFACE_1360X768]`) enumerate every desktop HUD element with per-resolution absolute pixel anchors — quickslot, revolver slot, minimap, status/party bars, chat, buff bar — the clutter the mobile layout replaces — [Shaiya Core Client/CONFIG.INI:116-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L116-L168)
- Legacy client runs windowed `1360×768` with mouse-driven input (`USE_MOUSE=TRUE`), confirming no touch input exists anywhere to port — [Shaiya Core Client/CONFIG.INI:2-7](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L2-L7), [Shaiya Core Client/CONFIG.INI:48](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L48)
- T00001 (Game Data Extraction) is **specified but not implemented** — 0/5 tasks, and none of its deliverables (`Assets/Scripts/Data/`, `Assets/StreamingAssets/gamedefs.db`, `tools/data-extractor/`) exist on disk — [.agents/specs/shaiya-mobile/T00001/task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31)
- T00001 claims paths under the same `Assets/` tree this ticket creates, so the two tickets share a project root and T00002 must not write into T00001's `Assets/Scripts/Data/` subtree — [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22)
- The ROADMAP scopes T00002 to four deliverables — Mobile Input Manager, Joystick Component, Combat Wheel, 60 FPS target — and pushes card modals/HUD to T00003 and the orbit camera and target lock to T00006 — [.agents/specs/shaiya-mobile/ROADMAP.md:26](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L26)

## 4. Rules That Apply

- `conditional/mobile-game.md` §1 (project layout), §2.A (touch-first controls), §2.B (safe area and canvas scaling), §2.D (60 FPS, zero-allocation loops, pooling, URP), §2.E (`.asmdef` modules, `.meta` files, gitignore) — the governing rule for this ticket.
- `conditional/ui-design.md` — the router row for `Assets/UI/**` and `Assets/Prefabs/UI/**`; its written sections cover the Vue/React web design system only, so the mobile visual standards come from `mobile-game.md` §2.B.
- `conditional/code-quality.md` — C# naming, smallest diff, XML docstrings.
- `conditional/testing.md` "Every Code Change Ships With a Test (MANDATORY)" — binding on `/webkit-implement`; its concrete tables are PHPUnit and web-frontend only.
- `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` — `bundleVersion` / `Android:bundleVersionCode` bump at the end of the implement run.
- `core/git-workflow.md` — branch `T00002` before the first edit (see Risks).

## 5. Risks

- **No git repository.** `git rev-parse --is-inside-work-tree` returns `fatal: not a git repository`, so the Mandatory Branch Gate cannot create branch `T00002` and the `.meta` / gitignore tracking discipline is unenforceable until a repo exists — `git rev-parse --is-inside-work-tree`
- **Unity project root is undecided.** `.agents/config/shaiya-mobile.yml` names repo `shaiya-mobile` while T00001 already wrote bare `Assets/…` paths; choosing the wrong one invalidates every path in T00001's map and both versioning targets — [.agents/config/shaiya-mobile.yml:8](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L8) vs [.agents/specs/shaiya-mobile/T00001/touched-files.md:17](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L17)
- **Project assets are not reviewable as ordinary diffs.** Unity serialises `ProjectSettings/*.asset`, `.unity` scenes and `.prefab` files as YAML with GUID references, and a hand-edited `.meta` GUID collision is unrecoverable — [.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)
- **No recorded Unity test convention.** `testing.md` defines PHPUnit and web-frontend tables only and names no Unity Test Framework layout, EditMode/PlayMode split, or run command, so the implement run has no sanctioned way to prove the joystick and wheel work — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)
- **Scaffolding sets the compilation context T00001 will land in.** The root `.asmdef` set and `Packages/manifest.json` decide which assemblies `Assets/Scripts/Data/` compiles into; an assembly definition that excludes that folder breaks T00001 before it is written — [.agents/specs/shaiya-mobile/T00001/touched-files.md:20-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L20-L22)
- **Unity editor availability is unverified.** No Unity installation, Hub, or editor version marker was found in this repository, and a URP project cannot be produced by writing text files alone — root listing shows only `SQL2022-SSEI-Expr.exe` and `SSMS-Setup-ENU.exe`

## 6. Open Questions

- Does the Unity project live at the repository root (`Assets/`, matching T00001's existing paths) or in a `shaiya-mobile/` subfolder (matching `shaiya-mobile.yml`'s `repo:` field and `mobile-game.md` §1's first option)?
- Which Unity version and which input backend: Unity 6 or 2022 LTS, and the Input System package or the legacy `Input` class — `mobile-game.md` §1 allows either editor and names neither package.
- Which 4–6 of the legacy client's 30 bound actions ([Shaiya Core Client/CONFIG.INI:69-98](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L69-L98)) occupy the action wheel slots, and is the wheel fixed or player-configurable?
- Is a git repository initialised as part of this ticket, or before it? Without one the branch gate, `.meta` tracking and the gitignore rule cannot be satisfied.
- Does the scaffold include a placeholder player capsule and camera so the joystick visibly moves something, or does T00002 stop at emitting input events with no locomotion (the ROADMAP assigns locomotion and the orbit camera to T00006)?
- Is a Unity editor installed and licensed on this machine, and which test runner should `/webkit-implement` use to prove the input layer?

<!-- Run history -->
