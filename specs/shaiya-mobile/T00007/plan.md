# Implementation Plan — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00007 |
| Feature Name | Character Creation & Deletion |
| Specification | `.agents/specs/shaiya-mobile/T00007/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-11-01 |
| Plan Status | In Progress — 15/16 tasks complete; TASK-15 automated suites green (205/205 EditMode, 110/110 PlayMode), awaiting interactive Editor Play Mode visual walk (MT-01, MT-02); spec §15 holds Q-01…Q-05 (non-blocking per D-02) |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — Unity project root is `shaiya-mobile/`; resolved by `Assets/`, `ProjectSettings/` per `core/project-gate.md` §1 |
| Backend | N/A for authoring — `ps_login.exe`, `ps_game.exe` and the `sdev` DLLs are existing binaries this ticket does not modify. The "backend" phase here is the client's network layer |
| Frontend | Unity 6000.6.7f1, C#, URP; screens under `Assets/Scripts/UI/Screens/`, `.cs`; nullable reference types enabled |
| HTTP client | N/A — framed TCP, `NetworkConfig.Framing`, not HTTP |
| State | Screen-local fields on `CharacterCreateScreen`; the character list is server state fetched by `GameClient.RequestCharacterListAsync` (spec D-08). No store |
| Database conventions | N/A — the client opens no database connection (`conditional/mobile-game.md` §2.C) |
| Design system | `Assets/Scripts/UI/Screens/ScreenUi.cs` — runtime builders, not authored prefabs |
| Reference implementation | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (screen shape, `_busy` guard, async handler) with `Assets/Scripts/Network/GameClient.cs:129-160` (request/response pattern) |
| Checks | Unity Editor console: 0 errors, 0 new warnings from project scripts. `node .agents/scripts/check-changed.mjs` does not apply — no JS bundle in this project |
| Tests | Unity Test Framework — `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`. Runner exists; no setup task needed. Integration fixture: `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs`) via `NetFixture` (`Assets/Tests/PlayMode/Network/NetFixture.cs:13`) |
| Versioning | `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` (mode `auto`): `ProjectSettings/ProjectSettings.asset` `bundleVersion` 0.6.0 → 0.7.0, `Android:bundleVersionCode` +1, `CHANGELOG.md` entry |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Character creation screen | `ls Assets/Scripts/UI/Screens/` → `LoginScreen`, `CharacterSelectScreen`, `NetworkSessionManager`, `ScreenUi` (context.md v1) | NONE | **CREATE** `CharacterCreateScreen.cs` — no creation screen exists |
| 3D preview of a character | `grep -rn "RenderTexture\|preview" Assets/Scripts/UI/` → no match (context.md v1) | NONE | **CREATE** `CharacterPreviewStage.cs` — `CharacterSelectScreen` draws 2D portrait frames only (`:236-245`) |
| Race / class / faction definitions | `grep -rn "enum Race\|enum Faction\|enum ClassType" Assets/Scripts Assets/Editor` → no match; `sqlite3 gamedefs.db .tables` → `item_defs, mob_defs, product_defs, skill_defs` | NONE | **CREATE** `CharacterOptionsTable.cs` + `character-options.json` — no race or class source exists (spec D-04) |
| Resource-loaded data table pattern | `Assets/Scripts/Network/OpcodeTable.cs:45-51` | `OpcodeTable.LoadFromResources()` | **REUSE** as the shape `CharacterOptionsTable` copies |
| UI widget builders | `grep -n "public static" Assets/Scripts/UI/Screens/ScreenUi.cs` | `CreateFrostedCard:227`, `CreatePillInputAt:347`, `CreatePillButton:398`, `CreateShaiyaButton:451`, `CreateTextAt:303`, `EnsureRoot:22` | **REUSE** — the whole screen vocabulary |
| Screen shape and busy guard | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:70,122,131,242` | `EnsureCanvas`, `SetRowsInteractable`, `_busy`, `ClearRows` | **REUSE** the pattern in the new screen |
| Create / delete opcodes | `cat Assets/Scripts/Network/OpcodeTable.cs` → 13 names, none for create/delete | NONE | **EXTEND** `OpcodeNames` + `opcodes.json` (spec D-10) |
| Create / delete packet types | `grep -n "RegisteredTypes" Assets/Scripts/Network/PacketSerializer.cs:164-170` → 12 types | NONE | **EXTEND** `PacketSerializer` |
| Request/response client method | `grep -n "public .*(" Assets/Scripts/Network/GameClient.cs` → `RequestCharacterListAsync:129`, `EnterCharacterAsync:141` | `SendAndWait` pattern | **EXTEND** `GameClient` with two methods on the same pattern |
| Fixed-width string encoding | `grep -n "Width" Assets/Scripts/Network/PacketSerializer.cs:157-161` | `NameWidth = 32` | **REUSE** — no new width constant |
| Test fake server | `grep -rn "FakeShaiyaServer" Assets/Tests/` → `Assets/Tests/Shared/FakeShaiyaServer.cs:191-211` | 4 opcode branches | **EXTEND** with create/delete branches |
| Editor demo server | `grep -n "OpcodeNames\." Assets/Scripts/UI/Screens/NetworkSessionManager.cs:245-298` | 4 branches, 3 canned characters | **EXTEND** with create/delete branches |
| Race prefabs | `ls Assets/Art/Generated/Prefabs/` | `Human`, `Elf`, `Vail`, `Deatheye` | **REUSE** — built by T00004 (`CharacterPrefabBuilder.cs:125-131`) |
| PlayMode network test base | `Assets/Tests/PlayMode/Network/NetFixture.cs:13-42` | `NetFixture` | **REUSE** as the base for the new flow tests |
| Scene loading seam | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:40,49,117` | `LoginSceneName`, `LoadScene` | **EXTEND** with two scene-name constants (spec D-05) |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Assets/Resources/Network/opcodes.json` | Modify | TASK-01 | FR-07 |
| 2 | `Assets/Scripts/Network/OpcodeTable.cs` | Modify | TASK-01 | FR-07 |
| 3 | `Assets/Resources/Game/character-options.json` **(new)** | Create | TASK-02 | FR-02 |
| 4 | `Assets/Scripts/Data/CharacterOptionsTable.cs` **(new)** | Create | TASK-03 | FR-02 |
| 5 | `Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-04 | FR-07 |
| 6 | `Assets/Scripts/Network/GameClient.cs` | Modify | TASK-05 | FR-04, FR-05 |
| 7 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-06 | FR-08 |
| 8 | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-07 | FR-08, D-05 |
| 9 | `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` **(new)** | Create | TASK-08 | FR-03 |
| 10 | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` **(new)** | Create | TASK-09, TASK-10 | FR-02, FR-03, FR-04, FR-06 |
| 11 | `Assets/Scenes/CharacterCreate.unity` **(new)** | Create | TASK-11 | FR-03, D-05 |
| 12 | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-12, TASK-13 | FR-01, FR-05 |
| 13 | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | Modify | TASK-12 | FR-01 |
| 14 | `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` | Modify | TASK-01, TASK-11 | FR-07 |
| 15 | `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` **(new)** | Create | TASK-04 | FR-07 |
| 16 | `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` **(new)** | Create | TASK-03 | FR-02 |
| 17 | `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` **(new)** | Create | TASK-10 | FR-06 |
| 18 | `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` **(new)** | Create | TASK-14 | FR-04, FR-05, FR-08 |
| 19 | `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs` **(new)** | Create | TASK-08 | FR-03, NFR-02, NFR-03 |
| 20 | `ProjectSettings/ProjectSettings.asset` | Modify | TASK-16 | — |
| 21 | `CHANGELOG.md` | Modify | TASK-16 | — |

---

## 4. Phase 1 — Preparation

- **Goal:** The data the rest of the ticket reads — opcode names and values, and the character option set — exists and loads.
- **Exit check:** EditMode suite green, including the extended `OpcodeTableTests` and the new `CharacterOptionsTableTests`.

- [x] **TASK-01 — Register the four new opcodes as data**
  - **Files:** `Assets/Scripts/Network/OpcodeTable.cs` (Modify), `Assets/Resources/Network/opcodes.json` (Modify), `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify)
  - **Change:** Add `CreateCharacterRequest`, `CreateCharacterResponse`, `DeleteCharacterRequest`, `DeleteCharacterResponse` as `const string` on `OpcodeNames` and to `OpcodeNames.All`. Add the matching entries to `opcodes.json` with the provisional values 775, 776, 777, 778 (spec §8 Opcodes, D-10), each carrying `"provisional": true`. Extend the `Entry` model with a `provisional` bool so the flag parses rather than being silently dropped. Both files change in the same task: a name in `All` with no value throws at load (spec §14).
  - **Test:** `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` — all 17 names resolve; removing each new name in turn throws `InvalidOperationException` naming it
  - **Covers:** FR-07, AC-16, SC-06
  - **Depends on:** None
  - **Done when:** `OpcodeTable.LoadFromResources()` returns a table with 17 names and the EditMode opcode tests pass

- [x] **TASK-02 — Add the character options resource**
  - **Files:** `Assets/Resources/Game/character-options.json` (Create)
  - **Change:** Write the file exactly as spec §8 Data defines it: 2 factions, 4 races mapped to the built prefab names `Human`, `Elf`, `Vail`, `Deatheye`, 4 classes, and the top-level `"provisional": true` flag. Values are provisional pending Q-03.
  - **Test:** None — data file with no behavior of its own; TASK-03's loader tests assert against it
  - **Covers:** FR-02
  - **Depends on:** None
  - **Done when:** The file exists at that path with a `.meta` file and parses as JSON

- [x] **TASK-03 — Load and validate the character options**
  - **Files:** `Assets/Scripts/Data/CharacterOptionsTable.cs` (Create), `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` (Create)
  - **Change:** `CharacterOptionsTable` with `LoadFromResources()` mirroring `OpcodeTable.LoadFromResources()` (`OpcodeTable.cs:45-51`): `Resources.Load<TextAsset>("Game/character-options")`, missing asset throws `InvalidOperationException("Missing Resources/Game/character-options.json")`. `Parse(string json)` validates that every race id referenced by a faction exists, every class id referenced by a race exists, and every `prefab` name is one of the four built prefabs — each failure throwing with the offending id named. Expose `RacesOf(byte factionId)` and `ClassesOf(byte raceId)`. `[Serializable]` models with `JsonUtility`, matching `OpcodeTable`'s approach; no LINQ (AOT, T00005 D-08).
  - **Test:** `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` — the shipped file parses to 2/4/4; `RacesOf` and `ClassesOf` return exactly the mapped ids; a dangling race id, a dangling class id, and an unknown prefab name each throw with that id in the message; a missing resource throws the exact message
  - **Covers:** FR-02, AC-03, AC-04, AC-22, AC-25
  - **Depends on:** TASK-02
  - **Done when:** The new EditMode test file passes with every case green

---

## 5. Phase 2 — Network Layer

- **Goal:** The create and delete round trips exist, serialise correctly, and are answered by both fake servers.
- **Exit check:** EditMode packet tests green; a PlayMode create against `FakeShaiyaServer` returns `Ok` and appears in the next character list.

- [x] **TASK-04 — Create and delete packet structs**
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs` (Modify), `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` (Create)
  - **Change:** Add `CreateCharacterResultCode` and `DeleteCharacterResultCode` enums beside `LoginResultCode` (`:6-7`) with the values in spec §8. Add `CreateCharacterRequestPacket`, `CreateCharacterResponsePacket`, `DeleteCharacterRequestPacket`, `DeleteCharacterResponsePacket` as `readonly struct`s with the exact field order and widths of spec §8, reusing `NameWidth = 32` (`:160`). Add hand-written `Write` and `TryRead` overloads for each — no reflection, no LINQ (T00005 D-08). Append the four type names to `RegisteredTypes` (`:164-170`).
  - **Test:** `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` — round trip each struct with boundary values; a 36-byte create request frame; a name at exactly 32 bytes and one over it; a truncated response returns `false` without throwing; an undefined result byte (99) parses without throwing
  - **Covers:** FR-07, NFR-01, AC-17, AC-18, AC-24
  - **Depends on:** TASK-01
  - **Done when:** The new EditMode test file passes and `RegisteredTypes` has 16 entries

- [x] **TASK-05 — `GameClient` create and delete methods**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Modify)
  - **Change:** Add `CreateCharacterResult` and `DeleteCharacterResult` enums beside `EnterResult` (`:11`), each mapping the wire result codes plus `Unreachable`. Add `CreateCharacterAsync(byte slot, byte faction, byte race, byte charClass, string name)` and `DeleteCharacterAsync(uint characterId)`, both built on the existing `SendAndWait` as `RequestCharacterListAsync` does (`:129-138`). Neither mutates `_lastList` or any local character state (spec D-08); an undefined result code maps to a generic failure (EC-06).
  - **Test:** Covered by TASK-14's PlayMode flow tests against `FakeShaiyaServer` — the methods have no behavior observable without a server
  - **Covers:** FR-04, FR-05, AC-07, AC-12, AC-24
  - **Depends on:** TASK-04
  - **Done when:** Both methods compile, send exactly one frame per call, and TASK-06's fake server answers them in a PlayMode smoke run

- [x] **TASK-06 — `FakeShaiyaServer` create and delete branches**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Modify)
  - **Change:** Add `CreateCharacterRequest` and `DeleteCharacterRequest` branches beside the existing four (`:191-211`). Hold a per-connection mutable character list so a create is visible to the next `CharacterListRequest` (spec A-02) and a delete removes the entry. Expose settable next-result fields so a test can force `NameTaken`, `SlotFull`, `InvalidCombination`, `NotFound` and `Locked`.
  - **Test:** Exercised by TASK-14; this is test infrastructure with no production behavior
  - **Covers:** FR-08, AC-19
  - **Depends on:** TASK-04
  - **Done when:** A PlayMode test can create a character and see it in the following character list

- [x] **TASK-07 — `EmbeddedDemoServer` branches and the creation scene name**
  - **Files:** `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` (Modify)
  - **Change:** Add the same two branches to `EmbeddedDemoServer` (`:245-298`), mutating its canned list instead of returning the fixed three (`:275-283`). Add `public const string CharacterCreateSceneName = "CharacterCreate"` and `CharacterSelectSceneName = "CharacterSelect"` beside `LoginSceneName` (`:40`), used through the existing `LoadScene` seam (`:49`) so tests observe navigation without loading a scene.
  - **Test:** Covered by TASK-14 (demo path) and TASK-12 (navigation through the seam)
  - **Covers:** FR-08, AC-20, D-05
  - **Depends on:** TASK-04
  - **Done when:** In Editor Play Mode a created character persists in the demo list across a return to the select screen

---

## 6. Phase 3 — Screens

- **Goal:** The player can reach creation, make a valid selection against a live 3D preview, name the character, create it, and delete one.
- **Exit check:** EditMode UI tests and PlayMode flow tests green; MT-01 walked in the Editor.

- [x] **TASK-08 — Character preview stage**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` (Create), `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs` (Create)
  - **Change:** `CharacterPreviewStage` MonoBehaviour with `ShowRace(string prefabName)`: loads the prefab from `Assets/Art/Generated/Prefabs/`, destroys the previous instance before instantiating the next so at most one exists, and positions it in front of the stage camera (spec D-06). Idle or static pose only — no clip scrubbing (spec §14 pitfall). No per-frame allocation once loaded.
  - **Test:** `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs` — after 20 `ShowRace` switches exactly 1 instance is live and none leaked; the instantiated object's name matches the requested prefab; 0 B GC alloc over 300 idle frames
  - **Covers:** FR-03, NFR-02, NFR-03, AC-05, AC-06, AC-21
  - **Depends on:** TASK-03
  - **Done when:** The new PlayMode test file passes

- [x] **TASK-09 — Creation screen layout and option state machine**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` (Create)
  - **Change:** `CharacterCreateScreen` following `CharacterSelectScreen`'s shape (`:70,122,131,242`): `EnsureCanvas`, `ClearRows`, `_busy` with `SetRowsInteractable`. Build the faction row, race row, class row, name field (`ScreenUi.CreatePillInputAt:347`), **Create** and **Back** buttons from `ScreenUi`. Selecting a faction clears race and class and refilters races via `CharacterOptionsTable.RacesOf`; selecting a race clears class, refilters via `ClassesOf`, and calls `CharacterPreviewStage.ShowRace`. A load failure of the options resource leaves the rows empty and sets the status to "Character options unavailable".
  - **Test:** Covered with TASK-10 in `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` — the two tasks build one class and share its test file
  - **Covers:** FR-02, FR-03, NFR-04, AC-03, AC-04, AC-25
  - **Depends on:** TASK-03, TASK-08
  - **Done when:** The screen builds its rows from the resource and a race tap swaps the preview model

- [x] **TASK-10 — Name validation, Create submit and result mapping**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` (Modify), `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` (Create)
  - **Change:** Gate the Create button on a complete selection plus a trimmed name of 3–16 characters matching `A-Z a-z 0-9`; cap the field at 16 characters (spec D-07). On Create: set `_busy`, lock controls, call `GameClient.CreateCharacterAsync`, and on `Ok` load `CharacterSelectSceneName`; on any other result show the mapped message from spec §8's result table, unlock, and keep the typed name. An undefined code shows "Character creation failed". The `_busy` guard admits one request per tap.
  - **Test:** `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` — button disabled for `ab`, for a 17-character name, for `Test Char!`, and for an incomplete selection; enabled for `Testchar` with a full selection; the field truncates at 16; each result code maps to its exact message
  - **Covers:** FR-04, FR-06, AC-09, AC-13, AC-14, AC-15, AC-24
  - **Depends on:** TASK-05, TASK-09
  - **Done when:** The new EditMode UI test file passes with every case green

- [x] **TASK-11 — Creation scene and build settings**
  - **Files:** `Assets/Scenes/CharacterCreate.unity` (Create), `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify)
  - **Change:** Create the scene carrying `CharacterCreateScreen` and `CharacterPreviewStage` with its camera and lighting, matching how `CharacterSelect.unity` carries its screen component. Register it in Build Settings. Extend the scene assertion at `OpcodeTableTests.cs:78` to cover the third scene (spec §14 pitfall).
  - **Test:** `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` — the scene opens and carries both components
  - **Covers:** FR-03, D-05
  - **Depends on:** TASK-09, TASK-10
  - **Done when:** The scene opens in the Editor with the preview camera framing the model, and the extended EditMode scene test passes

- [x] **TASK-12 — Create entry points on the select screen**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify), `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (Modify)
  - **Change:** In the zero-character branch (`:183-196`) replace the "No characters exist on this server. Please return to select another server." copy with "No characters yet. Create one to begin." and add a **Create Character** button beside **Back to Servers**; `NoCharactersMessage` keeps its value `"No characters"` (FR-01). In the populated branch (`:224+`) append a `Character_Create` card after the last character card. Both load `CharacterCreateSceneName` through the `LoadScene` seam. Handle the new objects in `ClearRows` and its name check at `:393`. Update `EmptyCharacterList_ShowsNoCharacters()` (`LoginFlowTests.cs:119`) to assert the new empty state — it currently pins the dead end (spec §14 pitfall).
  - **Test:** `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` — with 0 characters the Create button exists and `StatusText.text == "No characters"`; with 3 characters the `Character_Create` card follows the last card; tapping either requests the `CharacterCreate` scene through the seam
  - **Covers:** FR-01, AC-01, AC-02
  - **Depends on:** TASK-07
  - **Done when:** The updated and new assertions in `LoginFlowTests` pass and the previously-passing cases in that file still pass

- [x] **TASK-13 — Delete affordance and typed confirmation**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify)
  - **Change:** Add a delete affordance to each character card and a confirmation modal built from `ScreenUi.CreateFrostedCard` naming the character, with a `CreatePillInputAt` confirm field. The modal's Delete button is interactable only on an exact, case-sensitive match of the character's `Name` (spec D-09). On confirm: lock controls, call `GameClient.DeleteCharacterAsync`, and on `Ok` refresh via `RequestCharacterListAsync`; on failure keep the modal open with the mapped message. Cancel or an outside tap closes it and sends nothing.
  - **Test:** Covered by TASK-14's PlayMode delete cases — the gating and round trip need a live client and server
  - **Covers:** FR-05, AC-10, AC-11, AC-12
  - **Depends on:** TASK-05, TASK-12
  - **Done when:** The modal gates on exact match and a confirmed delete removes the character from the refreshed list

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised, both suites run together, and the visual gate is walked by hand.
- **Exit check:** EditMode and PlayMode suites 100% green; MT-01 and MT-02 walked; §8 fully covered.

- [x] **TASK-14 — End-to-end create and delete flow tests**
  - **Files:** `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` (Create)
  - **Change:** Extending `NetFixture` (`NetFixture.cs:13`): create from an empty account sends exactly one request and the refreshed list holds exactly 1 entry with the created name; the client does not add it locally; `NameTaken` and `SlotFull` map to their messages and unlock the controls; a double-tap within one frame sends exactly 1 frame; delete gating by exact name, one delete frame, then a list refresh; the demo-server path creates and deletes without a restart.
  - **Test:** This task is the test — it asserts the behavior TASK-05, TASK-06, TASK-07, TASK-10 and TASK-13 deliver
  - **Covers:** FR-04, FR-05, FR-08, NFR-05, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-15, AC-19, AC-20, AC-23
  - **Depends on:** TASK-06, TASK-07, TASK-10, TASK-13
  - **Done when:** The new PlayMode test file passes with every case green

- [ ] **TASK-15 — Full suite run and the manual visual gate**
  - **Files:** None — manual
  - **Change:** Run both suites in full. Then walk MT-01 and MT-02 from spec §12 in the Editor: every race's model appears upright, correctly scaled and centred on the stage, and a character can be created, entered and deleted without restarting Play Mode. A green suite does not substitute for MT-01 (spec §12 note, `investigation.md` §9).
  - **Test:** The suites themselves, plus the recorded MT-01 / MT-02 outcome
  - **Covers:** AC-05, AC-06, AC-20, AC-21, AC-26, SC-07
  - **Depends on:** TASK-14
  - **Done when:** `-testPlatform EditMode` and `-testPlatform PlayMode` both report 100% pass with 0 new project-script warnings, and MT-01 and MT-02 are recorded as passed with what was seen

- [x] **TASK-16 — Version bump and changelog**
  - **Files:** `ProjectSettings/ProjectSettings.asset` (Modify), `CHANGELOG.md` (Modify)
  - **Change:** Per `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` (mode `auto`): `bundleVersion` 0.6.0 → 0.7.0, `Android:bundleVersionCode` +1, and a `## [0.7.0]` Added entry describing the creation and deletion flow, the options resource and the provisional opcode block, marked (T00007).
  - **Test:** None — version metadata with no behavior
  - **Covers:** —
  - **Depends on:** TASK-15
  - **Done when:** `bundleVersion` reads 0.7.0 and `CHANGELOG.md` carries the 0.7.0 entry

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | PlayMode — `LoginFlowTests.EmptyCharacterList_*` | TASK-12 |
| AC-02 | Automated | PlayMode — `LoginFlowTests` populated-list case | TASK-12 |
| AC-03 | Automated | EditMode — `CharacterOptionsTableTests` faction filter | TASK-03 |
| AC-04 | Automated | EditMode — `CharacterOptionsTableTests` class filter | TASK-03 |
| AC-05 | Automated | PlayMode — `CharacterPreviewStageTests` prefab identity | TASK-08 |
| AC-06 | Automated | PlayMode — `CharacterPreviewStageTests` 20-switch case | TASK-08 |
| AC-07 | Automated | PlayMode — `CharacterCreateFlowTests` frame assertion | TASK-14 |
| AC-08 | Automated | PlayMode — `CharacterCreateFlowTests` refresh-from-server case | TASK-14 |
| AC-09 | Automated | PlayMode — `CharacterCreateFlowTests` `SlotFull` case | TASK-14 |
| AC-10 | Automated | PlayMode — `CharacterCreateFlowTests` delete modal case | TASK-14 |
| AC-11 | Automated | PlayMode — `CharacterCreateFlowTests` case-sensitivity case | TASK-14 |
| AC-12 | Automated | PlayMode — `CharacterCreateFlowTests` delete round trip | TASK-14 |
| AC-13 | Automated | EditMode — `CharacterCreateScreenTests` short-name case | TASK-10 |
| AC-14 | Automated | EditMode — `CharacterCreateScreenTests` invalid-character and truncation cases | TASK-10 |
| AC-15 | Automated | PlayMode — `CharacterCreateFlowTests` `NameTaken` case | TASK-14 |
| AC-16 | Automated | EditMode — `OpcodeTableTests` missing-name cases | TASK-01 |
| AC-17 | Automated | EditMode — `CharacterCreatePacketTests` round trip | TASK-04 |
| AC-18 | Automated | EditMode — `CharacterCreatePacketTests` truncated payload | TASK-04 |
| AC-19 | Automated | PlayMode — `CharacterCreateFlowTests` fake-server list case | TASK-14 |
| AC-20 | Manual | MT-02 — Editor Play Mode against the demo server | TASK-15 |
| AC-21 | Automated | PlayMode — `CharacterPreviewStageTests` allocation and frame budget | TASK-08 |
| AC-22 | Automated | EditMode — `CharacterOptionsTableTests` combination enumeration | TASK-03 |
| AC-23 | Automated | PlayMode — `CharacterCreateFlowTests` double-tap case | TASK-14 |
| AC-24 | Automated | EditMode — `CharacterCreatePacketTests` undefined code; `CharacterCreateScreenTests` message mapping | TASK-04, TASK-10 |
| AC-25 | Automated | EditMode — `CharacterOptionsTableTests` missing-resource case | TASK-03 |
| AC-26 | Automated | Both suites in full | TASK-15 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | In Unity: **File → Build Settings** → add `Assets/Scenes/CharacterCreate.unity` to Scenes In Build | After TASK-11 | Remove the scene from the list |
| 2 | `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` | After TASK-15 | N/A — read-only |
| 3 | `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform PlayMode` | After TASK-15 | N/A — read-only |
| 4 | Walk MT-01 and MT-02 in the Editor from `Login.unity` | After TASK-15 | N/A — manual verification |
| 5 | Answer Q-01…Q-05, then edit `opcodes.json` and `character-options.json` with the real values and run MT-05 against a live `ps_game.exe` | After the ticket ships; not a blocker (D-02) | Restore the provisional values |

---

## 10. Plan Change Log

| Revision | Date | Spec Version | Change | Tasks Affected |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-01 | 1.0 | Created plan | All |
