# Ticket Context — 3D Asset Pipeline & Character Visuals

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Feature | 3D Asset Pipeline & Character Visuals |
| Request | /webkit-context T00004 — map the remaining ROADMAP milestone, one ticket per number |
| Context Run | v1.0 — 2026-10-25 — initial |
| Graphify | used — no match: the graph holds 0 `.cs`, `.3dc`, `.ani` or asset-pipeline nodes (only server Lua, AI `.H`, JSON, `.mjs`) · commands: `explain "VirtualJoystick" --all` ×1 (no node), graph composition scan ×1 |

---

## 1. Purpose (as requested)

Build the pipeline that turns Shaiya's proprietary client art into Unity content: extract `.3DC` meshes, `.ANI` animations and textures out of the packed client archive, convert them into formats Unity imports, and assemble them into mobile-ready character prefabs for the four playable races (Human, Elf, Vail, Deatheye) using URP mobile lit shaders. Nothing in the repository currently reads Shaiya's binary art formats, and all of the artwork sits inside a single 3.37 GB packed archive, so this ticket is as much about extraction tooling as about the Unity-side prefabs.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile); specs live in `.agents/specs/shaiya-mobile/` — [.agents/rules/core/project-gate.md:13](file:///C:/ShaiyaServer/.agents/rules/core/project-gate.md#L13)
- Art belongs in `Assets/Art/` split into `Textures/`, `Models/`, `Animations/`, `Audio/`, delivered as low-draw-call prefabs — [.agents/rules/conditional/mobile-game.md:18](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L18)
- Render pipeline is URP with Mobile/Lit or Simple Lit shaders; texture compression is **ASTC** (Android 8.0+ / iOS) with ETC2 fallback — [.agents/rules/conditional/mobile-game.md:59-63](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L59-L63)
- GPU Instancing is required on repetitive environment props and character accessories — [.agents/rules/conditional/mobile-game.md:62](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L62)
- Runtime instantiation is banned for pooled entities; mob and effect prefabs are served through `ObjectPool<T>` — [.agents/rules/conditional/mobile-game.md:56-58](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L56-L58)
- Every asset ships its `.meta` file, and `.meta` GUIDs are never hand-edited except to resolve duplicates — [.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)
- Versioning watches `Assets/`, `Packages/` and `ProjectSettings/`, and warns that Unity version bumps need a clean build with `.meta` files matching moved assets — [.agents/config/shaiya-mobile.yml:10-28](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L10-L28)

## 3. Key Findings

- **Entry point:** none exists — there is no Unity project, no `Assets/Art/` tree and no asset-conversion tooling in this repository; every target path checked → `ABSENT`
- **All client art is packed in one archive pair:** `data.saf` is **3,373,395,178 bytes (3.37 GB)** of payload and `data.sah` is 1,202,576 bytes of index — `ls -la "Shaiya Core Client/data.sa*"`
- `data.sah` begins with the ASCII magic `SAH\0` (`5341 4800`), confirming the standard Shaiya SAH index format rather than a custom container — `xxd` of the first 64 bytes of `Shaiya Core Client/data.sah`
- **No loose art exists to convert:** a search for `*.3dc`, `*.ani`, `*.dds` and `*.3dp` four levels deep returned nothing, so extraction from the archive is a hard prerequisite, not an optimisation — `find . -maxdepth 4 -iname '*.3dc' -o -iname '*.ani' -o -iname '*.dds' -o -iname '*.3dp'` → no match
- A stale index copy exists alongside the live one (`data.sah.bak`, same 1,202,576 bytes, dated 2025-07-20 against the live file's 2025-10-25), so the archive has been repacked since — `ls -la "Shaiya Core Client/data.sa*"`
- **Three GUI-only extraction tools ship with the repo:** `SahEditor v2.22.exe` (17 MB), `Shaiya File Converter V2.exe` (147 MB) and `shStudio 8.exe` (2 MB) — [Tools/](file:///C:/ShaiyaServer/Tools/)
- **The four playable races are confirmed in server data** as `HU`, `EL`, `BA`, `DE` start positions — Human, Elf, Vail and Deatheye, matching the ROADMAP's four prefab families — [Server Files/PSM_Client/Bin/Data/Map.ini:30-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L30-L33)
- The link from game data to artwork is already specified: `ItemDef` carries a `Model` field and `MobDef` carries a `Model` field, both extracted by T00001 — [.agents/specs/shaiya-mobile/T00001/spec.md:43-44](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43-L44)
- The world this art populates is large: `MapCount = 82`, matching 82 `.svmap` files on disk — [Server Files/PSM_Client/Bin/Data/Map.ini:29](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29)
- The ROADMAP names a "Parsec Asset Converter Bridge" as a deliverable, a term that appears nowhere else in the repository — [.agents/specs/shaiya-mobile/ROADMAP.md:28](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L28)

## 4. Rules That Apply

- `conditional/mobile-game.md` §1 (`Assets/Art/` layout), §2.D (URP mobile shaders, ASTC compression, GPU instancing, pooling), §2.E (`.meta` integrity, gitignore) — the governing rule.
- `conditional/code-quality.md` — C# conventions for the converter tool.
- `conditional/performance.md` — draw-call and memory budgets for character prefabs.
- `conditional/testing.md` "Every Code Change Ships With a Test (MANDATORY)".
- `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` — note its `.meta`-matching warning applies directly to this ticket.
- `core/git-workflow.md` — branch `T00004` before the first edit (see Risks).

## 5. Risks

- **The conversion tools are interactive GUI executables.** `SahEditor v2.22.exe`, `Shaiya File Converter V2.exe` and `shStudio 8.exe` are Windows GUI binaries with no documented CLI in this repository, so an automated, repeatable pipeline cannot be assumed — a manual extraction step may be unavoidable — [Tools/](file:///C:/ShaiyaServer/Tools/)
- **The `.3DC` and `.ANI` binary layouts are undocumented here.** No parser, header description, or format note exists in the repository; writing a converter means reverse-engineering, and getting a vertex or bone layout wrong produces silently malformed meshes — `find . -maxdepth 4 -iname '*.3dc'` → no match
- **Repository size and licensing.** Importing even a fraction of a 3.37 GB art archive into `Assets/` will dominate the repository; the artwork is Nexon/Sonov Shaiya client content, and no licence or redistribution note was found on disk — `ls -la "Shaiya Core Client/data.saf"`
- **Converted art is unreviewable.** Meshes, animation clips, materials and prefabs are binary or GUID-referencing YAML, so a code review cannot verify them; only in-editor inspection or an automated budget check can — [.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)
- **Mobile budgets are unstated.** No triangle, bone, texture-resolution, material or draw-call budget is recorded anywhere in the rules or config, yet "low draw-call" is a stated requirement — [.agents/rules/conditional/mobile-game.md:18](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L18)
- **Blocked on T00002.** URP mobile shaders need the render pipeline asset and project settings the scaffold creates, and T00002 is not yet specified — [.agents/specs/shaiya-mobile/T00002/touched-files.md:24-25](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L24-L25)
- **No git repository.** `git rev-parse --is-inside-work-tree` returns `fatal: not a git repository`, so the branch gate cannot run and large binary assets would land untracked and unreviewable — `git rev-parse --is-inside-work-tree`
- **The archive index has already drifted once** (`data.sah.bak` predates `data.sah`), so any extraction manifest must record which archive revision it came from or re-runs will silently diverge — `ls -la "Shaiya Core Client/data.sa*"`

## 6. Open Questions

- What is the "Parsec Asset Converter Bridge" the ROADMAP names? No tool, script or reference by that name exists in the repository — is it an existing third-party tool, or a component to be written in this ticket?
- Do `SahEditor v2.22.exe` or `Shaiya File Converter V2.exe` expose a command line, or must extraction be driven by hand through their GUIs?
- Are the `.3DC` / `.ANI` binary format specifications available from an external source, or must this ticket reverse-engineer them?
- Which subset ships in this ticket: the ROADMAP names four character races, but the archive also holds mobs, items, effects, terrain and UI icons for 82 maps. Where is the boundary?
- Do extracted art assets get committed into `Assets/Art/`, or kept outside the repository and delivered through Addressables or an asset bundle server? A 3.37 GB source archive makes this decisive.
- What are the per-character mobile budgets — triangles, bones, texture resolution, material count, draw calls?
- Who owns UI icon extraction from the same archive? T00003 needs `ItemDef.Icon` artwork and no ticket currently claims it.
- Is there a licence permitting redistribution of this client artwork in a new mobile client, and does that change where the assets may be stored?

<!-- Run history -->
