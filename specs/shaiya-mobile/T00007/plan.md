# Implementation Plan — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00007 |
| Feature Name | Character Creation & Deletion |
| Specification | `.agents/specs/shaiya-mobile/T00007/spec.md` |
| Based on Spec Version | 1.3 |
| Plan Revision | 4 |
| Created Date | 2026-11-01 |
| Plan Status | In Progress — 18/24 tasks complete. Rev 2 (spec v1.1) added TASK-17 – TASK-19; rev 3 (v1.2) TASK-20; rev 4 (v1.3) TASK-21 – TASK-24. §9 step 0 is **done** (2026-11-09): T00005, T00017 and T00018 are all in `main`, and `main` is merged into `T00007`. TASK-17, TASK-18 and TASK-20 landed on that base; TASK-19's rev-2 half landed, its rev-4 additions did not. Open: TASK-15, TASK-19 (rev 4), TASK-21 – TASK-24. Spec §15 holds Q-01, Q-02, Q-04 and Q-05 (non-blocking per D-02) |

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
| Design system | Rev 2: editor-authored prefabs under `Assets/Prefabs/UI/` (T00005 D-16), with `PopupController`, `PlateButton`, `CardPalette`, `CanvasMetrics`. ~~`ScreenUi` runtime builders~~ — retired by T00005's refactor (spec D-12) |
| Reference implementation | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (screen shape, `_busy` guard, async handler) with `Assets/Scripts/Network/GameClient.cs:129-160` (request/response pattern). Rev 2: `ServerConfigPopup.cs` + `Assets/Prefabs/UI/Login/ServerConfigPopup.prefab` (a component on a `Popup.prefab` variant); `LoginScreen.cs` + `LoginScreen.prefab` (a screen bound by `[SerializeField]`); `Assets/Tests/PlayMode/UI/ScreenPrefabs.cs` `Mount<T>` (mounting a prefab in a test). Rev 4: T00017's dais — `CharacterDaisPreview.cs` with its rig in `CharacterSelect.unity`, rebuilt by `Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs` (`Rebuild(scenePath, prefabsFolder)`), and tested by `CharacterDaisPreviewTests` / `CharacterSelectDaisBuilderTests` |
| Checks | Unity Editor console: 0 errors, 0 new warnings from project scripts. `node .agents/scripts/check-changed.mjs` does not apply — no JS bundle in this project |
| Tests | Unity Test Framework — `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`. Runner exists; no setup task needed. Integration fixture: `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs`) via `NetFixture` (`Assets/Tests/PlayMode/Network/NetFixture.cs:13`) |
| Versioning | `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` (mode `auto`). Rev 4: `main` is at 0.8.0 (8) after T00005 (0.7.0) and T00017 (0.8.0) shipped, so the next implement run recomputes this ticket's MINOR from the new base: 0.9.0 (9), or the next free minor if T00018 ships first. TASK-16's 0.7.0 bump is superseded by that recompute, not edited |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Character creation screen | `ls Assets/Scripts/UI/Screens/` → `LoginScreen`, `CharacterSelectScreen`, `NetworkSessionManager`, `ScreenUi` (context.md v1) | NONE | **CREATE** `CharacterCreateScreen.cs` — no creation screen exists |
| 3D preview of a character | Rev 4: `ls Assets/Scripts/UI/Screens/` on `main` → `CharacterDaisPreview.cs` (T00017); `grep -n "public void Show\|public void Hide" CharacterDaisPreview.cs` | `CharacterDaisPreview.Show(family, weaponType, weaponTypeId, sex, job)`, `Hide()`; 16 `_Dais` bodies; rig rebuilt by `CharacterSelectDaisBuilder` | **REUSE** (spec D-14). Rev 1's CREATE of `CharacterPreviewStage` is superseded; TASK-23 deletes it |
| Race / class / faction definitions | Rev 4: `tools/DevServer/dev_characters.sql:18-25` (Family / Job / faction reference, checked against `PS_GameDefs.dbo.BaseGearsDefs`); `Assets/Scripts/UI/Screens/RosterFields.cs:16-35` (`ClassName(job, family)`) | Server ids and the matrix; class names | **CREATE** `character-options.json` with D-17's ids (TASK-21); **REUSE** `RosterFields.ClassName` for labels |
| Resource-loaded data table pattern | `Assets/Scripts/Network/OpcodeTable.cs:45-51` | `OpcodeTable.LoadFromResources()` | **REUSE** as the shape `CharacterOptionsTable` copies |
| ~~UI widget builders~~ | `grep -n "public static" Assets/Scripts/UI/Screens/ScreenUi.cs` | `CreateFrostedCard:227`, `CreatePillInputAt:347`, `CreatePillButton:398`, `CreateShaiyaButton:451`, `CreateTextAt:303`, `EnsureRoot:22` | ~~**REUSE**~~ — rev 2: `ScreenUi.cs` no longer exists (`ls Assets/Scripts/UI/Screens/`, 2026-11-04); replaced by authored prefabs (spec D-12) |
| Screen shape and busy guard | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:70,122,131,242` | `EnsureCanvas`, `SetRowsInteractable`, `_busy`, `ClearRows` | **REUSE** the `_busy` guard. Rev 2: `EnsureCanvas` / `ClearRows` are gone with T00005's refactor |
| Popup with its own logic (rev 2) | `ls Assets/Scripts/UI/Screens/` → `PopupController.cs`, `ServerConfigPopup.cs`; `ls Assets/Prefabs/UI/Common/` → `Popup.prefab` | `ServerConfigPopup` on a `Popup.prefab` variant; `ScreenPrefabTests.EveryPopup_IsAVariantOfTheCommonPopup` | **REUSE** the pattern for `DeleteCharacterPopup` |
| Action-row buttons (rev 2) | `grep -n "SerializeField" Assets/Scripts/UI/Screens/CharacterActionsView.cs` | `create`, `changeFaction`, `ready`, `delete`, `settings` with getters | **REUSE** `Create` and `Delete` (T00017 authors them) |
| Prefab test helpers (rev 2) | `grep -n "public void" Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | `EveryScreenPart_IsAPrefabAsset`, `EveryInspectorReference_IsWired`, `TheScene_RunsThePrefabs_OnOneCanvasWithOneEventSystem`, `TheScreenScripts_BuildNoUiInCode` | **EXTEND** with the new prefabs and scene |
| Create / delete opcodes | `cat Assets/Scripts/Network/OpcodeTable.cs` → 13 names, none for create/delete | NONE | **EXTEND** `OpcodeNames` + `opcodes.json` (spec D-10) |
| Create / delete packet types | `grep -n "RegisteredTypes" Assets/Scripts/Network/PacketSerializer.cs:164-170` → 12 types | NONE | **EXTEND** `PacketSerializer` |
| Request/response client method | `grep -n "public .*(" Assets/Scripts/Network/GameClient.cs` → `RequestCharacterListAsync:129`, `EnterCharacterAsync:141` | `SendAndWait` pattern | **EXTEND** `GameClient` with two methods on the same pattern |
| Fixed-width string encoding | `grep -n "Width" Assets/Scripts/Network/PacketSerializer.cs:157-161` | `NameWidth = 32` | **REUSE** — no new width constant |
| Test fake server | `grep -rn "FakeShaiyaServer" Assets/Tests/` → `Assets/Tests/Shared/FakeShaiyaServer.cs:191-211` | 4 opcode branches | **EXTEND** with create/delete branches |
| Editor demo server | `grep -n "OpcodeNames\." Assets/Scripts/UI/Screens/NetworkSessionManager.cs:245-298` | 4 branches, 3 canned characters | **EXTEND** with create/delete branches |
| ~~Race prefabs~~ → `_Dais` bodies (rev 4) | `ls Assets/Art/Generated/Prefabs/*_Dais.prefab` (16) | The slim dais bodies T00017 instances | **REUSE** through `CharacterDaisPreview` (D-14) |
| Dais rig builder (rev 4) | `grep -n "internal static DaisRebuildReport Rebuild" Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs` | `Rebuild(scenePath, prefabsFolder)`, the save-prompt seam | **EXTEND** with the creation scene's menu and batch entry |
| Empty-roster popup (rev 4) | `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` (primary "Back to Servers", secondary inactive) | A `Popup.prefab` variant | **EXTEND**: primary Create Character, secondary Back to Servers (D-15) |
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
| 22 | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | Modify | TASK-17 | NFR-04, D-12 |
| 23 | `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` **(new)** | Create | TASK-17 | FR-02, FR-06, NFR-04 |
| 24 | `Assets/Prefabs/UI/CharacterCreate/CharacterOptionButton.prefab` **(new)** | Create | TASK-17 | FR-02 |
| 25 | `Assets/Scenes/CharacterCreate.unity` | Modify | TASK-17 | NFR-04 |
| 26 | `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` | Modify | TASK-17 | FR-06 |
| 27 | `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-17, TASK-18 | NFR-04 |
| 28 | `Assets/Scripts/UI/Screens/DeleteCharacterPopup.cs` **(new)** | Create | TASK-18 | FR-05, D-09 |
| 29 | `Assets/Prefabs/UI/CharacterSelect/DeleteCharacterPopup.prefab` **(new)** | Create | TASK-18 | FR-05 |
| 30 | `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | Modify | TASK-18 | FR-05 |
| 31 | `Assets/Tests/PlayMode/UI/DeleteCharacterPopupTests.cs` **(new)** | Create | TASK-18 | FR-05 |
| 32 | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-19 | FR-01, FR-05 |
| 33 | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | Modify | TASK-19 | FR-01 |
| 34 | `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` | Modify | TASK-19, TASK-20 | FR-01, FR-04, FR-05 |
| 35 | `Assets/Resources/Game/character-options.json` | Modify | TASK-21 (rev 4; was TASK-20) | FR-02, D-13, D-17 |
| 36 | `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` | Modify | TASK-21 (rev 4; was TASK-20) | FR-02 |
| 37 | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | Modify | TASK-20 | FR-02, FR-04, D-13 |
| 38 | `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` | Modify | TASK-20 | FR-02 |
| 39 | `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` | Modify | TASK-20 | FR-02 |
| 40 | `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` | Modify | TASK-22 (rev 4; was TASK-20) | FR-07, FR-09 |
| 41 | `Assets/Scripts/Data/CharacterOptionsTable.cs` | Modify | TASK-21 | FR-02, FR-09, D-17 |
| 42 | `Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-22 | FR-04, FR-09 |
| 43 | `Assets/Scripts/Network/GameClient.cs` | Modify | TASK-22 | FR-04 |
| 44 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-22 | FR-08 |
| 45 | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-22 | FR-08 |
| 46 | `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` | Modify | TASK-19 | FR-01, D-15 |
| 47 | `Assets/Scripts/UI/Screens/CharacterActionsView.cs` | Modify | TASK-19 | FR-01 |
| 48 | `Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` | Modify | TASK-19 | FR-01 |
| 49 | `Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs` | Modify | TASK-23 | FR-03, D-14 |
| 50 | `Assets/Scenes/CharacterCreate.unity` | Modify | TASK-23 | FR-03 |
| 51 | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | Modify | TASK-23, TASK-24 | FR-03, FR-09 |
| 52 | `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` | Modify | TASK-23, TASK-24 | FR-03, FR-09 |
| 53 | `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` | Delete | TASK-23 | D-14 |
| 54 | `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs` | Delete | TASK-23 | D-14 |
| 55 | `Assets/Tests/PlayMode/UI/CharacterCreatePreviewTests.cs` **(new)** | Create | TASK-23 | FR-03, NFR-02, NFR-03 |
| 56 | `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs` | Modify | TASK-23 | D-14 |
| 57 | `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-23 | FR-03 |
| 58 | `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` | Modify | TASK-24 | FR-09 |
| 59 | `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` | Modify | TASK-22, TASK-24 | FR-04, FR-08, FR-09 |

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

- [ ] **TASK-21 — Options on the server's ids, with genders** (rev 4)
  - **Files:** `Assets/Resources/Game/character-options.json` (Modify); `Assets/Scripts/Data/CharacterOptionsTable.cs` (Modify); `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` (Modify)
  - **Change:**
    - **Data.** The file becomes spec §8 Data: factions `0` / `1`; races keyed by `Family` 0 – 3, each with its three `Job` ids per D-17; `classes` as the id list 0 – 5; `sexes` Male `0` / Female `1`. The v1.0 `prefab` field goes.
    - **Table.** `CharacterOptionsTable` parses `sexes` and exposes them. It validates per spec §8 (no `prefab` check). It exposes no class names: the screen labels classes with `RosterFields.ClassName(job, family)`.
  - **Test:** `CharacterOptionsTableTests`:
    - the shipped file gives exactly D-17's 12 race → class pairs, Light → races 0 / 1 and Fury → races 2 / 3, and sexes 0 / 1;
    - a class id 6, a race listed by two factions, and a missing `sexes` each throw, naming the id.
  - **Covers:** FR-02, FR-09, D-13, D-16, D-17, AC-03, AC-04, AC-22, AC-25, AC-31
  - **Depends on:** §9 step 0
  - **Done when:** `CharacterOptionsTableTests` green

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

- [ ] **TASK-22 — Sex in the create contract** (rev 4)
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs`, `Assets/Scripts/Network/GameClient.cs`, `Assets/Tests/Shared/FakeShaiyaServer.cs`, `Assets/Scripts/UI/Screens/NetworkSessionManager.cs`, `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs`, `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` (all Modify)
  - **Change:**
    - **Packet.** `CreateCharacterRequestPacket` gains `byte Sex` after `Race`: 37 bytes, order provisional (Q-02).
    - **Client.** `GameClient.CreateCharacterAsync(byte slot, byte faction, byte race, byte sex, byte charClass, string name)`.
    - **Fakes.** `FakeShaiyaServer` and `EmbeddedDemoServer` add the created character as a `CharacterListEntry` with `Family = race`, `Job = class` and `Sex = sex` (T00005's list fields), so the roster shows its class card and the dais its body.
  - **Test:**
    - `CharacterCreatePacketTests`: AC-17 (37 bytes, every field round-trips).
    - `CharacterCreateFlowTests`: AC-19 (the listed entry carries `Family`, `Job` and `Sex`).
  - **Covers:** FR-04, FR-07, FR-08, FR-09, D-16, AC-17, AC-19
  - **Depends on:** §9 step 0
  - **Done when:** both files green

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

- [x] **TASK-17 — Port the creation screen to authored prefabs** (rev 2)
  - **Files:** `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` (Modify); `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` (Create); `Assets/Prefabs/UI/CharacterCreate/CharacterOptionButton.prefab` (Create); `Assets/Scenes/CharacterCreate.unity` (Modify); `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` (Modify); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Script.** Replace the `ScreenUi` / `EnsureCanvas` / `ClearRows` construction with `[SerializeField]` references: the race, gender and class row containers (no faction row, v1.2; the gender row is filled by TASK-24, rev 4), `CharacterOptionButton` prefab, name `TMP_InputField`, Create, Back and status label. Only option buttons are instantiated, into their rows (spec D-12). TASK-09 / TASK-10's option state machine, name gating, result mapping and `_busy` guard are kept as built.
    - **Prefabs.** Author both per spec §8 Frontend, 48 dp targets, inside `ScreenCanvas`'s safe area.
    - **Scene.** `CharacterCreate.unity` carries one EventSystem, a `ScreenCanvas` instance and the screen instance, as `Login.unity` and `CharacterSelect.unity` do. Rev 4: the preview moves to the dais in TASK-23, so `CharacterPreviewStage` is left for TASK-23 to delete.
  - **Test:**
    - `CharacterCreateScreenTests` mounts the prefab instead of building the screen; every existing case keeps its assertion.
    - `ScreenPrefabTests`: both prefabs join `EveryScreenPart_IsAPrefabAsset` and `EveryInspectorReference_IsWired`; `TheScene_RunsThePrefabs_OnOneCanvasWithOneEventSystem` gains a `CharacterCreate` case; `TheScreenScripts_BuildNoUiInCode` covers `CharacterCreateScreen.cs`.
  - **Covers:** FR-02, FR-06, NFR-04, D-12, AC-03, AC-04, AC-13, AC-14, AC-25
  - **Depends on:** §9 step 0
  - **Done when:** both test files green; `grep -rn "ScreenUi" Assets/` finds nothing

- [x] **TASK-18 — Delete confirmation as a Popup variant** (rev 2)
  - **Files:** `Assets/Scripts/UI/Screens/DeleteCharacterPopup.cs` (Create); `Assets/Prefabs/UI/CharacterSelect/DeleteCharacterPopup.prefab` (Create); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Tests/PlayMode/UI/DeleteCharacterPopupTests.cs` (Create); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Component.** `DeleteCharacterPopup : MonoBehaviour` on a variant of `Popup.prefab`, as `ServerConfigPopup` is, with `[SerializeField]` `PopupController popup`, `TMP_InputField confirmField`, `TMP_Text message`.
    - **`Open(string characterName)`.** The title names the character, the field is cleared, and Delete (primary) is non-interactable.
    - **Gating.** `confirmField.onValueChanged` enables Delete only when `string.Equals(text, name, StringComparison.Ordinal)` (spec D-09).
    - **Actions.** Delete raises `event Action? Confirmed`; Cancel (secondary) closes and raises nothing; `ShowError(string)` keeps it open with the message; `SetBusy(bool)` locks its controls.
    - **Nesting.** `CharacterSelectionUI.prefab` nests the popup, closed.
  - **Test:**
    - `DeleteCharacterPopupTests`, mounted with `ScreenPrefabs.Mount<T>`: `Open("Aeloria")` names it with Delete non-interactable (AC-10); `aeloria` keeps it non-interactable (AC-11); `Aeloria` enables it; Cancel closes without `Confirmed`; `ShowError` keeps it open.
    - `ScreenPrefabTests`: the prefab joins `EveryPopup_IsAVariantOfTheCommonPopup` and `EveryInspectorReference_IsWired`.
  - **Covers:** FR-05, D-09, D-12, AC-10, AC-11
  - **Depends on:** §9 step 0
  - **Done when:** both test files green

- [ ] **TASK-19 — Wire the action row's Create and Delete** (rev 2)
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Scripts/UI/Screens/CharacterActionsView.cs` (Modify, rev 4); `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` (Modify, rev 4); `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` (Modify); `Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` (Modify, rev 4)
  - **Merge note (2026-11-09).** The rev-2 half landed on 2026-11-08 (`CharacterSelectScreen`, `CharacterActionsView.UnimplementedActions()`, both flow test files). The rev-4 half did **not**: the T00018 merge retired the empty-roster popup, so `EmptyRosterPopup.prefab` and its `ScreenPrefabRuntimeTests` case no longer exist on this base, and D-15 has nothing left to attach to. **Needs `/webkit-specify`** to retire or re-target D-15 before this task can close.
  - **Change:**
    - **Field.** + `[SerializeField] DeleteCharacterPopup? deletePopup`, wired in `CharacterSelectionUI.prefab`.
    - **Create.** In `ShowCharacters`, `CharacterActionsView.Create` becomes interactable with 0 or more characters (replacing T00017 FR-06's disabled state). Its `onClick` loads `NetworkSessionManager.CharacterCreateSceneName` through the `LoadScene` seam.
    - **Delete.** `CharacterActionsView.Delete` is interactable only while a character is selected; `SelectCharacter` updates it. Its `onClick` calls `deletePopup.Open(selected.Name)`.
    - **Confirm.** `Confirmed` sets `_busy`, locks the popup, and sends `GameClient.DeleteCharacterAsync(selected.Id)`. `Ok` closes the popup and refreshes via `RequestCharacterListAsync`. Any other result calls `ShowError` with spec §8's mapped message.
    - **Busy and roster.** Busy locks both buttons. No `Character_Create` card, per-card delete affordance or long-press is added (spec D-11).
    - **Lock (rev 4).** `CharacterActionsView.UnimplementedActions()` stops yielding `create` and `delete`. `SetRowsInteractable` locks both while `_busy` and restores them afterwards: Create interactable, Delete only with a selection (AC-30).
    - **Empty-roster popup (rev 4, D-15).**
      - **Prefab.** `EmptyRosterPopup.prefab`'s primary label becomes "Create Character"; its secondary button is activated and labelled "Back to Servers".
      - **Screen.** The 0-character path wires the primary to load `CharacterCreate` through the `LoadScene` seam, and the secondary to `ShowServers`.
  - **Test:**
    - `LoginFlowTests`: `EmptyCharacterList_ShowsNoCharacters` keeps `"No characters"` and adds AC-01's assertions; a 3-character case for AC-02 (Create requests `CharacterCreate` through the seam; no `Character_Create` object).
    - `CharacterCreateFlowTests`: the delete cases open the popup through the action row's Delete (AC-10, AC-12) instead of v1.0's card affordance.
    - `ScreenPrefabRuntimeTests` (rev 4):
      - `TheEmptyRoster_OpensThePopup_WhoseButtonReturnsToTheServers` clicks the **secondary** button (AC-29) and asserts both labels (AC-01);
      - a new case clicks the primary and asserts `CharacterCreate` is requested (AC-28);
      - a busy case locks and restores Create and Delete (AC-30).
  - **Covers:** FR-01, FR-05, D-11, D-15, AC-01, AC-02, AC-10, AC-12, AC-28, AC-29, AC-30
  - **Depends on:** TASK-18; T00017 merged (spec A-07)
  - **Done when:** the three PlayMode files green; `grep -rn "Character_Create" Assets/Scripts` finds nothing

- [x] **TASK-20 — Creation starts at race from the account's faction** (rev 3)
  - **Files:** `Assets/Resources/Game/character-options.json` (Modify); `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` (Modify); `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` (Modify); `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` (Modify); `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` (Modify); `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` (Modify)
  - **Change:**
    - ~~**Data.** Faction ids `1` / `2` become `0` (Light) / `1` (Fury)~~ — rev 4: done by TASK-21 with the rest of D-17's ids.
    - **Script.** Remove the faction step: no faction row, no `_selectedFaction`. At start, read `GameClient.AccountFaction` (T00018) and fill the race row with `CharacterOptionsTable.RacesOf((byte)faction)`. With no faction, show no options, set the status to "Choose a faction first", leave Create non-interactable and Back interactable (AC-27). Send `CreateCharacterRequest.Faction` = the account's faction.
    - **Prefab.** Delete the faction row and its `[SerializeField]` reference, after TASK-17's port.
  - **Test:**
    - ~~`CharacterOptionsTableTests`: the shipped file parses with ids 0 / 1.~~ Rev 4: TASK-21.
    - `CharacterCreateScreenTests`: a Light account sees only Light's races and no faction row (AC-03); a null faction gives AC-27's state.
    - ~~`CharacterCreatePacketTests`: AC-17 with `Faction = 0`.~~ Rev 4: TASK-22.
    - `CharacterCreateFlowTests`: with the fake's `Faction = Fury`, the create frame carries `Faction == 1` (AC-07).
  - **Covers:** FR-02, FR-04, D-13, AC-03, AC-07, AC-17, AC-22, AC-27
  - **Depends on:** TASK-17, TASK-21; T00018 merged (spec A-08)
  - **Done when:** `CharacterCreateScreenTests` and `CharacterCreateFlowTests` green; `ScreenPrefabTests.EveryInspectorReference_IsWired` still green

- [ ] **TASK-23 — The creation preview on the dais** (rev 4)
  - **Files:**
    - Modify: `Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs`, `Assets/Scenes/CharacterCreate.unity`, `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs`, `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab`, `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs`, `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs`.
    - Delete: `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs`, `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs`.
    - Create: `Assets/Tests/PlayMode/UI/CharacterCreatePreviewTests.cs`.
  - **Change:**
    - **Builder.** Add `CreateScenePath = "Assets/Scenes/CharacterCreate.unity"`, a `Shaiya/Rebuild Character Create Dais` menu and a batch entry, all through the existing `Rebuild(scenePath, prefabsFolder)` and `MayCloseOpenScenes` guard. No second rig builder.
    - **Scene.** Author a `CharacterDaisRig` as `CharacterSelect.unity`'s:
      - a camera targeting `CharacterPreview.renderTexture`, with culling mask `1 << 8`, Solid Color RGBA (0, 0, 0, 0) and post-processing off;
      - lights masked to layer 8;
      - then run the builder (batch `-executeMethod`) for the 16 bodies.
    - **Screen.** `CharacterCreateScreen.prefab` gains the `RawImage` display. The script gains `[SerializeField] CharacterDaisPreview? dais` and calls `dais.Show(race, 0, sex, job ?? byte.MaxValue)` on every race, gender or class change, and `Hide()` on Back and Create.
    - **Retire.** Delete `CharacterPreviewStage` and its test (D-14).
  - **Test:**
    - `CharacterCreatePreviewTests` (PlayMode, standing in for a GPU through `CharacterDaisPreview.GraphicsAvailable`): AC-05's body sequence, AC-06's 20 switches with nothing instantiated, and AC-21's 0 B over 300 frames.
    - `ScreenPrefabTests.TheCharacterCreateScene_AuthorsTheDais` (AC-32).
    - `CharacterSelectDaisBuilderTests`: the create-scene menu goes through the save prompt.
  - **Covers:** FR-03, NFR-02, NFR-03, D-14, AC-05, AC-06, AC-21, AC-32
  - **Depends on:** TASK-17
  - **Done when:** the three test files green; `grep -rn "CharacterPreviewStage" Assets/` finds nothing

- [ ] **TASK-24 — Gender row and the request's Sex** (rev 4)
  - **Files:** `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs`, `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab`, `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs`, `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` (all Modify)
  - **Change:**
    - **Row.** The gender row is filled from `CharacterOptionsTable`'s `sexes`, with `_selectedSex = 0` on open (D-16). A tap keeps race and class and re-shows the dais body.
    - **Labels.** The class row labels with `RosterFields.ClassName(job, race)`.
    - **Request.** Create passes `sex` to `CreateCharacterAsync`.
  - **Test:**
    - `CharacterCreateScreenTests`: Male selected on open; Female keeps race and class (AC-31).
    - `CharacterCreateFlowTests`: the create frame carries `Sex == 1` with the rest of AC-07.
  - **Covers:** FR-02, FR-09, D-16, AC-07, AC-31
  - **Depends on:** TASK-17, TASK-21, TASK-22, TASK-23
  - **Done when:** both files green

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
  - **Change:** Run both suites in full. Then walk MT-01 and MT-02 from spec §12 in the Editor: every race, gender and class shows its body upright and centred on the dais (rev 4), and a character can be created, entered and deleted without restarting Play Mode. A green suite does not substitute for MT-01 (spec §12 note, `investigation.md` §9).
  - **Test:** The suites themselves, plus the recorded MT-01 / MT-02 outcome
  - **Covers:** AC-05, AC-06, AC-20, AC-21, AC-26, SC-07
  - **Depends on:** TASK-14, TASK-17 – TASK-24 (rev 2 – rev 4: the suites and MT-01 / MT-02 run on the ported UI, after the faction step is removed, with the dais preview and the gender row)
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
| AC-01 | Automated | PlayMode — `LoginFlowTests.EmptyCharacterList_*` · `ScreenPrefabRuntimeTests` empty-roster labels (rev 4) | TASK-19 |
| AC-02 | Automated | PlayMode — `LoginFlowTests` populated-list case | TASK-19 (rev 2; was TASK-12) |
| AC-03 | Automated | EditMode — `CharacterOptionsTableTests` faction filter (rev 4 ids) · `CharacterCreateScreenTests` account-faction case | TASK-21, TASK-20 |
| AC-04 | Automated | EditMode — `CharacterOptionsTableTests` class filter (D-17) | TASK-21 |
| AC-05 | Automated | PlayMode — `CharacterCreatePreviewTests` body sequence (rev 4) | TASK-23 |
| AC-06 | Automated | PlayMode — `CharacterCreatePreviewTests` 20-switch case (rev 4) | TASK-23 |
| AC-07 | Automated | PlayMode — `CharacterCreateFlowTests` frame assertion (`Faction == 1`, `Sex == 1`) | TASK-22, TASK-24, TASK-20 |
| AC-08 | Automated | PlayMode — `CharacterCreateFlowTests` refresh-from-server case | TASK-14 |
| AC-09 | Automated | PlayMode — `CharacterCreateFlowTests` `SlotFull` case | TASK-14 |
| AC-10 | Automated | PlayMode — `DeleteCharacterPopupTests` open case · `CharacterCreateFlowTests` delete modal case | TASK-18, TASK-19 (rev 2; was TASK-14) |
| AC-11 | Automated | PlayMode — `DeleteCharacterPopupTests` case-sensitivity case · `CharacterCreateFlowTests` | TASK-18 (rev 2), TASK-14 |
| AC-12 | Automated | PlayMode — `CharacterCreateFlowTests` delete round trip | TASK-19 (rev 2; was TASK-14) |
| AC-13 | Automated | EditMode — `CharacterCreateScreenTests` short-name case | TASK-10 |
| AC-14 | Automated | EditMode — `CharacterCreateScreenTests` invalid-character and truncation cases | TASK-10 |
| AC-15 | Automated | PlayMode — `CharacterCreateFlowTests` `NameTaken` case | TASK-14 |
| AC-16 | Automated | EditMode — `OpcodeTableTests` missing-name cases | TASK-01 |
| AC-17 | Automated | EditMode — `CharacterCreatePacketTests` round trip (37 bytes, rev 4) | TASK-22 |
| AC-18 | Automated | EditMode — `CharacterCreatePacketTests` truncated payload | TASK-04 |
| AC-19 | Automated | PlayMode — `CharacterCreateFlowTests` fake-server list case (`Family`, `Job`, `Sex`) | TASK-22 |
| AC-20 | Manual | MT-02 — Editor Play Mode against the demo server | TASK-15 |
| AC-21 | Automated | PlayMode — `CharacterCreatePreviewTests` allocation and frame budget (rev 4) | TASK-23 |
| AC-22 | Automated | EditMode — `CharacterOptionsTableTests` enumeration of D-17's 12 pairs | TASK-21 |
| AC-23 | Automated | PlayMode — `CharacterCreateFlowTests` double-tap case | TASK-14 |
| AC-24 | Automated | EditMode — `CharacterCreatePacketTests` undefined code; `CharacterCreateScreenTests` message mapping | TASK-04, TASK-10 |
| AC-25 | Automated | EditMode — `CharacterOptionsTableTests` missing-resource case | TASK-03 |
| AC-26 | Automated | Both suites in full | TASK-15 |
| AC-27 | Automated | EditMode — `CharacterCreateScreenTests` unknown-faction case | TASK-20 |
| AC-28 | Automated | PlayMode — `ScreenPrefabRuntimeTests` popup Create case | TASK-19 |
| AC-29 | Automated | PlayMode — `ScreenPrefabRuntimeTests.TheEmptyRoster_…` on the secondary button | TASK-19 |
| AC-30 | Automated | PlayMode — `ScreenPrefabRuntimeTests` busy case | TASK-19 |
| AC-31 | Automated | EditMode — `CharacterCreateScreenTests` gender cases · `CharacterOptionsTableTests` sexes | TASK-24, TASK-21 |
| AC-32 | Automated | EditMode — `ScreenPrefabTests.TheCharacterCreateScene_AuthorsTheDais` | TASK-23 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 0 | **Rev 4.**
- **Merged:** T00005's refactor and T00017 are on `main` (shaiya-mobile PRs #8 – #10, `688b19f`, 0.8.0).
- **Next:** build and merge **T00018** (owner, 2026-11-06); then merge `main` into `T00007`.
- **Keep both sides:** `opcodes.json` and `OpcodeNames.All` hold both tickets' entries (775 – 778, and T00018's).
- **Conflicts:**
  - take `main`'s `CharacterSelectScreen.cs`, `CharacterSelectionUI.prefab`, `LoginFlowTests.cs` and `ScreenPrefabRuntimeTests.cs` (TASK-18 / TASK-19 redo TASK-12 / TASK-13's `ScreenUi` work);
  - in `PacketSerializer.cs` and `NetworkSessionManager.cs`, keep `main`'s `CharacterListEntry` fields and demo roster, plus `T00007`'s create / delete structs and branches (TASK-22 then extends them);
  - keep `T00007`'s `CharacterCreateScreen.cs` for TASK-17 to port.
- **Version:** recompute `bundleVersion` and `CHANGELOG.md` from the new base (0.9.0, or the next free minor after T00018), per `conditional/versioning.md`.

The project does not compile between this merge and TASK-17. | Before TASK-17, TASK-21, TASK-22 | `git merge --abort` before committing; `git revert -m 1 <merge>` after |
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
| 2 | 2026-11-04 | 1.1 | Spec v1.1 (D-11, D-12): entry points move to T00017's action row; the `ScreenUi` UI is ported to authored prefabs. Appended TASK-17 – TASK-19; TASK-15 now depends on them; §1, §2, §3, §8 and §9 step 0 updated. Ticked TASK-09, TASK-12 and TASK-13 stay as built on `origin/T00007`, and their UI is superseded by the new tasks | TASK-15, TASK-17, TASK-18, TASK-19 |
| 3 | 2026-11-04 | 1.2 | Spec v1.2 (D-13): the faction step leaves creation; the account's faction (T00018) filters races; faction ids become 0 / 1. Appended TASK-20; TASK-15 now depends on it; §3, §8 (AC-03, AC-07, AC-27) and §9 step 0 updated. Ticked TASK-02, TASK-03 and TASK-09 stay as built; TASK-20 supersedes their faction step | TASK-15, TASK-20 |
| 4 | 2026-11-06 | 1.3 | Spec v1.3 (D-14 – D-17).
- **Appended:** TASK-21 (options on the server's ids, with genders), TASK-22 (`Sex` in the create contract), TASK-23 (the preview on T00017's dais; `CharacterPreviewStage` deleted), TASK-24 (gender row).
- **Edited (unticked only):**
  - TASK-17 loses the faction / preview wording;
  - TASK-19 gains the empty-roster popup's two buttons and the `_busy` lock;
  - TASK-20's data and packet halves move to TASK-21 / TASK-22;
  - TASK-15 depends on all of them.
- **Also:** §1, §2, §3 (rows 35, 36 and 40 retargeted; rows 41 – 59 added), §8 (AC-28 – AC-32) and §9 step 0 (T00018 next; merge conflicts; version 0.9.0).
- **Ticked tasks stay as built:** TASK-02's ids and TASK-08's stage are superseded by TASK-21 and TASK-23. | TASK-15, TASK-17, TASK-19 – TASK-24 |
