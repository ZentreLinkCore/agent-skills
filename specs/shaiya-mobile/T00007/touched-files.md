# Touched Files — Character Creation & Customization System

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Context Run | v1 — 2026-11-01 |

Paths are relative to `shaiya-mobile/`. Several rows depend on context `Q-01`–`Q-09`; `/webkit-specify` resolves those before `/webkit-implement` treats this list as binding.

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | `ShowCharacters` zero-character branch | replace the "Back to Servers" dead end with a create action; add a create entry point to the populated list too | `CharacterSelectScreen.cs:183-196`, `:173` |
| `Assets/Scripts/Network/OpcodeTable.cs` | `OpcodeNames` constants + `All` | declare the create (and delete, per Q-08) opcode names; `All` is the load-time contract | `OpcodeTable.cs:9-30,62-66` |
| `Assets/Resources/Network/opcodes.json` | `entries` | add the matching values, or load fails for every name in `All` | `Assets/Resources/Network/opcodes.json`; `OpcodeTable.cs:62-66` |
| `Assets/Scripts/Network/PacketSerializer.cs` | request/response structs, `RegisteredTypes`, `Write`/`TryRead` | the create round trip needs its packet types; serialisation is hand-written and AOT-safe, no reflection | `PacketSerializer.cs:15-19,164-170` |
| `Assets/Scripts/Network/GameClient.cs` | new `CreateCharacterAsync` (and delete, per Q-08) | the only place that owns send-and-await against the game server | `GameClient.cs:129,141` |
| `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | `EmbeddedDemoServer` opcode branches; scene-name constant if Q-06 says a new scene | without a create branch the flow cannot be exercised in Play Mode | `NetworkSessionManager.cs:40,245-298,275-283` |
| `CHANGELOG.md` + `ProjectSettings/ProjectSettings.asset` | `bundleVersion` | minor bump at the end of implementation per `conditional/versioning.md` | `ProjectSettings/ProjectSettings.asset:152` (`0.6.0`) |

**Conditional on Q-05** (building the remaining body variants):

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | `PlayableRaces`, `RaceStagingLayout` map | builds one variant per race today; gender/face/hair choices need the others | `CharacterPrefabBuilder.cs:125-131,180-215` |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | no creation screen exists; `UI/Screens/` holds only `LoginScreen`, `CharacterSelectScreen`, `NetworkSessionManager`, `ScreenUi` | `ls Assets/Scripts/UI/Screens/` → 4 scripts, none creation-related |
| `Assets/Scenes/CharacterCreate.unity` | only `Bootstrap`, `Login`, `CharacterSelect` exist — **only if Q-06 chooses a separate scene** | `ls Assets/Scenes/` → 3 scenes |
| `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` | nothing renders a character to a preview; `CharacterSelectScreen` draws 2D portrait frames only | `CharacterSelectScreen.cs:236-245`; `grep -rn "RenderTexture\|preview" Assets/Scripts/UI/` → no match |
| `Assets/Scripts/Data/Models/RaceDef.cs`, `ClassDef.cs` | `GameDatabase` caches items, mobs, skills, products only; `Models/` has `ItemDef`, `MobDef`, `ProductDef`, `SkillDef` | `GameDatabase.cs:19-23`; `ls Assets/Scripts/Data/Models/` → 4 models |
| `Assets/Resources/Game/character-options.json` (or a `gamedefs.db` table) | no faction/race/class source exists client-side — **shape depends on Q-03** | `grep -rn "enum Race\|enum Faction\|enum ClassType" Assets/Scripts Assets/Editor` → no match |
| `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` | no test covers creation | `ls Assets/Tests/PlayMode/Network/` → 9 files, none creation-related |
| `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` | packet round-trip coverage for the new types | `ls Assets/Tests/EditMode/Network/` → 8 files, none creation-related |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Assets/Scripts/UI/Screens/ScreenUi.cs` | `CreateFrostedCard` `:227`, `CreatePillInputAt` `:347`, `CreatePillButton` `:398`, `CreateShaiyaButton` `:451`, `CreateTextAt` `:303`, `EnsureRoot` `:22` | the whole screen vocabulary the sibling screens are built from; the name field is a `CreatePillInputAt` |
| `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | screen shape: `EnsureCanvas` / `ClearRows` / `_busy` + `SetRowsInteractable` guard, async handler pattern | the creation screen is a sibling and should mirror it rather than invent a new structure — `:70,122,131,242` |
| `Assets/Scripts/Network/GameClient.cs` | `SendAndWait` request/response pattern, `EnterResult` outcomes, state machine | a create call is the same shape as `RequestCharacterListAsync` — `:129-160` |
| `Assets/Scripts/Network/PacketWriter.cs` / `PacketReader.cs` | `WriteFixedString`, `WriteUInt32`, `ReadFixedString`, bounds-checked framing | fixed-width field encoding the name field will use — `PacketSerializer.cs:269-272` |
| `Assets/Art/Generated/Prefabs/{Human,Elf,Vail,Deatheye}.prefab` | the four built race prefabs with `SkinnedMeshRenderer` + `Animator` | what the 3D preview stage instantiates — `CharacterPrefabBuilder.cs:125-131` |
| `Assets/Tests/PlayMode/Network/NetFixture.cs` | PlayMode network test base (setup/teardown) | new flow tests inherit it — `:13,26,42` |
| `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | the login → select → enter test shape | the create flow test follows it — `:95,119` |
| `.agents/specs/shaiya-mobile/T00005/spec.md` §15 D-08…D-13 | the decisions that fixed the wire format as data | the create contract must follow the same decisions, not re-decide them |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Assets/Scripts/Network/AsyncSocketClient.cs` | shared transport: zero-allocation receive path proven by `ReceiveAllocationTests` and `DrainBudgetTests`; a create packet needs no transport change |
| `Assets/Scripts/Network/PacketReader.cs` / `PacketWriter.cs` (internals) | shared framing primitives; use them, do not alter their behaviour — `PacketReaderTests`, `PacketWriterTests` pin them |
| `Assets/Scripts/Network/IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs` | security and reconnection infrastructure settled by T00005; credential and token handling is out of this ticket's scope |
| `Assets/Scripts/Network/State/{PlayerState,WorldState,ServerPlayerStateProvider}.cs` | the authoritative state bridge feeding the HUD and cards; creation happens before a character is in world |
| `Assets/Scripts/UI/Screens/LoginScreen.cs` | the login step is T00005 and is Done; the new flow starts after it |
| `Assets/Scripts/UI/Cards/**`, `Assets/Scripts/Input/**` | T00003 card UI and T00002 touch controls; in-world UI, not creation |
| `Assets/Scripts/Formats/**`, `Assets/Scripts/Data/GameDatabase.cs` loader internals | T00004/T00001 pipeline readers; extend the model set rather than change the readers |
| `Assets/Editor/AssetPipeline/**` *(unless Q-05 brings variant building into scope)* | T00004's pipeline, and the parked animation defect in this folder's `investigation.md` sits here — changing it is a different ticket |
| `.agents/specs/shaiya-mobile/T00006/**` | another open ticket (Combat/World/Entity Sync); it starts where this one ends |
| `.agents/specs/shaiya-mobile/T00007/investigation.md` | a report of a parked, unrelated defect; set aside by the user, and reports are not edited by implementation |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | its T00006/T00007 rows disagree with the folders (context R-05); reconciling it is the user's call, not an implementation side effect |
| `Server Files/**`, `Database/**`, `Shaiya Core Client/**`, `Tools/**` | the authoritative server, its databases and third-party tooling; the client never writes here and never reads the DB directly (`conditional/mobile-game.md` §2.C) |
| `Library/`, `Temp/`, `obj/`, `Logs/`, `Assets/Art/Generated/**` *(as output)* | generated or machine-managed; regenerate through the pipeline, never hand-edit |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | **exists — must change** | `EmptyCharacterList_ShowsNoCharacters()` `:119` asserts the dead end this ticket removes; `ServerFull_...` `:95` must keep passing |
| `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` | exists — extend | new opcode names must be present in `opcodes.json` or load throws; scene-content assertion at `:78` |
| `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | exists — extend | round-trip for each new registered packet type |
| `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs` | exists — keep green | `:106`, `:132` — session/scene routing must survive a new screen |
| `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` | **new** | create → list refresh → enter, against the in-process fake server; name rejection and server error paths |
| `Assets/Tests/EditMode/Network/CharacterCreatePacketTests.cs` | **new** | create/delete packet encoding, field widths, malformed payload rejection |
| `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` | **new** | option state machine (faction → race → class → gender → appearance → name), validation gating of the confirm button |
| `Assets/Tests/PlayMode/Art/` | exists — extend if Q-05 in scope | preview stage instantiation and the per-variant prefab budget |

> **Caveat carried from this folder's `investigation.md` §9:** on this project a green suite has twice failed to catch visibly broken character art. The 3D preview is a visual deliverable — a manual Editor check belongs in the spec's manual-test section, not just automated coverage.
