# Dependency Map — Character Creation & Customization System

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Context Run | v1 — 2026-11-01 |

## 1. Chains

```mermaid
flowchart TB
  subgraph existing["Exists today (T00005)"]
    login["LoginScreen<br/>Login.unity"] --> mgr["NetworkSessionManager"]
    mgr --> lclient["LoginClient"]
    mgr --> gclient["GameClient"]
    login --> sel["CharacterSelectScreen<br/>CharacterSelect.unity"]
    sel -->|SelectServerAsync| gclient
    gclient -->|CharacterListRequest| ser["PacketSerializer"]
    ser --> op["OpcodeTable<br/>Resources/Network/opcodes.json"]
    ser --> sock["AsyncSocketClient"]
    sel -->|EnterCharacterAsync| gclient
    mgr -.-> demo["EmbeddedDemoServer<br/>(in-process fake)"]
  end

  subgraph gap["The gap this ticket fills"]
    empty["ShowCharacters zero-character branch<br/>dead end: 'Back to Servers'"]
    create["CharacterCreateScreen<br/>(does not exist)"]
    cpkt["CharacterCreate/Delete packets<br/>(not registered)"]
    copc["CreateCharacterRequest/Response opcodes<br/>(not declared)"]
    preview["3D preview stage<br/>(does not exist)"]
  end

  sel --> empty
  empty -.->|missing link| create
  create -.-> cpkt -.-> copc
  create -.-> preview
  preview -.-> prefabs["Art/Generated/Prefabs<br/>Human · Elf · Vail · Deatheye"]
  prefabs --> builder["CharacterPrefabBuilder<br/>(Editor, T00004)"]
  create -.->|needs race/class defs| gdb["GameDatabase<br/>(items, mobs, skills, products only)"]
  demo -.->|needs a create branch| cpkt

  classDef missing stroke-dasharray: 5 5;
  class empty,create,cpkt,copc,preview missing;
```

Solid edges are verified in source. Dashed edges are the links this ticket must create; the nodes they point at do not exist yet.

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `LoginScreen` | `NetworkSessionManager` | gets session singleton | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:51` (`EnsureInstance`) |
| `CharacterSelectScreen` | `NetworkSessionManager` | resolves client in standalone Play Mode | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:44-60` |
| `CharacterSelectScreen.Initialize` | `GameClient` | holds the client and the login token | `CharacterSelectScreen.cs:90-96` |
| `CharacterSelectScreen.ShowServers` | `SelectServerAsync` | one pill button per server | `CharacterSelectScreen.cs:98,131` |
| `CharacterSelectScreen.SelectServerAsync` | `GameClient.ConnectAsync` | server select handshake | `CharacterSelectScreen.cs:131`; `Assets/Scripts/Network/GameClient.cs:81` |
| `CharacterSelectScreen.SelectServerAsync` | `GameClient.RequestCharacterListAsync` | fetch the list after auth | `CharacterSelectScreen.cs:131`; `GameClient.cs:129` |
| `CharacterSelectScreen.ShowCharacters` | **zero-character dead end** | builds "EmptyCard" + "Back to Servers", no create action | `CharacterSelectScreen.cs:183-196` |
| `CharacterSelectScreen` | `GameClient.EnterCharacterAsync` | enters the world with the chosen id | `CharacterSelectScreen.cs:224`; `GameClient.cs:141` |
| `GameClient` | `PacketSerializer` | writes/reads the character list and enter packets | `GameClient.cs:131-138,155-160` |
| `GameClient` | `OpcodeTable` | name → wire value | `GameClient.cs:131`; `Assets/Scripts/Network/OpcodeTable.cs:72` |
| `OpcodeTable` | `Resources/Network/opcodes.json` | loads 13 opcode values (provisional) | `OpcodeTable.cs:45-51`; `Assets/Resources/Network/opcodes.json` |
| `PacketSerializer` | `CharacterListEntry` | `Id`, `Name`, `Level` only | `Assets/Scripts/Network/PacketSerializer.cs:15-19,269-272` |
| `NetworkSessionManager` | `EmbeddedDemoServer` | in-process fake server for Play Mode | `NetworkSessionManager.cs:193` |
| `EmbeddedDemoServer` | `CharacterListResponse` | returns 3 canned characters; no create branch | `NetworkSessionManager.cs:275-283` |
| `NetworkSessionManager` | `SceneManager.LoadScene` | scene routing seam; only `Login` is named | `NetworkSessionManager.cs:40,49,117` |
| `CharacterSelectScreen` | `ScreenUi` | every widget built at runtime | `CharacterSelectScreen.cs:187-196`; `Assets/Scripts/UI/Screens/ScreenUi.cs:227,398` |
| `CharacterPrefabBuilder` | `Art/Generated/Prefabs` | builds 4 race prefabs, 1 variant each | `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:125-131` |
| `CharacterPrefabBuilder` | staged `.3DC` source | 4 variants + 7 faces + 8 hairs per race available, 1 consumed | `CharacterPrefabBuilder.cs:180-215`; `shaiya-mobile/tools/asset-extractor/staging/Character/Human/3DC/` |

## 3. Callers That Must Keep Working

From `graphify affected "CharacterSelectScreen" --depth 2`, confirmed in source.

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `CharacterSelectScreen` (zero-character branch) | `EmptyCharacterList_ShowsNoCharacters()` — **asserts the dead end; must change with it** | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs:119` |
| `CharacterSelectScreen.ShowServers` | `ServerFull_ShowsServerFull_AndReturnsToServerList()` | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs:95` |
| `CharacterSelectScreen` + `NetworkSessionManager` | `CharacterSelectWithoutALogin_ReturnsToLogin_AndShowsNoFabricatedServer()` | `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs:132` |
| `CharacterSelectScreen.SelectServerAsync` | `RejectedTokenAtServerSelect_ReturnsToLogin_AndClearsTheSession()` | `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs:106` |
| `CharacterSelect.unity` scene contents | `LoginAndCharacterSelectScenes_OpenAndCarryTheirScreenComponents()` | `Assets/Tests/EditMode/Network/OpcodeTableTests.cs:78` |
| `OpcodeNames.All` / `opcodes.json` | `OpcodeTableTests` — a new name missing from the data file **fails at load, not at send** | `Assets/Scripts/Network/OpcodeTable.cs:62-66`; `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` |
| `PacketSerializer.RegisteredTypes` | `PacketSerializerTests` — round-trip coverage per registered type | `Assets/Scripts/Network/PacketSerializer.cs:164-170`; `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` |
| `GameClient` connection state machine | `ReconnectTests`, `ClientRobustnessTests`, `StateBridgeTests` | `Assets/Tests/PlayMode/Network/` |
