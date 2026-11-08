# Feature Specification — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00007 |
| Feature Name | Character Creation & Deletion |
| Created Date | 2026-11-01 |
| Specification Version | 1.3 |
| Status | Draft |

> Written from `context.md` v1 (2026-11-01) in this folder. This ticket runs **before** T00006 (Combat, World Scene & Entity Synchronization): the milestone order is T00005 login → **T00007 create a character** → T00006 enter the world and fight.
>
> **v1.1 (2026-11-04):** the entry points are the Create and Delete buttons on the redesigned Character Select's action row (T00017 FR-06, D-02). The UI follows T00005's editor-first prefab architecture (T00005 D-16), which retired `ScreenUi`. Line references to `CharacterSelectScreen.cs` in §1 and §3 describe the code as it stood on 2026-11-01.
>
> **v1.2 (2026-11-04):** the faction is the account's, chosen after server selection (T00018). Creation no longer asks for it: it starts at race and offers only the account faction's races (D-13).
>
> **v1.3 (2026-11-06):** reconciled with T00005 and T00017 as merged into `main` (0.8.0).
>
> - The empty-roster popup offers **Create Character** and **Back to Servers** (D-15).
> - Creation adds a **male / female** choice (D-16).
> - The preview reuses T00017's dais and its 16 bodies (D-14).
> - The options carry the server's own race (`Family`) and class (`Job`) ids and their matrix (D-17, answering Q-03).
> - T00018 is built before this ticket (owner, 2026-11-06).

---

## 1. Overview

- **What is being built:** A character creation and deletion flow between login and entering the world — faction, race and class selection with a live 3D preview, name entry, and the create/delete packet round trip with the server.
- **Problem it solves:** An account with no characters reaches a dead end today: `CharacterSelectScreen` shows "No characters exist on this server. Please return to select another server." and offers only a Back button (`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:183-196`). A new account can never play.
- **Why this feature exists:** It is the missing step that makes the client playable end to end — a new player can log in, make a character, and enter the world without touching the database by hand.

---

## 2. Objective

### Main Goals

1. Replace the zero-character dead end with a path into character creation.
2. Let a player choose race, gender and class within their account's faction (v1.2: chosen earlier, T00018), see the choice rendered in 3D on the dais, and name the character (v1.3).
3. Send the creation to the server, and show the created character in the list without a reconnect.
4. Let a player delete a character behind an explicit confirmation, freeing the slot.
5. Keep every wire value replaceable as data, so a live packet capture needs no recompile and no spec version bump.

### Expected Outcome

A player with an empty account logs in, selects a realm, chooses Light or Fury on the faction screen (T00018), taps **Create Character** on the empty-roster popup (or **Create** on the action row), picks a race from the two that faction offers, a gender and a class, and sees that body on the dais, types a name, taps **Create**, and lands back on the character list with the new character selectable and enterable. A player with a full list can delete one and immediately create another in the freed slot.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | A zero-character account can reach the world without manual database work | Create → list → enter completes in one session | `Assets/Tests/PlayMode/Network/CharacterCreateFlowTests.cs` |
| SC-02 | Creation round trip completes promptly against the fake server | < 500 ms from Create tap to list refresh | `CharacterCreateFlowTests` |
| SC-03 | The creation screen holds the project frame target | ≥ 55 FPS with the dais body on screen | `Assets/Tests/PlayMode/UI/CharacterCreatePreviewTests.cs` (v1.3) |
| SC-04 | The preview and option state allocate nothing per frame | 0 B GC alloc over 300 idle frames on the creation screen | `CharacterCreatePreviewTests` (v1.3) |
| SC-05 | Every option combination offered is one the server accepts | 0 race / class combinations reachable in the UI outside the server's matrix (D-17) | `Assets/Tests/EditMode/Data/CharacterOptionsTableTests.cs` |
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

- The behaviour of the **Create** and **Delete** buttons on Character Select's action row (T00017 FR-06), in both the empty and populated list states.
- A `CharacterCreate` scene and screen: race → gender → class → name within the account's faction (v1.2 D-13, v1.3 D-16), with Back and Create, authored as prefabs (T00005 D-16).
- **Create Character** and **Back to Servers** on T00017's empty-roster popup (v1.3, D-15).
- A 3D preview on a dais in the creation scene: T00017's `CharacterDaisPreview` showing the body for the chosen race, gender and class group (v1.3, D-14).
- `character-options.json` (new) defining the factions, races, classes and genders the UI offers, with the server's own ids (D-17), loaded as a resource.
- Create and delete packet types, opcode names, and `GameClient` methods.
- Delete behind a typed-confirmation modal on `CharacterSelectScreen`, authored as a variant of `Assets/Prefabs/UI/Common/Popup.prefab`.
- Create and delete branches in `FakeShaiyaServer` and `EmbeddedDemoServer` so both are exercisable without a live server.
- Client-side name validation as presentation, with the server's rejection shown verbatim.

### Not Included

- **Face, hair and height selection** — the pipeline builds no face, hair or height variants (7 faces and 8 hairs per race sit unused in staging), so offering them would show the wrong model. The server's create procedure takes `Hair`, `Face` and `Size`; they stay at its defaults (D-01, amended by D-16: gender is now in scope).
- **Equipment, starting items and starting stats on the created character** — server-assigned; the client presents what the character list returns.
- **Entering the world, locomotion and combat** — T00006.
- **Character texturing and equipment appearance** — the ROADMAP's original T00007 subject; unrelated to this flow.
- **The animation rest-pose defect** recorded in this folder's `investigation.md` — fixed on 2026-11-05 in T00017's work (`AnimationBasePoseTests`); nothing here depends on it (A-05).
- **Real opcode values and payload layout confirmed against the live server** — provisional by decision D-02; closed by Q-01 and Q-02, not by this ticket.
- **Character slot count enforcement beyond what the server reports** — the client roster holds 10 (T00017 D-15); the server's count is Q-05.
- **The roster's layout and the Create / Delete buttons themselves** — T00017 authors them, disabled until this ticket wires them (T00017 FR-06).
- **An empty-roster card, a trailing "+ Create" card, or a long-press delete** — replaced by the action-row buttons (v1.1, D-11).

---

## 5. User Flow

### Flow 1 — Create the first character (new player, empty account)

**Entry point:** `Assets/Scenes/CharacterSelect.unity` after a successful login and realm selection.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Selects a realm | `SelectServerAsync` authenticates and calls `RequestCharacterListAsync` | Character list returns 0 entries |
| 2 | — | `ShowCharacters` renders the empty roster (T00017 FR-08: five "Empty Slot" plates) with `EmptyRosterPopup` over it, whose primary button reads **Create Character** and secondary **Back to Servers** (v1.3, D-15); the action row's **Create** is enabled behind it | Status line reads "No characters"; the popup offers both buttons; **Enter Realm** and **Delete** are non-interactable |
| 3 | Taps **Create Character** on the popup | Loads the `CharacterCreate` scene; the race row shows the races of `GameClient.AccountFaction` from `character-options.json` (v1.2); **Male** is selected (v1.3, D-16) | Creation screen opens on the race step; only that faction's races are shown |
| ~~4~~ | ~~Taps **Light** or **Fury**~~ | ~~Race row filters to that faction's races~~ | Retired in v1.2: the faction is chosen before Character Select (T00018, D-13) |
| 5 | Taps a race | The dais shows that race's body for the selected gender (`CharacterDaisPreview.Show`, D-14); the class row filters to that race's classes (D-17) | The body stands on the dais and plays its select pose; class options update |
| 5a | Taps **Male** or **Female** (v1.3) | The dais shows the body for that race, gender and, once chosen, class group | The body changes to the chosen gender |
| 6 | Taps a class | Class is marked selected; the dais shows that class group's body (Fighter, Ranger or Mage group, T00017 `BodyTypeFor`) | Create button remains disabled until a valid name is entered |
| 7 | Types a name | Client-side validation runs on each change | Create button enables when the name passes FR-06 |
| 8 | Taps **Create** | `GameClient.CreateCharacterAsync` sends the request; the screen goes busy and all controls lock | Spinner-free busy state, controls non-interactable |
| 9 | — | Server returns `Ok`; the screen returns to `CharacterSelect` and refreshes the list | New character appears in the list and can be entered |

**Failure paths:**

- Step 2, when the player taps **Back to Servers** on the popup: the popup closes and server selection shows, as T00017 FR-08's popup button did (D-15).
- Step 3–6, when `character-options.json` is missing or malformed: the scene loads, the option rows stay empty, and the status text reads "Character options unavailable" → the player can only go Back (EC-02).
- Step 3, when `GameClient.AccountFaction` is unknown (v1.2): the option rows stay empty and the status text reads "Choose a faction first" → the player can only go Back (EC-08).
- Step 8, when the name is rejected by the server: the screen leaves busy, the name field keeps its text, and the status text shows the server's message → the player edits the name and retries (EC-01).
- Step 8, when the account has no free slot: status text shows "No free character slot" and the Create button stays disabled → the player goes Back and deletes a character (EC-03).
- Step 8, when the connection drops: status text shows "Connection lost" and `NetworkSessionManager.HandleReturnToLogin()` runs → the player is returned to login (EC-04).
- Step 8, when the player double-taps Create: the `_busy` guard rejects the second tap → exactly one request is sent (EC-05).

### Flow 2 — Create an additional character (existing player)

**Entry point:** `CharacterSelect.unity` with 1 or more characters listed.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Views the roster | `ShowCharacters` renders the character slots and enables the action row's **Create** | **Create** is interactable beside **Enter Realm** |
| 2 | Taps **Create** | As Flow 1, steps 3–9 | New character is appended to the list |

**Failure paths:** as Flow 1.

### Flow 3 — Delete a character

**Entry point:** `CharacterSelect.unity` with at least 1 character.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Selects a character slot, then taps the action row's **Delete** | A confirmation modal opens naming the selected character | Modal shows the character name and a disabled **Delete** button |
| 2 | Types the character's exact name into the confirm field | The field is compared to the character's name, case-sensitive | **Delete** enables only on an exact match |
| 3 | Taps **Delete** | `GameClient.DeleteCharacterAsync` sends the request; controls lock | Busy state |
| 4 | — | Server returns `Ok`; the list refreshes | The character is gone and the slot is free |

**Failure paths:**

- Step 3, when the server rejects the delete: the modal stays open and shows the server's message → the player can cancel (EC-01).
- Step 1–4, at any point when the player taps Cancel or outside the modal: the modal closes, nothing is sent (EC-05).

---

## 6. Functional Requirements

### FR-01 — The action row's Create and Delete are the entry points

- **Requirement ID:** FR-01
- **Description:** `CharacterSelectScreen` must offer a path into creation from both the empty and the populated list state, and a path into deletion for the selected character, through the action row T00017 authors (`CharacterActionsView.Create`, `CharacterActionsView.Delete`).
- **Expected Behavior:**
  - **Create.** Interactable whenever the roster is shown and the screen is not busy, with 0 or more characters. Tapping it loads the `CharacterCreate` scene.
  - **Delete.** Interactable only while a character slot is selected and the screen is not busy. Tapping it opens FR-05's confirmation for the selected character.
  - **Empty account (v1.3, D-15).** `EmptyRosterPopup`'s primary button reads **Create Character** and loads the `CharacterCreate` scene; its secondary button, now active, reads **Back to Servers** and calls `ShowServers`, as the primary did under T00017 FR-08.
  - **Wiring (v1.3).** `CharacterActionsView.UnimplementedActions()` no longer yields `create` or `delete`. Both join the `_busy` lock in `SetRowsInteractable`: locked while a request is in flight, and restored afterwards (Create interactable, Delete only with a selection).
  - **No other entry point.** No empty-roster card, "+ Create" card, or long-press exists (D-11).
  - **Status text.** `NoCharactersMessage` keeps its value `"No characters"`, so existing status assertions hold.
- **Verified by:** AC-01, AC-02, AC-10, AC-28, AC-29, AC-30

> v1.1: replaces the v1.0 empty card with **Create Character** / **Back to Servers** and the trailing **+ Create** card (D-11).

### FR-02 — Faction, race and class options come from data

- **Requirement ID:** FR-02
- **Description:** The options the UI offers must be loaded from `Assets/Resources/Game/character-options.json`, never hard-coded.
- **Expected Behavior:**
  - **Loading.** `CharacterOptionsTable` (new) loads the resource at screen start, mirroring `OpcodeTable.LoadFromResources()` (`OpcodeTable.cs:45-51`). A missing resource throws `InvalidOperationException` with the message `"Missing Resources/Game/character-options.json"`. A malformed file throws with the offending field named.
  - **Filtering.** The account's faction (`GameClient.AccountFaction`, T00018) filters races; race selection filters classes. Factions are not offered as a choice (v1.2, D-13).
  - **Ids are the server's (v1.3, D-17).**
    - Factions are `0` Light and `1` Fury, equal to `AccountFaction`.
    - A race's id is its `Family`: 0 Human, 1 Elf, 2 Vail, 3 Deatheye.
    - A class's id is its `Job`: 0 – 5.
    - The genders are `0` Male and `1` Female (`Chars.Sex`).
  - **Class names.** Shown through T00005's `RosterFields.ClassName(job, family)`, so a Fury race reads Warrior / Guardian / Assassin / Hunter / Pagan / Oracle.
  - **No literals.** No C# file in this ticket declares a race, faction, class or gender id or the race → class matrix.
- **Verified by:** AC-03, AC-04, AC-16, AC-22, AC-27, AC-31

### FR-03 — 3D preview of the selected race

- **Requirement ID:** FR-03
- **Description:** Selecting a race must show that race's character model on the creation stage.
- **Expected Behavior (v1.3, D-14):**
  - **Rig.** The creation scene authors a dais rig as `CharacterSelect.unity` does (T00017 FR-05): a `CharacterDaisPreview` with its camera rendering into `CharacterPreview.renderTexture`, its lights, and the 16 slim `_Dais` bodies, all on layer `CharacterPreview`. The creation screen shows the texture through a `RawImage`. `CharacterSelectDaisBuilder` rebuilds this rig for `CharacterCreate.unity` the same way it does for Character Select.
  - **Body.** Each change of race, gender or class calls `CharacterDaisPreview.Show(race, 0, sex, job)`:
    - before a class is chosen, `job` is `byte.MaxValue`, so the race's first body of that gender shows;
    - with a class, the body is that class group's.
    - The select pose plays, then the stance. No weapon is shown (type 0).
  - **Nothing instantiated.** Exactly one authored body is active. With no graphics device the dais stays hidden (T00017 NFR-05).
  - **Retired.** `CharacterPreviewStage` (v1.0) is retired: it instantiated full race prefabs through `AssetDatabase` / `Resources.Load("Prefabs/…")`, and those resolve nothing in a player build.
- **Verified by:** AC-05, AC-06, AC-21, AC-32

### FR-04 — Create packet round trip

- **Requirement ID:** FR-04
- **Description:** `GameClient` must send a creation request and surface the server's result.
- **Expected Behavior:** `GameClient.CreateCharacterAsync(byte slot, byte faction, byte race, byte sex, byte charClass, string name)` (v1.3: + `sex`, D-16) returns `CreateCharacterResult` (new enum), following the `SendAndWait` pattern of `RequestCharacterListAsync` (`GameClient.cs:129-138`). It sends `CreateCharacterRequest` and awaits `CreateCharacterResponse`. On `Ok` the caller refreshes the list via `RequestCharacterListAsync`; the client never synthesises the new character locally.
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
- **Expected Behavior:** `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs:191-211`) gains create and delete branches with a per-connection character list, so a create is visible in the next `CharacterListRequest`, its entry carrying the request's race as `Family`, class as `Job` and gender as `Sex` (v1.3; T00005 D-09's list fields). `EmbeddedDemoServer` (`Assets/Scripts/UI/Screens/NetworkSessionManager.cs:245-298`) gains the same, mutating its canned list instead of returning the fixed three.
- **Verified by:** AC-19, AC-20

### FR-09 — Gender choice (v1.3)

- **Requirement ID:** FR-09
- **Description:** The player must choose the character's gender, and that choice must reach the server.
- **Expected Behavior:**
  - **Row.** A gender row offers the `sexes` of `character-options.json` (Male `0`, Female `1`), with Male selected when the screen opens (D-16).
  - **Effects.** The choice drives the dais body (FR-03) and is sent as `CreateCharacterRequest.Sex` (FR-04).
  - **Unaffected.** Changing gender keeps the selected race and class.
  - **Not offered.** Face, hair and height (D-01).
- **Verified by:** AC-07, AC-17, AC-31

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | The name is validated server-side; the client's checks are presentation only, and no option value is trusted on arrival (§13) | 100% of create fields bounds-checked on read |
| NFR-02 | Performance | The creation screen holds the project frame target with the dais body shown; the scene loads two clips per body (T00017's slim `_Dais` bodies), not every clip a race owns | ≥ 55 FPS on a mid-range device (SC-03) |
| NFR-03 | Scalability | Switching race, gender or class instantiates nothing: it activates one authored body (v1.3, D-14) | Exactly 1 dais body active at any time; 0 `GameObject`s created after 20 switches |
| NFR-04 | Maintainability | The creation screen and the delete modal follow T00005 D-16: prefabs are the source of truth, scripts bind `[SerializeField]` references and build no UI in code; the `_busy` guard follows `CharacterSelectScreen` (D-12) | `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` green with `CharacterCreateScreen.cs` in its scope; `ScreenPrefabTests.EveryInspectorReference_IsWired` covers the new prefabs |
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
| ~~`CharacterPreviewStage`~~ | Retired (v1.3) | `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs` on `origin/T00007` — replaced by the dais (D-14); the file and its test are deleted |
| `CharacterOptionsTable` | New | `Assets/Scripts/Data/CharacterOptionsTable.cs` |
| `GameClient` | Extended | `Assets/Scripts/Network/GameClient.cs` |
| `PacketSerializer` | Extended | `Assets/Scripts/Network/PacketSerializer.cs` |
| `OpcodeNames` | Extended | `Assets/Scripts/Network/OpcodeTable.cs` |
| `NetworkSessionManager` | Extended | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` |
| ~~`ScreenUi`~~ | ~~Reused~~ | Retired by T00005's editor-first refactor (T00005 D-16); replaced by the prefabs below (v1.1) |
| `CharacterActionsView` | Extended (v1.3) | `Assets/Scripts/UI/Screens/CharacterActionsView.cs` — `Create`, `Delete`; `UnimplementedActions()` stops yielding them |
| `PopupController` | Reused | `Assets/Scripts/UI/Screens/PopupController.cs` — base of the delete modal |
| `CharacterCreateScreen.prefab` | New | `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` |
| `CharacterOptionButton.prefab` | New | `Assets/Prefabs/UI/CharacterCreate/CharacterOptionButton.prefab` |
| `DeleteCharacterPopup` | New | `Assets/Scripts/UI/Screens/DeleteCharacterPopup.cs` |
| `DeleteCharacterPopup.prefab` | New | `Assets/Prefabs/UI/CharacterSelect/DeleteCharacterPopup.prefab` (variant of `Assets/Prefabs/UI/Common/Popup.prefab`) |
| `FakeShaiyaServer` | Extended | `Assets/Tests/Shared/FakeShaiyaServer.cs` |
| `CharacterCreate` scene | New | `Assets/Scenes/CharacterCreate.unity` |
| `character-options.json` | New | `Assets/Resources/Game/character-options.json` |
| ~~Race prefabs~~ | Retired (v1.3) | ~~`Assets/Art/Generated/Prefabs/{Human,Elf,Vail,Deatheye}.prefab`~~ — the preview shows the `_Dais` bodies instead (D-14) |
| `CharacterDaisPreview` | Reused (T00017) | `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` — `Show(family, weaponType, weaponTypeId, sex, job)`, `Hide()` |
| `_Dais` bodies | Reused (T00017) | `Assets/Art/Generated/Prefabs/*_Dais.prefab` (16: race × gender × class group; generated, git-ignored) |
| `CharacterSelectDaisBuilder` | Extended (v1.3) | `Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs` — also rebuilds `CharacterCreate.unity`'s rig |
| `CharacterPreview.renderTexture`, layer `CharacterPreview` | Reused (T00017) | `Assets/UI/Screens/CharacterPreview.renderTexture`; `ProjectSettings/TagManager.asset` user layer 8 |
| `EmptyRosterPopup.prefab` | Extended (v1.3) | `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` — primary **Create Character**, secondary **Back to Servers** active (D-15) |
| `RosterFields` | Reused (T00005) | `Assets/Scripts/UI/Screens/RosterFields.cs` — `ClassName(job, family)` for the class labels |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CharacterCreateScreen` | `Assets/Scripts/UI/Screens/CharacterCreateScreen.cs` | New | Option state machine, name field, Create/Back, busy guard, status text |
| ~~`CharacterPreviewStage`~~ | — | Retired (v1.3) | Replaced by `CharacterDaisPreview` in the creation scene (D-14) |
| `CharacterSelectScreen` | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Extended | Wires the action row's Create and Delete (FR-01) and the empty-roster popup's two buttons (D-15), adds both to the `_busy` lock, and opens the delete confirmation modal (FR-05) |
| `CharacterOptionsTable` | `Assets/Scripts/Data/CharacterOptionsTable.cs` | New | Load and validate `character-options.json`; filter races by faction and classes by race |
| `CharacterCreateScreen.prefab` | `Assets/Prefabs/UI/CharacterCreate/CharacterCreateScreen.prefab` | New | The race, gender and class rows (no faction row, v1.2; gender, v1.3), the dais `RawImage`, name field, Create, Back and status line, authored. Option buttons are spawned from `CharacterOptionButton.prefab`, because the options come from data (FR-02) |
| `CharacterOptionButton.prefab` | `Assets/Prefabs/UI/CharacterCreate/CharacterOptionButton.prefab` | New | One race, gender or class choice: plate, label, selected state; 48 dp minimum |
| `DeleteCharacterPopup` | `Assets/Scripts/UI/Screens/DeleteCharacterPopup.cs` | New | Component on the popup variant, as `ServerConfigPopup` is. `Open(string characterName)`; enables Delete only on an exact, case-sensitive name match (D-09); raises the confirm to `CharacterSelectScreen`, which sends the request; `ShowError(string)` keeps it open with the mapped message |
| `DeleteCharacterPopup.prefab` | `Assets/Prefabs/UI/CharacterSelect/DeleteCharacterPopup.prefab` | New | Variant of `Popup.prefab` (as `ServerConfigPopup.prefab` is): title naming the character, confirm field, Delete (primary), Cancel (secondary), message line |
| ~~`ScreenUi`~~ | — | Retired | v1.1: T00005's refactor removed it; its builders are replaced by the prefabs above (D-12) |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| ~~`_selectedFaction`~~ | — | — | Retired in v1.2: the faction is `GameClient.AccountFaction` (T00018), read at screen start and sent as the request's `Faction` |
| `_selectedRace` | `CharacterCreateScreen` local | `byte?` (a `Family`, D-17) | Race tap; clears class; shows the race's body |
| `_selectedSex` | `CharacterCreateScreen` local | `byte`, `0` on open (D-16) | Gender tap; shows that gender's body; keeps race and class |
| `_selectedClass` | `CharacterCreateScreen` local | `byte?` (a `Job`, D-17) | Class tap; shows the class group's body |
| `_name` | `CharacterCreateScreen` local | `string` | Name field change |
| `_busy` | `CharacterCreateScreen` local | `bool` | Create tap and completion; gates all controls |
| `_options` | `CharacterOptionsTable` | parsed option model | Screen start |
| Character list | Server, via `RequestCharacterListAsync` | `CharacterListEntry[]` | After every successful create or delete |

**Scene interaction**

| Trigger | Target | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Action-row Create tap, or the empty-roster popup's **Create Character** (v1.3) | `LoadScene("CharacterCreate")` | Button locked for the frame | Creation scene opens | Scene missing → status "Character creation unavailable", stay put |
| Empty-roster popup's **Back to Servers** (v1.3) | `ShowServers` | — | Popup closes; server selection shows | — |
| Action-row Delete tap | Opens `DeleteCharacterPopup` for the selected character | — | Modal names the character; its Delete is non-interactable | No character selected → the button is non-interactable, nothing opens |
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
// CreateCharacterRequestPacket  (37 bytes; v1.3 adds Sex, D-16)
{ "Slot": "byte", "Faction": "byte", "Race": "byte  // Family",
  "Sex": "byte  // 0 male, 1 female", "Class": "byte  // Job",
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
| `CreateCharacterAsync(byte slot, byte faction, byte race, byte sex, byte charClass, string name)` | New (v1.3: + `sex`) | `Task<CreateCharacterResult>` | `SendAndWait`, as `RequestCharacterListAsync` `:129-138` |
| `DeleteCharacterAsync(uint)` | New | `Task<DeleteCharacterResult>` | `SendAndWait`, as `EnterCharacterAsync` `:141-160` |

An unanswered request resolves to `Unreachable` on the existing timeout; no new timeout mechanism is introduced.

### Data

**`Assets/Resources/Game/character-options.json`** (new) — loaded by `CharacterOptionsTable`, mirroring `OpcodeTable.LoadFromResources()`. **v1.3 (D-17):** the ids are the server's own.

```jsonc
{
  "factions": [
    { "id": 0, "name": "Light", "races": [0, 1] },
    { "id": 1, "name": "Fury",  "races": [2, 3] }
  ],
  "races": [                                   // id = Chars.Family
    { "id": 0, "name": "Human",    "classes": [0, 1, 5] },
    { "id": 1, "name": "Elf",      "classes": [2, 3, 4] },
    { "id": 2, "name": "Vail",     "classes": [2, 4, 5] },
    { "id": 3, "name": "Deatheye", "classes": [0, 1, 3] }
  ],
  "classes": [0, 1, 2, 3, 4, 5],               // id = Chars.Job; names from RosterFields.ClassName(job, family)
  "sexes": [
    { "id": 0, "name": "Male" },
    { "id": 1, "name": "Female" }
  ],
  "provisional": true
}
```

> **v1.3 (D-17): the ids and the matrix are the server's own.** They come from the merged reference in `tools/DevServer/dev_characters.sql` (T00017), whose creation script refuses any race / class pair that `PS_GameDefs.dbo.BaseGearsDefs` lacks. The 16 dais bodies match them: each race has exactly the class groups its classes need.
>
> | Race | Classes (Light / Fury names) |
> | --- | --- |
> | Human (0) | Fighter 0, Defender 1, Priest 5 |
> | Elf (1) | Ranger 2, Archer 3, Mage 4 |
> | Vail (2) | Assassin 2, Pagan 4, Oracle 5 |
> | Deatheye (3) | Warrior 0, Guardian 1, Hunter 3 |
>
> v1.0's provisional ids (races 1 – 4, classes 1 – 4, and a matrix giving Human and Vail Fighter / Defender) are replaced. `"provisional": true` stays only because the wire layout is still Q-02.
>
> **v1.2:** the faction ids are `0` (Light) and `1` (Fury), equal to T00018's `AccountFaction` and the server's `UserMaxGrow.Country` (T00018 A-02).

**Validation on load:**
- every race id a faction lists exists;
- every class id a race lists is in `classes` and is a `Job` 0 – 5;
- each race belongs to exactly one faction;
- `sexes` holds `0` and `1`.

A failure throws at load with the offending id named (FR-02). (v1.3: the v1.0 `prefab` field and its check are gone with D-14.)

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
| AC-01 | FR-01 | A logged-in account with 0 characters on the selected realm | `ShowCharacters` renders | `EmptyRosterPopup` is open with its primary button labelled "Create Character" and its secondary button active and labelled "Back to Servers"; `CharacterActionsView.Create.interactable == true`; `CharacterActionsView.Delete.interactable == false`; `StatusText.text == "No characters"` *(v1.3)* |
| AC-02 | FR-01 | A logged-in account with 3 characters | `ShowCharacters` renders, then the action row's **Create** is tapped | **Create** was interactable, scene `CharacterCreate` loads, and no `GameObject` named `Character_Create` exists in the roster |
| AC-03 | FR-02 | The shipped `character-options.json` and `GameClient.AccountFaction == 0` (Light) | The creation screen starts | No faction row exists; the race row shows exactly Human (0) and Elf (1); with `AccountFaction == 1` it shows exactly Vail (2) and Deatheye (3) *(v1.2; ids v1.3)* |
| AC-04 | FR-02 | Race Human (0) selected; then race Vail (2) | The class row renders | Human shows exactly Fighter (0), Defender (1), Priest (5); Vail shows exactly Assassin (2), Pagan (4), Oracle (5), labelled by `RosterFields.ClassName` *(v1.3)* |
| AC-05 | FR-03 | The creation screen, a graphics device present, Female selected, race Elf (1) and no class | Race Vail (2) is tapped, then class Pagan (4) | After the race tap the active dais body is Vail's first female body; after the class tap it is the Vail female Mage-group body (`viwm`); exactly one body is active each time; `previewCamera.enabled == true` *(v1.3)* |
| AC-06 | FR-03, NFR-03 | The creation screen | 20 switches across race, gender and class are performed | Exactly 1 dais body is active; the scene's root `GameObject` count is unchanged (nothing instantiated) *(v1.3)* |
| AC-07 | FR-04, FR-09 | `GameClient.AccountFaction == 1` (Fury); race Vail (2), Female, class Oracle (5), name `Testchar` | **Create** is tapped | Exactly one `CreateCharacterRequest` frame is sent carrying `Faction == 1`, `Race == 2`, `Sex == 1`, `Class == 5` and `Name == "Testchar"` *(v1.2; Sex v1.3)* |
| AC-08 | FR-04 | The fake server answers `CreateCharacterResultCode.Ok` with `CharacterId = 7` | The response arrives | The client loads scene `CharacterSelect` and issues a `CharacterListRequest`; it does not add the character locally |
| AC-09 | FR-04 | The fake server answers `SlotFull` | The response arrives | `StatusText.text == "No free character slot"` and the screen leaves the busy state |
| AC-10 | FR-01, FR-05 | A character named `Aeloria` in the list and selected | The action row's **Delete** is tapped | A `DeleteCharacterPopup` opens naming `Aeloria` with its confirm button non-interactable |
| AC-11 | FR-05 | The delete modal for `Aeloria` is open | `aeloria` (lower case) is typed | The confirm button stays non-interactable |
| AC-12 | FR-05 | The delete modal for `Aeloria` is open and `Aeloria` is typed exactly | Confirm is tapped and the server answers `Ok` | Exactly one `DeleteCharacterRequest` with that character's id is sent, then a `CharacterListRequest` |
| AC-13 | FR-06 | The creation screen with race and class selected | The name `ab` is entered | The Create button is non-interactable |
| AC-14 | FR-06 | The creation screen | `Test Char!` is entered | The Create button is non-interactable, and the field holds at most 16 characters |
| AC-15 | FR-06 | A name passing client validation, server answers `NameTaken` | The response arrives | `StatusText.text == "That name is taken"`, the name field keeps its text, and controls unlock |
| AC-16 | FR-02, FR-07, SC-06 | `opcodes.json` with the 4 new names removed | `OpcodeTable.LoadFromResources()` runs | It throws `InvalidOperationException` naming the first missing opcode |
| AC-17 | FR-07, FR-09 | A `CreateCharacterRequestPacket` with `Slot=0, Faction=0, Race=1, Sex=1, Class=4, Name="Testchar"` | Written then read back | Every field equals its original value and the frame is 37 bytes *(v1.3)* |
| AC-18 | FR-07 | A `CreateCharacterResponsePacket` payload truncated to 4 bytes | `TryRead` runs | It returns `false` and no exception escapes |
| AC-19 | FR-08 | `FakeShaiyaServer` with an empty character list | A create (race 0, sex 1, class 5, name `Hero`) succeeds, then `CharacterListRequest` is sent | The list contains exactly 1 entry: name `Hero`, `Family == 0`, `Sex == 1`, `Job == 5` *(v1.3)* |
| AC-20 | FR-08 | `EmbeddedDemoServer` in Editor Play Mode | A character is created, then deleted | The demo list reflects both changes without a restart |
| AC-21 | FR-03, NFR-02, SC-03 | The creation screen with a dais body shown | 300 frames elapse with no input | GC allocation is 0 B and the frame rate is ≥ 55 FPS *(dais, v1.3)* |
| AC-22 | FR-02, SC-05 | The shipped `character-options.json` | Every faction → race → class path is enumerated for both account factions | The paths are exactly D-17's 12 pairs (Human 0/1/5, Elf 2/3/4, Vail 2/4/5, Deatheye 0/1/3); 0 others *(v1.3)* |
| AC-23 | NFR-05 | The creation screen with a valid selection | **Create** is tapped twice within one frame | Exactly 1 `CreateCharacterRequest` is sent |
| AC-24 | NFR-01 | A `CreateCharacterResponse` with `Result = 99` (undefined) | The response arrives | The client treats it as a generic failure, shows "Character creation failed", and does not enter the world |
| AC-25 | FR-02 | `Assets/Resources/Game/character-options.json` absent | The creation screen starts | `InvalidOperationException` is thrown with message `"Missing Resources/Game/character-options.json"`, and the screen shows "Character options unavailable" |
| AC-26 | SC-07 | The repository at the end of implementation | Unity EditMode and PlayMode suites run | 100% pass, 0 new compiler warnings from project scripts |
| AC-27 | FR-02 | `GameClient.AccountFaction == null` (the scene opened without T00018's step) | The creation screen starts | No race or class option is shown; `StatusText.text == "Choose a faction first"`; Create non-interactable; Back interactable (v1.2) |
| AC-28 | FR-01 | 0 characters; the empty-roster popup open | Its **Create Character** button is clicked | Scene `CharacterCreate` is requested through `NetworkSessionManager`'s `LoadScene` seam *(v1.3)* |
| AC-29 | FR-01 | 0 characters; the empty-roster popup open | Its **Back to Servers** (secondary) button is clicked | The popup is closed and server selection shows, one row per server; `previewCamera.enabled == false` (T00017 AC-19's result, now on the secondary, D-15) *(v1.3)* |
| AC-30 | FR-01 | 3 characters, character 1 selected | `EnterAsync` is sent and not yet answered | `Create` and `Delete` are non-interactable; after the answer, `Create` is interactable and `Delete` is interactable again for the selected character *(v1.3)* |
| AC-31 | FR-09, FR-02 | The creation screen opens | — then **Female** is tapped with race Human (0) and class Priest (5) selected | On open the gender row shows exactly Male and Female with Male selected; after the tap Female is selected, race and class are unchanged, and the active dais body is the Human female Mage-group body (`huwm`) *(v1.3)* |
| AC-32 | FR-03 | `Assets/Scenes/CharacterCreate.unity` | Its roots are inspected | Exactly one `CharacterDaisPreview` whose camera targets `CharacterPreview.renderTexture` with culling mask `1 << 8`; 16 bodies under its `Models`, all inactive and on layer 8; no type named `CharacterPreviewStage` exists in `Assets/Scripts` *(v1.3)* |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Name too short, too long, non-alphanumeric, or rejected by the server | Create button disabled before send; after send, the mapped message in the status text and the field keeps its text | AC-13, AC-14, AC-15 |
| EC-02 | Empty data | `character-options.json` missing or malformed | Throw with the named cause; the screen shows "Character options unavailable" and offers only Back | AC-25 |
| EC-03 | Permission | The account has no free character slot | Server answers `SlotFull`; status reads "No free character slot". The client sends the lowest slot 0 – 9 its list leaves free (A-06) | AC-09 |
| EC-04 | Failure | Connection drops mid-create | The request resolves `Unreachable`; `HandleReturnToLogin()` runs and the session is cleared, as T00005 already does | AC-24 |
| EC-05 | Unexpected behavior | Double-tap on Create, or a duplicate response for one request | `_busy` guard admits exactly one request; a second response for a settled request is ignored | AC-23 |
| EC-06 | Unexpected behavior | Undefined result code from a newer server build | Treated as a generic failure, logged once, never as success | AC-24 |
| EC-07 | Unexpected behavior | Race, gender or class switched rapidly | Exactly one authored body active; the last selection wins; nothing loads or instantiates (D-14) | AC-06 |
| EC-08 | Empty data | The account's faction is unknown when creation opens (v1.2) | No options; "Choose a faction first"; only Back | AC-27 |
| EC-09 | Unexpected behavior | Create or Delete tapped while a request is in flight (entering, a delete, a server entry) | Both are locked with the roster's `_busy` lock and restored afterwards (v1.3) | AC-30 |

---

## 12. Testing Strategy

### Unit Testing (EditMode)

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketSerializer` create/delete structs | Round trip each struct; truncated payload; oversize name; all result codes including undefined | AC-17, AC-18, AC-24 |
| `OpcodeTable` with the new names | All 17 present; each one missing in turn throws | AC-16 |
| `CharacterOptionsTable` | The shipped file parses with D-17's ids; faction → race and race → class filters give exactly D-17's 12 pairs; `sexes` holds 0 and 1; dangling race id; class id outside 0 – 5; a race in two factions; missing file *(v1.3)* | AC-03, AC-04, AC-22, AC-25, AC-31 |
| `CharacterCreateScreen` account faction (v1.2) | Light and Fury accounts see only their races; no faction row; unknown faction shows "Choose a faction first" | AC-03, AC-27 |
| `CharacterCreateScreen` gender (v1.3) | Male selected on open; Female keeps race and class; the request carries the chosen `Sex` | AC-07, AC-31 |
| `CharacterSelectDaisBuilderTests` / `ScreenPrefabTests` (v1.3) | The builder rebuilds a probe creation scene's rig; `CharacterCreate.unity` holds the rig with 16 inactive bodies on layer 8; no `CharacterPreviewStage` type remains | AC-32 |
| `CharacterCreateScreen` validation | Names: `ab`, 17 characters, `Test Char!`, `Testchar`; button enablement per combination completeness | AC-13, AC-14 |

### Integration Testing (PlayMode, against `FakeShaiyaServer`)

| Flow | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Create from empty account | Fake server with 0 characters | One request sent; list refreshed from the server; 1 entry with the created name, `Family`, `Job` and `Sex` *(v1.3)* | AC-07, AC-08, AC-19 |
| Create rejected | Fake server answers `NameTaken`, then `SlotFull` | Mapped status message; controls unlock; no scene change | AC-09, AC-15 |
| Double-tap Create | Valid selection | Exactly 1 frame sent | AC-23 |
| Delete with confirmation | Fake server with 1 character | Exact-match gating; one delete frame; list refreshed | AC-10, AC-11, AC-12 |
| Empty-state entry point | Fake server with 0 characters | The popup offers Create Character and Back to Servers; its Create loads `CharacterCreate`; its Back shows the servers; action-row Create interactable, Delete not; `StatusText` `"No characters"` *(v1.3)* | AC-01, AC-28, AC-29 |
| Busy lock (v1.3) | Fake server with 3 characters, one selected | Create and Delete locked while `EnterAsync` is unanswered, restored after | AC-30 |
| Populated-state entry point | Fake server with 3 characters | Action-row Create loads `CharacterCreate`; no `Character_Create` card exists | AC-02 |
| Delete entry point | Fake server with 1 character, selected | Action-row Delete opens the modal naming it | AC-10 |
| Dais preview (`CharacterCreatePreviewTests`, v1.3) | Creation screen with a graphics device | Race, gender and class pick the matching body; 20 switches leave one body active and nothing instantiated; 0 B alloc over 300 frames | AC-05, AC-06, AC-21, AC-31 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode from `Login.unity`, demo server active | Log in → select realm → (faction screen for a new account, T00018) → the popup's **Create Character** → pick each race, both genders and each class in turn; repeat with an account of the other faction | Each pick shows that race, gender and class group's body on the dais, upright and centred, playing its select pose *(v1.3)* | AC-05, AC-20, AC-31 |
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
| `Faction`, `Race`, `Class` | `Faction` is `GameClient.AccountFaction`, never chosen on this screen (v1.2). `Race` (a `Family`) and `Class` (a `Job`) must be ids present in `character-options.json` and reachable from that faction (D-17); all sent as `byte` | `InvalidCombination` → "That combination is not available" |
| `Sex` (v1.3) | `byte`, `0` or `1` from `character-options.json`'s `sexes` (D-16) | `InvalidCombination` → "That combination is not available" |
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
- **Do not change** (from `touched-files.md` §4): `AsyncSocketClient.cs`; the internals of `PacketReader.cs` / `PacketWriter.cs` (use them, do not alter them); `IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs`; `Network/State/*`; `LoginScreen.cs`; `Assets/Scripts/UI/Cards/**` and `Assets/Scripts/Input/**`; `Assets/Scripts/Formats/**`; `Assets/Editor/AssetPipeline/**` **except `CharacterSelectDaisBuilder.cs`** (v1.3, D-14); `CharacterDaisPreview.cs` and `WeaponMount.cs` (reused as T00017 left them); `T00006/**`; this folder's `investigation.md`; `ROADMAP.md`; `Server Files/**`, `Database/**`, `Shaiya Core Client/**`, `Tools/**`; `Library/`, `Temp/`, `obj/`, `Logs/`.
- **Known pitfalls:**
  - Adding a name to `OpcodeNames.All` without adding its value to `opcodes.json` throws at **load**, breaking every network test at once (`OpcodeTable.cs:62-66`). Change both in the same task.
  - `EmptyCharacterList_ShowsNoCharacters()` (`Assets/Tests/PlayMode/Network/LoginFlowTests.cs:110` as of 2026-11-04) asserts `"No characters"`; it must keep passing, not be deleted.
  - `LoginAndCharacterSelectScenes_OpenAndCarryTheirScreenComponents()` (`Assets/Tests/EditMode/Network/OpcodeTableTests.cs:78`) enumerates scenes; a third scene must be added to the build settings or it fails.
  - `PacketSerializer` is hand-written and AOT-safe by decision (T00005 D-08): no reflection, no LINQ, no `JsonUtility` on the hot path.
  - ~~`ClearRows()` and its `EmptyCard` name check govern teardown~~ — v1.1: retired with T00005's refactor; the roster is `CharacterSelectionView.ShowSlots` / `ClearSlots`, and FR-01 adds no card to it.
  - ~~The character prefabs carry the open animation defect from T00004~~ — fixed on 2026-11-05 (`AnimationBasePoseTests`); MT-01 is still the visual gate.
  - **The branch predates the editor-first refactor (v1.1).** `origin/T00007` builds its screen and modal with `ScreenUi`, which T00005's refactor removed, so the branch does not compile on top of it. The network, data and preview-stage work carry over unchanged; the UI is re-authored as the §8 prefabs (D-12).
  - ~~**Name collision.**~~ Resolved (v1.3): `CharacterPreviewStage` is retired in favour of T00017's `CharacterDaisPreview` (D-14).
  - **T00017's empty-roster test (v1.3, D-15).** `ScreenPrefabRuntimeTests.TheEmptyRoster_OpensThePopup_WhoseButtonReturnsToTheServers` clicks the popup's **primary** button to return to the servers. After D-15 the primary is Create Character, so that test moves to the secondary, and T00017 AC-19's "its primary button" now reads "its secondary button".
  - **Name rules differ (v1.3).** T00005's rename accepts 1 – 30 letters and digits (`CharacterSelectScreen.ValidateName`, `NameMaxLength = 30`). Creation accepts 3 – 16 (FR-06). Both are presentation; the server decides (Q-04). Keep them separate until Q-04 is answered.
  - **No slot field (v1.3).** `CharacterListEntry` carries no slot (T00005 D-09), so the client infers the free slot from list order (A-06). A server with gaps after a delete may answer `SlotFull` (EC-03, Q-05).
  - **Context map row now wrong (v1.3).** `touched-files.md` lists `Assets/Editor/AssetPipeline/**` as Do NOT touch. D-14 extends `CharacterSelectDaisBuilder.cs` there. This spec's list is the current one; `/webkit-context T00007` refreshes the map.
  - **Version (v1.3).** `origin/T00007`'s TASK-16 set 0.7.0, which `main` has since shipped (T00005). The next `/webkit-implement` run recomputes from `main`'s 0.8.0 (T00017) to **0.9.0**, per `conditional/versioning.md`.
- **Cross-ticket order (v1.1; updated v1.3):**
  - T00005's refactor and T00017 (the action row, the roster, the dais) are merged into `main` (PRs #8 – #10, 0.8.0).
  - **T00018 is built next** (owner, 2026-11-06), then merged into `main`.
  - Then `main` is merged into `T00007` (plan §9 step 0), and this ticket's work continues.
- **Config / environment:** One new resource, `Assets/Resources/Game/character-options.json`. No new env keys. `Assets/Scenes/CharacterCreate.unity` must be registered in Build Settings.
- **Deployment / rollback:** Client-only; ships with the next build. Rollback is reverting the branch — no migration, no server change, no data to undo. The provisional opcode values are inert until a server answers them.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | The server assigns starting stats, equipment, position and appearance defaults on creation; the client sends faction, race, gender (v1.3), class, slot and name | The create packet needs more fields; `PacketSerializer` and `CharacterCreateScreen` gain them — contained, since the layout is one struct | Partly evidenced (v1.3): the server's `usp_Create_Char_R` takes `Family`, `Job`, `Sex`, `Slot`, `CharName`, plus `Hair`, `Face`, `Size` and `Grow` (`tools/DevServer/seed_admin1_roster.sql:89-91`), which the client leaves at their defaults; the wire layout is still Q-02 |
| A-02 | A created character is visible to the very next `CharacterListRequest` on the same connection, with no reconnect | FR-04's refresh shows a stale list; a short retry or a reconnect is needed after create | Unconfirmed — Q-01 |
| ~~A-03~~ | ~~The four built prefabs are acceptable as previews for their races at this stage~~ | — | Superseded by D-14 (v1.3): the preview shows the 16 `_Dais` bodies T00017 already uses |
| ~~A-04~~ | ~~`CharacterListEntry` (`Id`, `Name`, `Level`) is enough for the list after creation~~ | — | Superseded (v1.3): T00005 merged the list's `Family`, `Job`, `Map`, online time, kills, weapon and `Sex` (T00005 D-09, provisional), so a created character shows its class card and its body on the roster |
| ~~A-05~~ | ~~The parked animation rest-pose defect does not block the preview~~ | — | Resolved (v1.3): the base-pose defect was fixed on 2026-11-05 in T00017's work (`AnimationBasePoseTests`) |
| A-06 | Slot indices are 0-based, 0 – 9 for the client's ten-slot roster (T00017 D-15), and the server validates them; the client sends the lowest index its list leaves free. The list carries no slot field, so the client infers slots from list order (v1.3) | Creation fails with `SlotFull` on a valid account when the server's slots have gaps; the slot then becomes server-chosen, or the list gains a slot field | Unconfirmed — Q-05 |
| A-07 | T00017 is merged before this ticket's FR-01 work starts, so `CharacterActionsView.Create` and `.Delete` exist on the action row | FR-01 has no buttons to wire; plan TASK-19 waits | **Confirmed (v1.3):** T00017 merged into `main` on 2026-11-06 (shaiya-mobile PR #10, 0.8.0); `Create` and `Delete` are authored and disabled through `UnimplementedActions()` |
| A-08 | T00018 is merged before plan TASK-20, so `GameClient.AccountFaction` exists and the player has chosen a faction before reaching creation | Creation has no faction to filter by; TASK-20 waits | Unconfirmed — T00018 spec v1.0 Draft, 0/11 tasks. Owner, 2026-11-06: **T00018 is built before this ticket** |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | v1 offers race → class → name only (v1.2 dropped the faction step); no gender, face, hair or height. **Amended by D-16 (v1.3): gender is in; face, hair and height stay out** | Gender variants (8 prefabs); full appearance (gender + 7 faces + 8 hairs per race) | At the time the pipeline built one body per race; offering choices with no art shows the wrong model. Requester's decision, 2026-11-01. The 16 `_Dais` bodies since cover gender, but no face, hair or height art exists |
| D-02 | Opcode values and field order are provisional, marked in `opcodes.json`, and the client is built and tested against `FakeShaiyaServer` | Block the ticket on a live packet capture; reverse-engineer `ps_dbAgent.exe` first | Exactly T00005 D-09: the wire format is data, not code, so the capture later is a JSON edit with no recompile. ~90% of this ticket is independent of the real values. Requester's decision, 2026-11-01 |
| D-03 | Create **and** delete are both in scope | Create only | One shared contract, one screen, one test file; without delete a full test account is a dead end again. Requester's decision, 2026-11-01 |
| D-04 | Faction, race and class come from `Assets/Resources/Game/character-options.json` | Tables in `gamedefs.db` via the T00001 extractor; hard-coded C# constants | Mirrors the established `opcodes.json` pattern (T00005 D-09); corrections ship without a recompile or MSSQL. Requester's decision, 2026-11-01 |
| D-05 | Creation lives in its own scene, `CharacterCreate.unity`, loaded by name as `Login` and `CharacterSelect` are | A panel inside `CharacterSelect.unity` | The preview needs its own camera and lighting; one screen script per scene is the established pattern (`NetworkSessionManager.cs:40,49`), and the scene-loading seam is already test-covered |
| D-06 | The preview renders the prefab directly to a dedicated scene camera. **Superseded by D-14 (v1.3)** | Render to a `RenderTexture` composited into the UI | At the time no `RenderTexture` existed in the project; T00017's dais (D-04 there) now proves that path on mobile |
| D-07 | Client-side name rules (3–16, alphanumeric) gate the button only; the server's rejection is shown verbatim | Client-only validation; server-only validation | Saves an obvious round trip without the client inventing a rule the server does not have (`core/security-baseline.md`: authorize and validate on the server) |
| D-08 | The new character enters the UI only via `RequestCharacterListAsync`, never synthesised from the create response | Append the created character locally from the response fields | Server authority (`conditional/mobile-game.md` §2.C); a local append diverges the moment the server adjusts anything |
| D-09 | Delete is gated by typing the character's exact name | A plain Yes/No confirm; a hold-to-confirm | Deletion is unrecoverable and Delete sits on the thumb-reachable action row (v1.1); exact-match typing is the strongest guard available without a server-side undo |
| D-10 | New opcodes continue the character block upward (775–778) | Reuse the ROADMAP's `0x0102`/`0x0103` | The ROADMAP figures contradict the client's own family (`LoginRequest = 513 = 0x0201`, character block 771–774) and are unverified; a consistent provisional block is clearer to replace than a mismatched one |
| D-11 | Creation and deletion start from the Create and Delete buttons on Character Select's action row (T00017) | v1.0's empty card with **Create Character**, trailing **+ Create** card, and long-press delete | Owner decision, 2026-11-04, for the Figma redesign (T00017 D-02). One place for both actions, matching the design; Delete acts on the selected slot |
| D-12 | The creation screen and the delete modal are authored prefabs bound by `[SerializeField]` (T00005 D-16); only data-driven option buttons are instantiated | Keep the `ScreenUi` builders from v1.0 | `ScreenUi` no longer exists after T00005's refactor, and `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` rejects UI built in code |
| D-13 | Creation has no faction step. It offers the races of `GameClient.AccountFaction` and sends that faction in `CreateCharacterRequest.Faction`. `character-options.json`'s faction ids become `0` / `1` | Keep the faction row, locked to the account's faction | Owner decision, 2026-11-04 (T00018 D-02). The faction belongs to the account on each server (`PS_GameData.dbo.UserMaxGrow.Country`) and is chosen right after server selection (T00018) |
| D-14 | **The creation preview reuses T00017's dais** (v1.3):
- the scene authors a `CharacterDaisPreview` rig with the 16 slim `_Dais` bodies, rebuilt by `CharacterSelectDaisBuilder` for `CharacterCreate.unity`;
- the screen calls `Show(race, 0, sex, job)` on every choice;
- `CharacterPreviewStage` is retired. | Keep `CharacterPreviewStage`, instantiating full race prefabs by name | Reuse before create (`system-awareness.md` §3):
- the dais already picks the body by race, gender and class group, plays the select pose, and stays hidden without a GPU;
- its bodies are scene instances, which a player build keeps. `CharacterPreviewStage` loaded prefabs through `AssetDatabase` / `Resources.Load("Prefabs/…")`, which resolve nothing in a player;
- full prefabs drag in every clip a race owns (T00017 measured 522 MB for 16), the slim bodies two. |
| D-15 | **The empty-roster popup offers Create Character (primary) and Back to Servers (secondary)** (v1.3). Supersedes T00017 FR-08's single "Back to Servers" primary | The popup closes to reveal the roster's Create; an empty account skips the roster and opens creation | Owner decision, 2026-11-06. The popup now draws over the roster (T00017 verify v2 #1), so the action-row Create is unreachable while it is open; one tap into creation, and the way back stays |
| D-16 | **Creation offers male / female** (v1.3): the gender row, the body on the dais, and `CreateCharacterRequest.Sex`. Male is selected when the screen opens | Keep D-01's no-gender rule (every new character the server's default sex) | Owner decision, 2026-11-06. The pipeline now builds both genders' bodies, the roster's dais shows each character's sex, and the server's create procedure takes `Sex` |
| D-17 | **The options use the server's own ids** (v1.3), and the race → class matrix is the server's:
- a race is its `Family` (0 – 3), a class its `Job` (0 – 5), a gender its `Sex` (0 / 1);
- the matrix: Human 0 / 1 / 5, Elf 2 / 3 / 4, Vail 2 / 4 / 5, Deatheye 0 / 1 / 3;
- class names come from `RosterFields.ClassName`. | Keep v1.0's provisional ids (races 1 – 4, classes 1 – 4) | The merged reference in `tools/DevServer/dev_characters.sql` lists them, and its creation script refuses any pair `PS_GameDefs.dbo.BaseGearsDefs` lacks. T00005's character list and T00017's dais already speak `Family` / `Job` / `Sex`; a second id scheme would need a mapping layer. Answers Q-03 |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | What are the real opcode values for character create and delete on this server build? | Requester / packet capture | Live-server use only; MT-05. Does not block implementation (D-02) |
| Q-02 | What is the real create-packet field order and width? (v1.3: the server's create procedure takes `Family`, `Job`, `Sex`, `Slot`, `CharName`, `Hair`, `Face`, `Size` and `Grow`, so the fields are known; their order and width on the wire are not) | Requester / packet capture | §8 packet structs; MT-05 |
| ~~Q-03~~ | ~~What are the real faction, race and class ids and the valid combination matrix?~~ **Answered 2026-11-06 by D-17** (`dev_characters.sql`, checked against `PS_GameDefs.dbo.BaseGearsDefs`) | — | Nothing |
| Q-04 | What are the server's own name rules (length, character set, uniqueness, profanity) and the exact codes it returns? | Requester / server config | FR-06 message mapping; the client rules in D-07 are a safe subset until answered |
| Q-05 | How many character slots does an account have, and does the server choose the slot or accept the client's (A-06)? (v1.3: the client's roster holds 10, T00017 D-15; the list carries no slot field) | Requester / server config | FR-04 `Slot` field; EC-03 |

> **Status is `Draft` while Q-01, Q-02, Q-04 and Q-05 are open** (Q-03 answered by D-17, v1.3). By D-02 none of them blocks implementation: every task is built and tested against `FakeShaiyaServer`, and each answer lands in `opcodes.json`, `character-options.json`, or one struct's field order. Status moves to `Approved` when the four are answered.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-01 | Initial | Created specification | — | All |
| 1.1 | 2026-11-04 | Major | Entry points moved to T00017's action-row Create and Delete. The empty card, "+ Create" card and long-press are retired (D-11). The UI is re-authored as editor-first prefabs (D-12); A-07 added | **Reason:** owner decision for the Figma redesign (T00017 D-02); T00005's refactor retired `ScreenUi`. **Impact:** FR-01, Flows 1–3 (entry steps), AC-01, AC-02, AC-10, NFR-04, MT-01 and D-09's wording changed. Plan rev 2 adds TASK-17 (port the creation screen), TASK-18 (delete popup) and TASK-19 (wire the buttons). Ticked tasks stay as built on `origin/T00007`; network, data and preview work are unaffected | Metadata, §2, §4, §5, §6 FR-01, §7 NFR-04, §8, §10, §12, §14, §15, §16 |
| 1.2 | 2026-11-04 | Major | The faction step is removed from creation. The account's faction (T00018) filters the races and is sent in the create request. Faction ids become 0 / 1. AC-27 and EC-08 were added for an unknown faction; A-08 and D-13 were added | **Reason:** owner decision for faction selection after server selection (T00018 D-02). **Impact:** Flow 1 steps 3–4, FR-02, §8 State and Data, AC-03, AC-07, AC-13, AC-17, AC-22, MT-01 and §13 Validation changed. Plan rev 3 adds TASK-20. The built faction step (ticked TASK-09) is superseded, not edited | Metadata, §2, §4, §5, §6 FR-02, §8, §10, §11, §12, §13, §15, §16 |
| 1.3 | 2026-11-06 | Major | Reconciled with T00005 and T00017 as merged into `main` (0.8.0):
- **D-15:** the empty-roster popup offers Create Character and Back to Servers.
- **D-16:** creation offers male / female, and the request carries `Sex`. D-01 is amended.
- **D-14:** the preview reuses T00017's dais and 16 `_Dais` bodies; `CharacterPreviewStage` is retired and D-06 superseded.
- **D-17:** the options carry the server's `Family` / `Job` / `Sex` ids and race → class matrix (Q-03 answered).
- **Assumptions:** A-07 confirmed; A-03, A-04 and A-05 settled; A-01 and A-06 updated.
- **New:** FR-09 and AC-28 – AC-32. | **Reason:** the owner's decisions of 2026-11-06 (popup Create, gender, T00018 first), and the merged tickets' facts. T00017's popup now draws over the roster, the pipeline builds both genders, and the dev reference verifies the ids.
**Impact:**
- **Rewritten:** FR-01 – FR-04 and FR-08; AC-01, AC-03 – AC-07, AC-17, AC-19, AC-21 and AC-22; §8.
- **Plan rev 4:** adds TASK-21 – TASK-24 and edits unticked TASK-15, TASK-17, TASK-19 and TASK-20.
- **Ticked tasks** stay as built on `origin/T00007`; TASK-08's stage and TASK-02's ids are superseded.
- **Version:** recomputed to 0.9.0 on the next implement run. | Metadata, §1 – §8, §10 – §16 |
