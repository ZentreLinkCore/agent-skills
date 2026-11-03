# Feature Specification — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00007 |
| Feature Name | Character Creation & Deletion |
| Created Date | 2026-11-01 |
| Specification Version | 1.0 |
| Status | Draft |

> Written from `context.md` v1 (2026-11-01) in this folder. This ticket runs **before** T00006 (Combat, World Scene & Entity Synchronization): the milestone order is T00005 login → **T00007 create a character** → T00006 enter the world and fight.

---

## 1. Overview

- **What is being built:** A character creation and deletion flow between login and entering the world — faction, race and class selection with a live 3D preview, name entry, and the create/delete packet round trip with the server.
- **Problem it solves:** An account with no characters reaches a dead end today: `CharacterSelectScreen` shows "No characters exist on this server. Please return to select another server." and offers only a Back button (`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:183-196`). A new account can never play.
- **Why this feature exists:** It is the missing step that makes the client playable end to end — a new player can log in, make a character, and enter the world without touching the database by hand.

---

## 2. Objective

### Main Goals

1. Replace the zero-character dead end with a path into character creation.
2. Let a player choose faction, race and class, see the choice rendered in 3D, and name the character.
3. Send the creation to the server, and show the created character in the list without a reconnect.
4. Let a player delete a character behind an explicit confirmation, freeing the slot.
5. Keep every wire value replaceable as data, so a live packet capture needs no recompile and no spec version bump.

### Expected Outcome

A player with an empty account logs in, selects a realm, taps **Create Character**, picks Light or Fury, picks a race from the two that faction offers, picks a class, sees that race's model on the creation stage, types a name, taps **Create**, and lands back on the character list with the new character selectable and enterable. A player with a full list can delete one and immediately create another in the freed slot.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | A zero-character account can reach the world without manual database work | Create → list → enter completes in one session | `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` |
| SC-02 | Creation round trip completes promptly against the fake server | < 500 ms from Create tap to list refresh | `CharacterCreateFlowTests` |
| SC-03 | The creation screen holds the project frame target | ≥ 55 FPS with the preview model on screen | `Assets/Tests/PlayMode/Art/CharacterPreviewStageTests.cs` |
| SC-04 | The preview and option state allocate nothing per frame | 0 B GC alloc over 300 idle frames on the creation screen | `CharacterPreviewStageTests` |
| SC-05 | Every option combination offered is one the server accepts | 0 invalid faction/race/class combinations reachable in the UI | `Assets/Tests/EditMode/UI/CharacterCreateScreenTests.cs` |
| SC-06 | Wire values stay data | 0 opcode values hard-coded in C# | `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` |
| SC-07 | EditMode and PlayMode suites pass | 100% pass | Unity Test Runner, both suites |

---

## 3. Background and Motivation

- **Current limitation:** `CharacterSelectScreen.ShowCharacters` builds an "EmptyCard" whose only action returns to the server list (`CharacterSelectScreen.cs:183-196`). No create path exists anywhere in the client: `OpcodeNames` declares 13 opcodes, none for create or delete (`Assets/Scripts/Network/OpcodeTable.cs:9-30`), and `PacketSerializer.RegisteredTypes` lists 12 packet types with none for creation (`Assets/Scripts/Network/PacketSerializer.cs:164-170`).
- **Business or technical reason:** The ROADMAP assigns character creation to the milestone after the network client; the requester moved it ahead of T00006 so the client is playable in sequence rather than gaining combat before it can produce a character.
- **Why this solution is needed:** T00005 proved the login and character-list chain against a fake server while the real wire values stayed provisional (`T00005/summary.md:81,126`). The same approach extends to creation: the client is complete and tested now, and the capture later is a JSON edit.

---

## 4. Scope

### Included

- A **Create Character** entry point on `CharacterSelectScreen`, in both the empty and populated list states.
- A `CharacterCreate` scene and screen: faction → race → class → name, with Back and Create.
- A 3D preview stage showing the selected race's existing prefab, swapped on race change.
- `character-options.json` (new) defining the factions, races and classes the UI offers, loaded as a resource.
- Create and delete packet types, opcode names, and `GameClient` methods.
- Delete behind a typed-confirmation modal on `CharacterSelectScreen`.
- Create and delete branches in `FakeShaiyaServer` and `EmbeddedDemoServer` so both are exercisable without a live server.
- Client-side name validation as presentation, with the server's rejection shown verbatim.

### Not Included

- **Gender, face, hair and height selection** — the T00004 pipeline builds one body variant per race (`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:125-131`) while the source staging holds four variants plus 7 faces and 8 hairs each; offering choices with no art behind them would show the wrong model. Deferred to a follow-up ticket (D-01).
- **Equipment, starting items and starting stats on the created character** — server-assigned; the client presents what the character list returns.
- **Entering the world, locomotion and combat** — T00006.
- **Character texturing and equipment appearance** — the ROADMAP's original T00007 subject; unrelated to this flow.
- **The parked animation rest-pose defect** recorded in this folder's `investigation.md` — set aside by the requester; this ticket neither fixes nor depends on it (A-05).
- **Real opcode values and payload layout confirmed against the live server** — provisional by decision D-02; closed by Q-01 and Q-02, not by this ticket.
- **Character slot count enforcement beyond what the server reports** — Q-05.

---

## 5. User Flow

### Flow 1 — Create the first character (new player, empty account)

**Entry point:** `Assets/Scenes/CharacterSelect.unity` after a successful login and realm selection.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Selects a realm | `SelectServerAsync` authenticates and calls `RequestCharacterListAsync` | Character list returns 0 entries |
| 2 | — | `ShowCharacters` renders the empty state with a **Create Character** button in place of the current Back-only card | Empty card reads "No characters yet" with **Create Character** and **Back to Servers** |
| 3 | Taps **Create Character** | Loads the `CharacterCreate` scene | Creation screen opens on the faction step |
| 4 | Taps **Light** or **Fury** | Race row filters to that faction's races from `character-options.json` | Only that faction's races are shown and interactable |
| 5 | Taps a race | Preview stage loads that race's prefab; class row filters to that race's classes | Model appears on the stage; class options update |
| 6 | Taps a class | Class is marked selected | Create button remains disabled until a valid name is entered |
| 7 | Types a name | Client-side validation runs on each change | Create button enables when the name passes FR-06 |
| 8 | Taps **Create** | `GameClient.CreateCharacterAsync` sends the request; the screen goes busy and all controls lock | Spinner-free busy state, controls non-interactable |
| 9 | — | Server returns `Ok`; the screen returns to `CharacterSelect` and refreshes the list | New character appears in the list and can be entered |

**Failure paths:**

- Step 4–6, when `character-options.json` is missing or malformed: the scene loads, the option rows stay empty, and the status text reads "Character options unavailable" → the player can only go Back (EC-02).
- Step 8, when the name is rejected by the server: the screen leaves busy, the name field keeps its text, and the status text shows the server's message → the player edits the name and retries (EC-01).
- Step 8, when the account has no free slot: status text shows "No free character slot" and the Create button stays disabled → the player goes Back and deletes a character (EC-03).
- Step 8, when the connection drops: status text shows "Connection lost" and `NetworkSessionManager.HandleReturnToLogin()` runs → the player is returned to login (EC-04).
- Step 8, when the player double-taps Create: the `_busy` guard rejects the second tap → exactly one request is sent (EC-05).

### Flow 2 — Create an additional character (existing player)

**Entry point:** `CharacterSelect.unity` with 1 or more characters listed.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Views the character carousel | `ShowCharacters` renders the existing cards plus a trailing **+ Create** card | The create card sits after the last character card |
| 2 | Taps **+ Create** | As Flow 1, steps 3–9 | New character is appended to the list |

**Failure paths:** as Flow 1.

### Flow 3 — Delete a character

**Entry point:** `CharacterSelect.unity` with at least 1 character.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Long-presses a character card, or taps its **Delete** affordance | A confirmation modal opens naming the character | Modal shows the character name and a disabled **Delete** button |
| 2 | Types the character's exact name into the confirm field | The field is compared to the character's name, case-sensitive | **Delete** enables only on an exact match |
| 3 | Taps **Delete** | `GameClient.DeleteCharacterAsync` sends the request; controls lock | Busy state |
| 4 | — | Server returns `Ok`; the list refreshes | The character is gone and the slot is free |

**Failure paths:**

- Step 3, when the server rejects the delete: the modal stays open and shows the server's message → the player can cancel (EC-01).
- Step 1–4, at any point when the player taps Cancel or outside the modal: the modal closes, nothing is sent (EC-05).

---

## 6. Functional Requirements

### FR-01 — Create entry point replaces the dead end

- **Requirement ID:** FR-01
- **Description:** `CharacterSelectScreen` must offer a path into creation from both the empty and the populated list state.
- **Expected Behavior:** With 0 characters, the empty card renders a **Create Character** button alongside **Back to Servers**; the text "No characters exist on this server. Please return to select another server." is replaced with "No characters yet. Create one to begin." With 1 or more characters, a **+ Create** card is appended after the last character card. Both load the `CharacterCreate` scene. `NoCharactersMessage` keeps its current value `"No characters"` so existing status assertions hold.
- **Verified by:** AC-01, AC-02

### FR-02 — Faction, race and class options come from data

- **Requirement ID:** FR-02
- **Description:** The options the UI offers must be loaded from `Assets/Resources/Game/character-options.json`, never hard-coded.
- **Expected Behavior:** `CharacterOptionsTable` (new) loads the resource at screen start, mirroring `OpcodeTable.LoadFromResources()` (`OpcodeTable.cs:45-51`). A missing resource throws `InvalidOperationException` with the message `"Missing Resources/Game/character-options.json"`. A malformed file throws with the offending field named. Faction selection filters races; race selection filters classes. No C# file declares a race, faction or class literal.
- **Verified by:** AC-03, AC-04, AC-16

### FR-03 — 3D preview of the selected race

- **Requirement ID:** FR-03
- **Description:** Selecting a race must show that race's character model on the creation stage.
- **Expected Behavior:** `CharacterPreviewStage` (new) instantiates the prefab named by the option entry's `prefab` field from `Assets/Art/Generated/Prefabs/` — one of `Human`, `Elf`, `Vail`, `Deatheye` (`CharacterPrefabBuilder.cs:125-131`). Changing race destroys the previous instance before instantiating the next, so at most one preview instance exists at any time. The stage holds its own camera and does not allocate per frame once loaded.
- **Verified by:** AC-05, AC-06, AC-21

### FR-04 — Create packet round trip

- **Requirement ID:** FR-04
- **Description:** `GameClient` must send a creation request and surface the server's result.
- **Expected Behavior:** `GameClient.CreateCharacterAsync(byte slot, byte faction, byte race, byte charClass, string name)` returns `CreateCharacterResult` (new enum), following the `SendAndWait` pattern of `RequestCharacterListAsync` (`GameClient.cs:129-138`). It sends `CreateCharacterRequest` and awaits `CreateCharacterResponse`. On `Ok` the caller refreshes the list via `RequestCharacterListAsync`; the client never synthesises the new character locally.
- **Verified by:** AC-07, AC-08, AC-09

### FR-05 — Delete packet round trip, behind confirmation

- **Requirement ID:** FR-05
- **Description:** A character may be deleted only after an explicit typed confirmation.
- **Expected Behavior:** `GameClient.DeleteCharacterAsync(uint characterId)` returns `DeleteCharacterResult` (new enum). The UI enables the modal's Delete button only when the typed text equals the character's `Name` exactly, including case. On `Ok` the list is refreshed from the server.
- **Verified by:** AC-10, AC-11, AC-12

### FR-06 — Name validation is presentation; the server decides

- **Requirement ID:** FR-06
- **Description:** The client must pre-check the name to spare a round trip, and must still treat the server as authoritative.
- **Expected Behavior:** The Create button is disabled while the trimmed name is shorter than 3 characters, longer than 16, or contains a character outside `A-Z a-z 0-9`. The field itself rejects input beyond 16 characters. A name passing these checks is still sent, and a `NameTaken` or `NameInvalid` response is shown verbatim in the status text without the client re-deciding. `NameWidth` on the wire is the existing 32 bytes (`PacketSerializer.cs:160`).
- **Verified by:** AC-13, AC-14, AC-15

### FR-07 — Opcodes and packets are registered as data

- **Requirement ID:** FR-07
- **Description:** The four new opcodes must load from the opcode table, and the four new packet types must round-trip through `PacketSerializer`.
- **Expected Behavior:** `OpcodeNames` gains `CreateCharacterRequest`, `CreateCharacterResponse`, `DeleteCharacterRequest`, `DeleteCharacterResponse`, each added to `OpcodeNames.All`, so a value missing from `opcodes.json` throws at load rather than at send (`OpcodeTable.cs:62-66`). Each new value carries `"provisional": true` in the JSON entry. `PacketSerializer` gains the four structs with hand-written readers and writers — no reflection, no LINQ, AOT-safe (`PacketSerializer.cs:164-170`).
- **Verified by:** AC-16, AC-17, AC-18

### FR-08 — Both fake servers answer the new opcodes

- **Requirement ID:** FR-08
- **Description:** The flow must be exercisable without a live server, in tests and in the Editor.
- **Expected Behavior:** `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs:191-211`) gains create and delete branches with a per-connection character list, so a create is visible in the next `CharacterListRequest`. `EmbeddedDemoServer` (`Assets/Scripts/UI/Screens/NetworkSessionManager.cs:245-298`) gains the same, mutating its canned list instead of returning the fixed three.
- **Verified by:** AC-19, AC-20

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | The name is validated server-side; the client's checks are presentation only, and no option value is trusted on arrival (§13) | 100% of create fields bounds-checked on read |
| NFR-02 | Performance | The creation screen holds the project frame target with the preview model loaded | ≥ 55 FPS on a mid-range device (SC-03) |
| NFR-03 | Scalability | Race switching must not accumulate model instances | Exactly 1 preview instance live at any time; 0 leaked `GameObject`s after 20 switches |
| NFR-04 | Maintainability | The screen follows the sibling screen pattern — `ScreenUi` builders, `EnsureCanvas` / `ClearRows`, `_busy` + `SetRowsInteractable` | Reference: `CharacterSelectScreen.cs:70,122,131,242` |
| NFR-05 | Reliability | A double-tap, a drop mid-request, and a retry must not create two characters | Exactly 1 `CreateCharacterRequest` per Create tap (AC-23) |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile` client, between the T00005 network layer and the T00006 world scene. Server-authoritative: the client sends a request and presents the response, never writing game state itself (`conditional/mobile-game.md` §2.C).
- **Pattern followed:** The T00005 screen + client + packet triplet — reference: `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` with `Assets/Scripts/Network/GameClient.cs`.

| Component | Status | Path |
| --- | --- | --- |
| `CharacterSelectScreen` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` |
| `CharacterCreateScreen` | New | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` |
| `CharacterPreviewStage` | New | `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` |
| `CharacterOptionsTable` | New | `Assets/Scripts/Data/CharacterOptionsTable.cs` |
| `GameClient` | Extended | `Assets/Scripts/Network/GameClient.cs` |
| `PacketSerializer` | Extended | `Assets/Scripts/Network/PacketSerializer.cs` |
| `OpcodeNames` | Extended | `Assets/Scripts/Network/OpcodeTable.cs` |
| `NetworkSessionManager` | Extended | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` |
| `ScreenUi` | Reused | `Assets/Scripts/UI/Screens/ScreenUi.cs` |
| `FakeShaiyaServer` | Extended | `Assets/Tests/Shared/FakeShaiyaServer.cs` |
| `CharacterCreate` scene | New | `Assets/Scenes/CharacterCreate.unity` |
| `character-options.json` | New | `Assets/Resources/Game/character-options.json` |
| Race prefabs | Reused | `Assets/Art/Generated/Prefabs/{Human,Elf,Vail,Deatheye}.prefab` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CharacterCreateScreen` | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | New | Option state machine, name field, Create/Back, busy guard, status text |
| `CharacterPreviewStage` | `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` | New | Instantiate, position and dispose the selected race's prefab |
| `CharacterSelectScreen` | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Extended | Create entry points (FR-01) and the delete confirmation modal (FR-05) |
| `CharacterOptionsTable` | `Assets/Scripts/Data/CharacterOptionsTable.cs` | New | Load and validate `character-options.json`; filter races by faction and classes by race |
| `ScreenUi` | `Assets/Scripts/UI/Screens/ScreenUi.cs` | Reused | `CreateFrostedCard` `:227`, `CreatePillInputAt` `:347`, `CreatePillButton` `:398`, `CreateTextAt` `:303`, `EnsureRoot` `:22` |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `_selectedFaction` | `CharacterCreateScreen` local | `byte?` | Faction tap; clears race and class |
| `_selectedRace` | `CharacterCreateScreen` local | `byte?` | Race tap; clears class; triggers preview swap |
| `_selectedClass` | `CharacterCreateScreen` local | `byte?` | Class tap |
| `_name` | `CharacterCreateScreen` local | `string` | Name field change |
| `_busy` | `CharacterCreateScreen` local | `bool` | Create tap and completion; gates all controls |
| `_options` | `CharacterOptionsTable` | parsed option model | Screen start |
| Character list | Server, via `RequestCharacterListAsync` | `CharacterListEntry[]` | After every successful create or delete |

**Scene interaction**

| Trigger | Target | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Create Character tap | `LoadScene("CharacterCreate")` | Button locked for the frame | Creation scene opens | Scene missing → status "Character creation unavailable", stay put |
| Create tap | `CreateCharacterAsync` | All controls non-interactable | Return to `CharacterSelect`, refresh list | Status text shows the mapped message, controls unlock |
| Back tap | `LoadScene("CharacterSelect")` | — | Select scene reopens and refreshes the list | — |
| Delete confirm | `DeleteCharacterAsync` | Modal controls locked | Modal closes, list refreshes | Modal shows the mapped message |

### Network contract

> **Provisional values (D-02).** The opcode numbers and field order below are the client's working contract against `FakeShaiyaServer`, not values captured from `ps_game.exe`. They follow the existing family (`LoginRequest = 513 = 0x0201`, character block `771`–`774`) by continuing the character block upward. Q-01 and Q-02 replace them; replacement is a `character-options.json` / `opcodes.json` edit plus a field-order change in `PacketSerializer`, and is a Minor change, not a new spec version.

**Opcodes** — `Assets/Resources/Network/opcodes.json`

| Name | Provisional value | Direction |
| --- | --- | --- |
| `CreateCharacterRequest` | 775 (`0x0307`) | client → server |
| `CreateCharacterResponse` | 776 (`0x0308`) | server → client |
| `DeleteCharacterRequest` | 777 (`0x0309`) | client → server |
| `DeleteCharacterResponse` | 778 (`0x030A`) | server → client |

**Packet structs** — `Assets/Scripts/Network/PacketSerializer.cs`, all little-endian, fixed width

```jsonc
// CreateCharacterRequestPacket  (36 bytes)
{ "Slot": "byte", "Faction": "byte", "Race": "byte", "Class": "byte",
  "Name": "fixed string, NameWidth = 32" }
```

```jsonc
// CreateCharacterResponsePacket (38 bytes)
{ "Result": "byte  // CreateCharacterResultCode",
  "CharacterId": "uint32  // 0 when Result != Ok",
  "Name": "fixed string, NameWidth = 32",
  "Level": "byte" }
```

```jsonc
// DeleteCharacterRequestPacket  (4 bytes)
{ "CharacterId": "uint32" }
```

```jsonc
// DeleteCharacterResponsePacket (5 bytes)
{ "Result": "byte  // DeleteCharacterResultCode", "CharacterId": "uint32" }
```

**Result codes** — new enums beside `LoginResultCode` (`PacketSerializer.cs:6-7`)

| Enum | Value | Meaning | UI message |
| --- | --- | --- | --- |
| `CreateCharacterResultCode.Ok` | 0 | Created | — (returns to list) |
| `CreateCharacterResultCode.NameTaken` | 1 | Name already exists | "That name is taken" |
| `CreateCharacterResultCode.NameInvalid` | 2 | Server rejected the name | "That name is not allowed" |
| `CreateCharacterResultCode.SlotFull` | 3 | No free slot | "No free character slot" |
| `CreateCharacterResultCode.InvalidCombination` | 4 | Faction/race/class rejected | "That combination is not available" |
| `DeleteCharacterResultCode.Ok` | 0 | Deleted | — (returns to list) |
| `DeleteCharacterResultCode.NotFound` | 1 | No such character on this account | "Character not found" |
| `DeleteCharacterResultCode.Locked` | 2 | Server refuses (guild, trade, timer) | "This character cannot be deleted yet" |

**`GameClient` methods** — `Assets/Scripts/Network/GameClient.cs`

| Method | Status | Returns | Pattern |
| --- | --- | --- | --- |
| `CreateCharacterAsync(byte, byte, byte, byte, string)` | New | `Task<CreateCharacterResult>` | `SendAndWait`, as `RequestCharacterListAsync` `:129-138` |
| `DeleteCharacterAsync(uint)` | New | `Task<DeleteCharacterResult>` | `SendAndWait`, as `EnterCharacterAsync` `:141-160` |

An unanswered request resolves to `Unreachable` on the existing timeout; no new timeout mechanism is introduced.

### Data

**`Assets/Resources/Game/character-options.json`** (new) — loaded by `CharacterOptionsTable`, mirroring `OpcodeTable.LoadFromResources()`.

```jsonc
{
  "factions": [
    { "id": 1, "name": "Light", "races": [1, 2] },
    { "id": 2, "name": "Fury",  "races": [3, 4] }
  ],
  "races": [
    { "id": 1, "name": "Human",    "prefab": "Human",    "classes": [1, 2] },
    { "id": 2, "name": "Elf",      "prefab": "Elf",      "classes": [3, 4] },
    { "id": 3, "name": "Vail",     "prefab": "Vail",     "classes": [1, 2] },
    { "id": 4, "name": "Deatheye", "prefab": "Deatheye", "classes": [3, 4] }
  ],
  "classes": [
    { "id": 1, "name": "Fighter" }, { "id": 2, "name": "Defender" },
    { "id": 3, "name": "Ranger" },  { "id": 4, "name": "Archer" }
  ],
  "provisional": true
}
```

> **The ids, names and the race→class matrix above are provisional (Q-03).** Four races are verified from the built prefabs (`CharacterPrefabBuilder.cs:125-131`); the faction split, the class list and the matrix are **not** verified anywhere in this repo. `gamedefs.db` holds only `item_defs`, `mob_defs`, `product_defs`, `skill_defs`, and the `Country` column present on items and skills takes 7 distinct values (0,1,2,3,4,5,6 on items), so it is not a two-faction flag and cannot be read as one. The file ships marked `"provisional": true` and is corrected from `PS_GameDefs` or a live client once Q-03 is answered — a data edit, not a code change.

**Validation on load:** every `races[]` id referenced by a faction exists; every `classes[]` id referenced by a race exists; every `prefab` name resolves under `Assets/Art/Generated/Prefabs/`. A failure throws at load with the offending id named (FR-02).

### Database

**Tables:** N/A — the client never opens a database connection (`conditional/mobile-game.md` §2.C). Character rows live in `PS_UserData` and are written by the server in response to the create packet.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| `ps_game.exe` | Creates and deletes the character row | Framed TCP, `NetworkConfig.Framing` | Session token from T00005 login | Existing `GameClient` timeout; no automatic retry on create (NFR-05) | Status message per the result code table; `Unreachable` returns to login |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | A logged-in account with 0 characters on the selected realm | `ShowCharacters` renders | The empty card contains a button labelled `Create Character`, and `StatusText.text == "No characters"` |
| AC-02 | FR-01 | A logged-in account with 3 characters | `ShowCharacters` renders | A card named `Character_Create` is present after the last character card, and tapping it loads scene `CharacterCreate` |
| AC-03 | FR-02 | `character-options.json` with 2 factions and 4 races | The creation screen starts and `Light` is tapped | Exactly the races whose ids are in Light's `races` array are interactable; the others are absent |
| AC-04 | FR-02 | Race `Human` selected | The class row renders | Exactly the classes whose ids are in Human's `classes` array are shown |
| AC-05 | FR-03 | The creation screen with race `Elf` selected | Race `Vail` is tapped | The stage holds exactly 1 character instance and it was instantiated from `Vail.prefab` |
| AC-06 | FR-03, NFR-03 | The creation screen | 20 race switches are performed | `GameObject` count on the stage is 1 and no destroyed-instance leak remains |
| AC-07 | FR-04 | Faction, race, class selected and name `Testchar` entered | **Create** is tapped | Exactly one `CreateCharacterRequest` frame is sent carrying `Faction`, `Race`, `Class` and `Name == "Testchar"` |
| AC-08 | FR-04 | The fake server answers `CreateCharacterResultCode.Ok` with `CharacterId = 7` | The response arrives | The client loads scene `CharacterSelect` and issues a `CharacterListRequest`; it does not add the character locally |
| AC-09 | FR-04 | The fake server answers `SlotFull` | The response arrives | `StatusText.text == "No free character slot"` and the screen leaves the busy state |
| AC-10 | FR-05 | A character named `Aeloria` in the list | Its delete affordance is tapped | A modal opens naming `Aeloria` with its confirm button non-interactable |
| AC-11 | FR-05 | The delete modal for `Aeloria` is open | `aeloria` (lower case) is typed | The confirm button stays non-interactable |
| AC-12 | FR-05 | The delete modal for `Aeloria` is open and `Aeloria` is typed exactly | Confirm is tapped and the server answers `Ok` | Exactly one `DeleteCharacterRequest` with that character's id is sent, then a `CharacterListRequest` |
| AC-13 | FR-06 | The creation screen with faction, race and class selected | The name `ab` is entered | The Create button is non-interactable |
| AC-14 | FR-06 | The creation screen | `Test Char!` is entered | The Create button is non-interactable, and the field holds at most 16 characters |
| AC-15 | FR-06 | A name passing client validation, server answers `NameTaken` | The response arrives | `StatusText.text == "That name is taken"`, the name field keeps its text, and controls unlock |
| AC-16 | FR-02, FR-07, SC-06 | `opcodes.json` with the 4 new names removed | `OpcodeTable.LoadFromResources()` runs | It throws `InvalidOperationException` naming the first missing opcode |
| AC-17 | FR-07 | A `CreateCharacterRequestPacket` with `Slot=0, Faction=1, Race=1, Class=2, Name="Testchar"` | Written then read back | Every field equals its original value and the frame is 36 bytes |
| AC-18 | FR-07 | A `CreateCharacterResponsePacket` payload truncated to 4 bytes | `TryRead` runs | It returns `false` and no exception escapes |
| AC-19 | FR-08 | `FakeShaiyaServer` with an empty character list | A create succeeds, then `CharacterListRequest` is sent | The list contains exactly 1 entry with the created name |
| AC-20 | FR-08 | `EmbeddedDemoServer` in Editor Play Mode | A character is created, then deleted | The demo list reflects both changes without a restart |
| AC-21 | FR-03, NFR-02, SC-03 | The creation screen with a preview model loaded | 300 frames elapse with no input | GC allocation is 0 B and the frame rate is ≥ 55 FPS |
| AC-22 | FR-02, SC-05 | Every faction→race→class path reachable in the UI | Each is enumerated | Every combination exists in `character-options.json`; 0 unreachable or invalid combinations |
| AC-23 | NFR-05 | The creation screen with a valid selection | **Create** is tapped twice within one frame | Exactly 1 `CreateCharacterRequest` is sent |
| AC-24 | NFR-01 | A `CreateCharacterResponse` with `Result = 99` (undefined) | The response arrives | The client treats it as a generic failure, shows "Character creation failed", and does not enter the world |
| AC-25 | FR-02 | `Assets/Resources/Game/character-options.json` absent | The creation screen starts | `InvalidOperationException` is thrown with message `"Missing Resources/Game/character-options.json"`, and the screen shows "Character options unavailable" |
| AC-26 | SC-07 | The repository at the end of implementation | Unity EditMode and PlayMode suites run | 100% pass, 0 new compiler warnings from project scripts |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Name too short, too long, non-alphanumeric, or rejected by the server | Create button disabled before send; after send, the mapped message in the status text and the field keeps its text | AC-13, AC-14, AC-15 |
| EC-02 | Empty data | `character-options.json` missing or malformed | Throw with the named cause; the screen shows "Character options unavailable" and offers only Back | AC-25 |
| EC-03 | Permission | The account has no free character slot | Server answers `SlotFull`; status reads "No free character slot" | AC-09 |
| EC-04 | Failure | Connection drops mid-create | The request resolves `Unreachable`; `HandleReturnToLogin()` runs and the session is cleared, as T00005 already does | AC-24 |
| EC-05 | Unexpected behavior | Double-tap on Create, or a duplicate response for one request | `_busy` guard admits exactly one request; a second response for a settled request is ignored | AC-23 |
| EC-06 | Unexpected behavior | Undefined result code from a newer server build | Treated as a generic failure, logged once, never as success | AC-24 |
| EC-07 | Unexpected behavior | Race switched rapidly while a prefab is still loading | The stage holds at most one instance; the last selection wins | AC-06 |

---

## 12. Testing Strategy

### Unit Testing (EditMode)

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketSerializer` create/delete structs | Round trip each struct; truncated payload; oversize name; all result codes including undefined | AC-17, AC-18, AC-24 |
| `OpcodeTable` with the new names | All 17 present; each one missing in turn throws | AC-16 |
| `CharacterOptionsTable` | Valid file parses; faction→race and race→class filters; dangling race id; dangling class id; unknown prefab name; missing file | AC-03, AC-04, AC-22, AC-25 |
| `CharacterCreateScreen` validation | Names: `ab`, 17 characters, `Test Char!`, `Testchar`; button enablement per combination completeness | AC-13, AC-14 |

### Integration Testing (PlayMode, against `FakeShaiyaServer`)

| Flow | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Create from empty account | Fake server with 0 characters | One request sent; list refreshed from the server; 1 entry with the created name | AC-07, AC-08, AC-19 |
| Create rejected | Fake server answers `NameTaken`, then `SlotFull` | Mapped status message; controls unlock; no scene change | AC-09, AC-15 |
| Double-tap Create | Valid selection | Exactly 1 frame sent | AC-23 |
| Delete with confirmation | Fake server with 1 character | Exact-match gating; one delete frame; list refreshed | AC-10, AC-11, AC-12 |
| Empty-state entry point | Fake server with 0 characters | Create button present; `StatusText` unchanged at `"No characters"` | AC-01 |
| Populated-state entry point | Fake server with 3 characters | `Character_Create` card present after the last card | AC-02 |
| Preview stage | Creation screen | 20 race switches leave 1 instance; 0 B alloc over 300 frames | AC-05, AC-06, AC-21 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode from `Login.unity`, demo server active | Log in → select realm → Create Character → pick each faction, race and class in turn | Each race's model appears on the stage, correctly scaled, upright, and centred — no stretched, collapsed or sunken mesh | AC-05, AC-20 |
| MT-02 | MT-01 completed | Create a character, return to the list, enter it, then delete it | The character appears, is enterable, and is gone after deletion, without restarting Play Mode | AC-08, AC-12, AC-20 |
| MT-03 | Android device build | Run the creation screen on a mid-range phone | ≥ 55 FPS with the preview on screen; all touch targets ≥ 48 dp; nothing clipped by the notch or safe area | AC-21, NFR-02 |
| MT-04 | IL2CPP device build | Create a character on device against the demo server | No AOT or serialisation exception; the round trip completes | NFR-01 |
| MT-05 | A live `ps_game.exe` with the captured values in `opcodes.json` | Create a character against the real server | A row appears in `PS_UserData` and the character is enterable | Q-01, Q-02 |

**Test command:** `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`

> **A green suite is not sufficient for this ticket.** This folder's `investigation.md` §9 records 198 passing tests — including a deformation-sanity test written for exactly that failure — not noticing that every character model was mangled. MT-01 is a required gate on the preview, not an optional extra.

---

## 13. Security Considerations

### Authentication

The creation and deletion requests ride the authenticated `GameClient` connection established by T00005; the session token is sent at `GameAuthRequest` and never re-sent per request. An unauthenticated or expired session yields `EnterResult.InvalidToken`, which clears the session and returns to login — existing behaviour (`CharacterSelectScreen.cs:131`).

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Authenticated account holder | Create a character in a free slot on their own account; delete a character on their own account | — |
| Any other account | Nothing — the server resolves the account from the session, never from the packet | Server returns `DeleteCharacterResultCode.NotFound`; the client shows "Character not found" |

The create packet carries **no account id**: the account is the session's. A character id in a delete request is resolved against the session's account server-side; the client never asserts ownership (IDOR, below).

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `Name` | Client: trimmed length 3–16, `A-Z a-z 0-9` only, field capped at 16. Server: authoritative, including uniqueness and profanity | `NameInvalid` → "That name is not allowed"; `NameTaken` → "That name is taken" |
| `Faction`, `Race`, `Class` | Must be an id present in `character-options.json` and reachable by the faction→race→class chain; sent as `byte` | `InvalidCombination` → "That combination is not available" |
| `Slot` | `byte`, server-validated against the account's free slots | `SlotFull` → "No free character slot" |
| `CharacterId` (delete) | `uint32` taken from the server's own list, never typed | `NotFound` → "Character not found" |

On receipt, every packet reader populates only its declared fields and bounds-checks the declared length before sizing anything — the existing `PacketReader` guard (`MaxFrameSize = 65,535`), unchanged.

### Data Protection

- **Sensitive fields:** None — no credential, token or PII is carried by these four packets. The session token is not re-sent.
- **Exposure rules:** The character name is logged only in the Editor; no packet dump includes a token.
- **Write protection:** The client writes no game state. A created character enters the UI only via `RequestCharacterListAsync` from the server (FR-04), never synthesised locally.

### API Security

- **Object access (IDOR):** The delete request carries only a `CharacterId` the server itself supplied in `CharacterListResponse`. The server must resolve it against the session's account; a client-supplied id for another account is rejected with `NotFound`. The client never enables delete for an id not in its current list.
- **Mass assignment:** N/A — fixed-width packet structs with declared fields; there is no field map to over-post into.
- **Rate limits:** Client-side, the `_busy` guard admits one in-flight create or delete per screen (AC-23). Server-side throttling of character creation is the server's own concern and is not specified here.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` (server authority, frame and allocation budgets), `conditional/ui-design.md` (48 dp targets, safe area), `conditional/testing.md`, `conditional/code-quality.md` (nullable annotations as in the sibling screens), `conditional/versioning.md` (minor bump + CHANGELOG at the end).
- **Do not change** (from `touched-files.md` §4): `AsyncSocketClient.cs`; the internals of `PacketReader.cs` / `PacketWriter.cs` (use them, do not alter them); `IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs`; `Network/State/*`; `LoginScreen.cs`; `Assets/Scripts/UI/Cards/**` and `Assets/Scripts/Input/**`; `Assets/Scripts/Formats/**`; `Assets/Editor/AssetPipeline/**`; `T00006/**`; this folder's `investigation.md`; `ROADMAP.md`; `Server Files/**`, `Database/**`, `Shaiya Core Client/**`, `Tools/**`; `Library/`, `Temp/`, `obj/`, `Logs/`.
- **Known pitfalls:**
  - Adding a name to `OpcodeNames.All` without adding its value to `opcodes.json` throws at **load**, breaking every network test at once (`OpcodeTable.cs:62-66`). Change both in the same task.
  - `EmptyCharacterList_ShowsNoCharacters()` (`Assets/Tests/PlayMode/Network/LoginFlowTests.cs:119`) asserts the current dead end and must be updated with FR-01, not deleted.
  - `LoginAndCharacterSelectScenes_OpenAndCarryTheirScreenComponents()` (`Assets/Tests/EditMode/Network/OpcodeTableTests.cs:78`) enumerates scenes; a third scene must be added to the build settings or it fails.
  - `PacketSerializer` is hand-written and AOT-safe by decision (T00005 D-08): no reflection, no LINQ, no `JsonUtility` on the hot path.
  - `ClearRows()` (`CharacterSelectScreen.cs:242`) and its `EmptyCard` name check at `:393` govern teardown; a new card must be handled there or it survives a re-render.
  - The character prefabs carry the open animation defect from T00004; the preview must use a static or idle pose, and MT-01 is the gate.
- **Config / environment:** One new resource, `Assets/Resources/Game/character-options.json`. No new env keys. `Assets/Scenes/CharacterCreate.unity` must be registered in Build Settings.
- **Deployment / rollback:** Client-only; ships with the next build. Rollback is reverting the branch — no migration, no server change, no data to undo. The provisional opcode values are inert until a server answers them.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | The server assigns starting stats, equipment, position and appearance defaults on creation; the client sends only faction, race, class, slot and name | The create packet needs more fields; `PacketSerializer` and `CharacterCreateScreen` gain them — contained, since the layout is one struct | Unconfirmed — Q-02 |
| A-02 | A created character is visible to the very next `CharacterListRequest` on the same connection, with no reconnect | FR-04's refresh shows a stale list; a short retry or a reconnect is needed after create | Unconfirmed — Q-01 |
| A-03 | The four built prefabs are acceptable as previews for their races at this stage | The preview looks wrong and MT-01 fails; the ticket then needs the pipeline work deferred by D-01 | Requester, via the art-scope decision on 2026-11-01 |
| A-04 | `CharacterListEntry` (`Id`, `Name`, `Level`) is enough for the list after creation; race and class are not needed there yet | The list cannot show race or class icons; `CharacterListEntry` gains fields, which changes `CharacterListResponse` — a Major change | Verified shape at `PacketSerializer.cs:15-19`; sufficiency unconfirmed |
| A-05 | The parked animation rest-pose defect in this folder's `investigation.md` does not block the preview, because the requester judged the rebuilt art acceptable | MT-01 fails on a visibly wrong pose and the ticket blocks on an unrelated defect | Requester, 2026-11-01 ("dili na mao for specs") and `investigation.md` §9 |
| A-06 | Slot indices are 0-based and the server validates them; the client sends the first free index it infers from the list | Creation fails with `SlotFull` on a valid account; the slot becomes server-chosen instead | Unconfirmed — Q-05 |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | v1 offers faction → race → class → name only; no gender, face, hair or height | Gender variants (8 prefabs); full appearance (gender + 7 faces + 8 hairs per race) | The pipeline builds one body per race (`CharacterPrefabBuilder.cs:125-131`); offering choices with no art shows the wrong model, and extending the pipeline reopens T00004 where the animation defect is parked. Requester's decision, 2026-11-01 |
| D-02 | Opcode values and field order are provisional, marked in `opcodes.json`, and the client is built and tested against `FakeShaiyaServer` | Block the ticket on a live packet capture; reverse-engineer `ps_dbAgent.exe` first | Exactly T00005 D-09: the wire format is data, not code, so the capture later is a JSON edit with no recompile. ~90% of this ticket is independent of the real values. Requester's decision, 2026-11-01 |
| D-03 | Create **and** delete are both in scope | Create only | One shared contract, one screen, one test file; without delete a full test account is a dead end again. Requester's decision, 2026-11-01 |
| D-04 | Faction, race and class come from `Assets/Resources/Game/character-options.json` | Tables in `gamedefs.db` via the T00001 extractor; hard-coded C# constants | Mirrors the established `opcodes.json` pattern (T00005 D-09); corrections ship without a recompile or MSSQL. Requester's decision, 2026-11-01 |
| D-05 | Creation lives in its own scene, `CharacterCreate.unity`, loaded by name as `Login` and `CharacterSelect` are | A panel inside `CharacterSelect.unity` | The preview needs its own camera and lighting; one screen script per scene is the established pattern (`NetworkSessionManager.cs:40,49`), and the scene-loading seam is already test-covered |
| D-06 | The preview renders the prefab directly to a dedicated scene camera | Render to a `RenderTexture` composited into the UI | No existing `RenderTexture` usage in the project; a direct camera is cheaper on mobile and avoids a second render target on a full-screen creation view |
| D-07 | Client-side name rules (3–16, alphanumeric) gate the button only; the server's rejection is shown verbatim | Client-only validation; server-only validation | Saves an obvious round trip without the client inventing a rule the server does not have (`core/security-baseline.md`: authorize and validate on the server) |
| D-08 | The new character enters the UI only via `RequestCharacterListAsync`, never synthesised from the create response | Append the created character locally from the response fields | Server authority (`conditional/mobile-game.md` §2.C); a local append diverges the moment the server adjusts anything |
| D-09 | Delete is gated by typing the character's exact name | A plain Yes/No confirm; a hold-to-confirm | Deletion is unrecoverable and the cards sit in a thumb-reachable carousel; exact-match typing is the strongest guard available without a server-side undo |
| D-10 | New opcodes continue the character block upward (775–778) | Reuse the ROADMAP's `0x0102`/`0x0103` | The ROADMAP figures contradict the client's own family (`LoginRequest = 513 = 0x0201`, character block 771–774) and are unverified; a consistent provisional block is clearer to replace than a mismatched one |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | What are the real opcode values for character create and delete on this server build? | Requester / packet capture | Live-server use only; MT-05. Does not block implementation (D-02) |
| Q-02 | What is the real create-packet field order and width — and does it carry fields beyond slot, faction, race, class and name (A-01)? | Requester / packet capture | §8 packet structs; MT-05 |
| Q-03 | What are the real faction, race and class ids and the valid combination matrix? `gamedefs.db` has no race or class table, and `Country` is not a two-faction flag | Requester / `PS_GameDefs` | `character-options.json` contents; AC-22 against the real server |
| Q-04 | What are the server's own name rules (length, character set, uniqueness, profanity) and the exact codes it returns? | Requester / server config | FR-06 message mapping; the client rules in D-07 are a safe subset until answered |
| Q-05 | How many character slots does an account have, and does the server choose the slot or accept the client's (A-06)? | Requester / server config | FR-04 `Slot` field; EC-03 |

> **Status is `Draft` while Q-01…Q-05 are open.** By D-02 none of them blocks implementation: every task is built and tested against `FakeShaiyaServer`, and each answer lands in `opcodes.json`, `character-options.json`, or one struct's field order. Status moves to `Approved` when the five are answered.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-01 | Initial | Created specification | — | All |
