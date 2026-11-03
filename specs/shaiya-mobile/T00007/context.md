# Ticket Context — Character Creation & Customization System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Feature | Character Creation & Customization System |
| Request | Do T00007 before T00006, so the flow goes by steps: after T00005 and login, the player must be able to create a character first; T00006 (combat/world) follows T00007. |
| Context Run | v1 — 2026-11-01 — initial |
| Graphify | used — graph built 2026-11-01 (`graphify-out/graph.json`, 0.9.91) · commands: `explain` ×2, `affected` ×1, plus targeted `grep`/`sed` for scenes, opcode strings and staged asset names (graph blind spots) |

> **Ticket re-purposing.** This folder's `investigation.md` (animation rest-pose, parked) is stale and **not** the subject of this ticket — the user set it aside. It is left in place untouched; removing or rewriting a report is not this skill's authority. The ROADMAP labels T00007 "Character Texturing & Equipment Appearance" and T00006 "Character Creation"; the folders say otherwise (§5 R-05).

---

## 1. Purpose (as requested)

After login and server select, the client currently reaches a dead end when the account has no characters: it shows "No characters exist on this server. Please return to select another server." The user wants the missing step filled in so the milestones run in playable order — log in (T00005, done), **create a character (this ticket)**, then enter the world and fight (T00006). The ticket covers the creation flow itself: faction, race, class, gender and appearance choices, a 3D preview of the character being built, name entry and validation, and the create/delete round trip with the server.

## 2. Project Facts That Matter

- Project is **shaiya-mobile**, Unity 6000.6.7f1 / C#, URP mobile client — `.agents/rules/core/project-gate.md` §1; `ProjectSettings/ProjectSettings.asset:152` (`bundleVersion: 0.6.0`).
- The server is **authoritative**; the client never reads the database directly and only presents what packets carry — `conditional/mobile-game.md` §2.C, as applied by T00005 (`T00005/summary.md:19`).
- The wire format is **data, not code**: framing widths in `NetworkConfig.Framing`, opcode values in `Assets/Resources/Network/opcodes.json` — T00005 D-09 (`T00005/summary.md:81`).
- Every opcode value currently in `opcodes.json` is **provisional**, pending a live packet capture — `T00005/summary.md:126`.
- UI is built in C# at runtime through the `ScreenUi` static builder set, not from scene-authored prefabs — `Assets/Scripts/UI/Screens/ScreenUi.cs:22-546`.
- Screens are separate scenes loaded by name through `NetworkSessionManager` — `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:40,49`.
- Nullable reference types are on and the code uses `?`/`!` annotations throughout — e.g. `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:21-32`.

## 3. Key Findings

- **Entry point:** `Assets/Scenes/CharacterSelect.unity` · `CharacterSelectScreen` — `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:17`.
- The flow today is login → `ShowServers` → `SelectServerAsync` → `RequestCharacterListAsync` → `ShowCharacters` — `CharacterSelectScreen.cs:98,131,173`.
- **The gap:** the zero-character branch builds an "EmptyCard" whose only action is "Back to Servers" — there is no create path anywhere in the client — `CharacterSelectScreen.cs:183-196`.
- **No create/delete opcode exists.** `OpcodeNames` declares 13 names, none for character create or delete — `Assets/Scripts/Network/OpcodeTable.cs:9-30`; the data file carries the same 13 — `Assets/Resources/Network/opcodes.json`.
- **No create/delete packet struct exists**, and `PacketSerializer.RegisteredTypes` lists 12 types with no creation type — `Assets/Scripts/Network/PacketSerializer.cs:164-170`.
- `CharacterListEntry` carries only `Id`, `Name`, `Level` — no race, class, gender or appearance fields, so a created character cannot yet be rendered or described from the list — `Assets/Scripts/Network/PacketSerializer.cs:15-19`.
- `GameClient` exposes `RequestCharacterListAsync` and `EnterCharacterAsync` and nothing else character-shaped; its `SendAndWait` helper is the pattern a create call would follow — `Assets/Scripts/Network/GameClient.cs:129,141`.
- **The in-process demo server** that makes the flow playable without a live server answers 4 request opcodes and returns 3 canned characters; it would need a create branch or the new flow is untestable in Play Mode — `NetworkSessionManager.cs:193,245-298` (character list at `:275-283`).
- **Art exists for 4 races, one body variant each**: `Human`, `Elf`, `Vail`, `Deatheye` prefabs built from prefixes `humf`, `elmm`, `vimm`, `demf` — `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:125-131`, `Assets/Art/Generated/Prefabs/*.prefab`.
- **The source art has 4 variants per race, not 1**: Human staging holds `humf`, `humm`, `huwf`, `huwm` — and per variant **7 faces and 8 hairs** (`humf_face001..007`, `humf_hair001..008`) — `shaiya-mobile/tools/asset-extractor/staging/Character/Human/3DC/`. Elf (`elmm`, `elmr`, `elwm`, `elwr`), Vile (`vimm`, `vimr`, `viwm`, `viwr`) and DeathEater (`demf`, `demr`, `dewf`) follow the same shape. The pipeline converts one variant per race, so gender and appearance choices have no built art behind them yet.
- **No race, class or faction definitions exist client-side.** `GameDatabase` caches items, mobs, skills and products only — `Assets/Scripts/Data/GameDatabase.cs:19-23`.
- `ScreenUi` already provides the card, pill-button, pill-input and text builders a creation screen needs — `ScreenUi.cs:227` (`CreateFrostedCard`), `:347` (`CreatePillInputAt`), `:398`/`:451` (buttons), `:523` (`CreateServerPill`).
- `NetworkSessionManager` names only the Login scene as a constant; a third scene would extend that pattern — `NetworkSessionManager.cs:40`.

## 4. Rules That Apply

- `conditional/mobile-game.md` — Unity/C# conventions, server authority, frame and allocation budgets
- `conditional/ui-design.md` — mobile ergonomics, 48dp touch targets, safe area
- `conditional/testing.md` — EditMode/PlayMode coverage; every change ships with a test
- `conditional/code-quality.md` — style, naming, nullable annotations, smallest diff
- `core/security-baseline.md` — validate the character name on the server, never trust client-side validation alone
- `conditional/database.md` — only if the ticket extends `gamedefs.db` with race/class definitions
- `conditional/versioning.md` — minor bump + CHANGELOG entry at the end of implementation

## 5. Risks

- **R-01 — The create/delete wire contract is unknown.** No opcode, no packet struct, no server source: `ps_dbAgent.exe` is a binary and `Database/backup.sql.txt` is 493 bytes with no schema. Inventing values repeats what T00005 explicitly refused to do (`T00005/summary.md:73`). The spec must gate the concrete values behind an open question and build against the fake server, as T00005 did.
- **R-02 — Gender and appearance choices have no art.** Offering male/female, 7 faces and 8 hairs requires the T00004 pipeline to build the other variants; today it builds one per race (`CharacterPrefabBuilder.cs:125-131`). Either the pipeline work comes into this ticket's scope or the preview is limited to the four existing bodies.
- **R-03 — The 3D preview inherits T00004's open animation defect.** The parked investigation in this folder records that sparsely-animated clips hold bones in a pose they were not authored against, and that the test suite is blind to it. A creation screen is the most scrutinised view of a character model in the game.
- **R-04 — The existing empty-state test asserts the dead end.** `EmptyCharacterList_ShowsNoCharacters()` pins the current behaviour and will need to change with it — `Assets/Tests/PlayMode/Network/LoginFlowTests.cs:119`.
- **R-05 — ROADMAP and ticket folders disagree.** `ROADMAP.md` assigns T00006 to Character Creation and T00008 to Combat, while `T00006/spec.md:8` is the Combat/World/Entity spec. Left unreconciled, a later reader will pick the wrong ticket. Correcting the roadmap is the user's call, not this skill's.
- **R-06 — Scope boundary with T00006.** `T00006/spec.md` opens its slice at "a player logs in, enters the starter map"; this ticket must stop at a created character entering the world, not reach into locomotion or combat.

## 6. Open Questions

- **Q-01** — What are the real opcode values and payload layouts for character create and delete? The ROADMAP cites `0x0102`/`0x0103`, but the client's captured-shaped values follow a different family (`LoginRequest = 513 = 0x0201`), so the roadmap figures are unverified. A packet capture or the `ps_dbAgent` protocol is needed.
- **Q-02** — Which fields does the create packet carry, and in what order and width (faction, race, class, gender, face, hair, height, name)? Nothing in the repo records this.
- **Q-03** — What are the valid faction/race/class combinations for this server build, and where do they come from — a new `gamedefs.db` table, a JSON resource, or hard-coded constants? `GameDatabase` has no such table today (`GameDatabase.cs:19-23`).
- **Q-04** — What does the `<race><m|w><m|f|r>` staging prefix actually encode? Human uses `m`/`f` in the last position, Elf and Vile use `m`/`r`, DeathEater uses `f`/`r` — so it is not a plain gender flag, and the race/gender → mesh mapping cannot be stated as fact yet.
- **Q-05** — Is building the remaining body variants (gender, faces, hairs) in scope for this ticket, or does the preview ship with the four existing prefabs and a follow-up extends it? This is the single largest scope lever (R-02).
- **Q-06** — Does character creation run in the `CharacterSelect` scene as another panel, or in its own scene registered alongside `LoginSceneName` (`NetworkSessionManager.cs:40`)?
- **Q-07** — What are the server's name rules (length, allowed characters, uniqueness, profanity) and which error codes does it return? Client-side checks are presentation only; the server decides (`core/security-baseline.md`).
- **Q-08** — Is character **delete** in scope for this ticket, or creation only? The ROADMAP pairs them; the user's request names only creation.
- **Q-09** — How many character slots does an account get, and does the UI need to enforce or display it?

<!-- Run history -->
