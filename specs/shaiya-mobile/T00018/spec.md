# Feature Specification — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00018 |
| Feature Name | Faction Selection (Alliance of Light / Union of Fury) |
| Created Date | 2026-11-04 |
| Specification Version | 1.0 |
| Status | Draft |

> Stakeholder request, 2026-11-04 (translated from Cebuano): "Faction selection for AOL and UOF is still missing. When you create a new account, after login and server selection, it should go straight to faction selection, AOL or UOF, before Character Select, to create a character if there is none yet." Three owner decisions were taken by question the same day (D-01, D-02, D-03).

---

## 1. Overview

- **What is being built:** a faction step between server selection and Character Select. On entering a server, the client asks the server for the account's faction there. With none, the player chooses **Alliance of Light** or **Union of Fury** before reaching the roster. Afterwards, the roster's **Change Faction** button reopens the step while the account has no characters on that server.
- **Problem it solves:** the client goes from server entry straight to the roster (`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:214-215`) and never learns or sets the account's faction. The server keeps one faction per account per server (`PS_GameData.dbo.UserMaxGrow.Country`). Without this step, T00007's creation screen asks for a faction per character, so one account could make Light and Fury characters on the same server.
- **Why this feature exists:** the faction is the account's first choice on a server and decides which races it may create (D-02).

---

## 2. Objective

### Main Goals

1. Learn the account's faction from the server on every server entry.
2. Send an account with no faction to a faction screen before the roster.
3. Send the choice to the server and continue only on its answer (server authority).
4. Let an account with 0 characters on a server change its faction from the roster.
5. Show the account's faction on the roster's information panel.
6. Keep every wire value replaceable as data, as T00005 and T00007 do.

### Expected Outcome

A player logs in with a new account and enters a realm. "Choose your faction" shows two cards. The player taps **Union of Fury** and **Confirm**, and lands on an empty roster with **Change Faction** available. The character they then create (T00007 v1.2) can only be a Vail or a Deatheye. An account that already has a faction goes straight to its roster, exactly as today.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | A new account reaches the roster through the faction screen in one session | Server entry → choice → roster without reconnecting | `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (new) |
| SC-02 | An account with a faction never sees the faction screen on server entry | 0 faction screens shown | `CharacterSelectFactionTests` |
| SC-03 | The lookup costs one round trip per server entry | Exactly 1 `AccountFactionRequest` per entry | `CharacterSelectFactionTests` |
| SC-04 | The faction screen allocates nothing while idle | 0 B GC alloc over 120 idle frames | `CharacterSelectFactionTests` |
| SC-05 | EditMode and PlayMode suites pass | 100%, except the failures recorded before this ticket | Unity Test Runner, both suites |

---

## 3. Background and Motivation

- **Current limitation:** `SelectServerAsync` connects, then requests the character list and shows the roster (`CharacterSelectScreen.cs:184-222`). No opcode, packet or `GameClient` method carries a faction (`Assets/Resources/Network/opcodes.json` lists 13 names; `CharacterListEntry` is `Id`, `Name`, `Level` at `Assets/Scripts/Network/PacketSerializer.cs:15-19`). The roster draws a **Change Faction** button that does nothing (`CharacterActionsView.cs:16,27-31`; T00017 FR-06).
- **Server evidence** (local `shaiya-mssql` container, read-only, 2026-11-04):
  - `PS_GameData.dbo.UserMaxGrow` has `RowID int`, `ServerID tinyint`, `UserUID int`, `Country tinyint`, `MaxGrow tinyint`, `Del bit`. That is one faction per account per server.
  - `usp_Read_User_MaxGrow_R(@ServerID, @UserUID)` returns `Country, MaxGrow`. No row means the account has no faction on that server.
  - `usp_Save_Char_Country_E(@ServerID, @UserUID, @Country, @Insert)` inserts the row (with `MaxGrow = 3`) or **updates** `Country`. The server can therefore change an account's faction.
  - Both tables are empty locally, so the `Country` values themselves are unconfirmed (A-02).
- **Why this solution is needed:** the faction gates race choice (T00007) and is the game's first decision on a server. The redesigned roster (T00017) already has the button for changing it.

---

## 4. Scope

### Included

- `AccountFactionRequest` / `AccountFactionResponse` and `SelectFactionRequest` / `SelectFactionResponse`: opcodes (provisional), packet structs and `GameClient` methods, with the session's last known faction cached on `GameClient`.
- A faction panel (`FactionSelectionUI.prefab`, new) inside Character Select, shown after server entry when the account has no faction.
- `CharacterSelectScreen` routing: server entry → faction lookup → faction panel or roster.
- **Change Faction** on the roster, interactable only while the account has 0 characters on the server.
- The account's faction on the roster's information panel.
- Faction branches in `FakeShaiyaServer` (tests) and `EmbeddedDemoServer` (Editor), where the `normal1` – `normal5` demo accounts start as new accounts.

### Not Included

- **Race, class and name choice** — T00007. Its faction step is removed by T00007 spec v1.2 (D-02).
- **Game mode (`MaxGrow`: Easy / Normal / Hard / Ultimate)** — the server stores it beside the faction, but no requirement asks for it.
- **Changing faction while characters exist** — refused on the client (D-01). The server's own rule is Q-03.
- **Final emblem art and a Figma frame for this screen** — Q-01; the emblems stay hidden until delivered (D-10).
- **Real opcode values and field layout** — provisional, as in T00005 D-09 and T00007 D-02; Q-02.
- **Any server or database change** — `ps_game.exe` and its stored procedures are used as they are; the client opens no database connection.
- **A confirmation popup** — tapping a card selects and **Confirm** sends (D-09).

---

## 5. User Flow

### Flow 1 — New account, first visit to a server (Player)

**Entry point:** `Assets/Scenes/CharacterSelect.unity`, server list, after login.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps a server's **Enter** | `SelectServerAsync` connects (`ConnectAsync`), then calls `RequestAccountFactionAsync` | Status reads "Entering server..." |
| 2 | — | The response says the account has no faction. The server card and the roster are hidden, and the faction panel is shown | "Choose your faction" with the **Alliance of Light** and **Union of Fury** cards; neither selected; **Confirm** non-interactable on its bronze plate |
| 3 | Taps a card | That card's selected outline turns on and the other's turns off | **Confirm** becomes interactable on its gold plate |
| 4 | Taps **Confirm** | `SelectFactionAsync(faction)` sends the choice. Cards, **Confirm** and **Back** lock | Status reads "Joining faction..." |
| 5 | — | The server answers `Ok`; the client requests the character list and shows the roster | The roster shows (empty for a new account, T00017 FR-08); **Change Faction** is interactable |

**Failure paths:**

- **Step 1, lookup unanswered or malformed:** the server list is shown with "Cannot reach server" (`LoginMessages.Unreachable`) (EC-04, EC-08).
- **Step 4, `InvalidFaction`:** the panel stays, its controls unlock, and the status reads "That faction is not available" (EC-06).
- **Step 4, undefined result code:** the panel stays, controls unlock, and the status reads "Faction selection failed" (EC-07).
- **Step 4, no answer:** the server list is shown with "Cannot reach server" (EC-04).
- **Step 4, double tap:** the busy guard sends exactly one request (EC-05).
- **Step 2 – 3, Back:** the server list is shown and nothing is sent (EC-09).

### Flow 2 — Account with a faction (Player)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps a server's **Enter** | Connects, then `RequestAccountFactionAsync` returns the account's faction | Status reads "Entering server..." |
| 2 | — | Requests the character list and shows the roster; the faction panel is never shown | The roster, as today, with the faction on the information panel (FR-06) |

### Flow 3 — Change faction with no characters (Player)

**Entry point:** the roster, account with a faction and 0 characters on this server.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps **Change Faction** | The roster is hidden and the faction panel opens with the current faction selected | **Confirm** non-interactable while the selection equals the current faction |
| 2 | Taps the other card | Selection moves | **Confirm** interactable |
| 3 | Taps **Confirm** | As Flow 1 steps 4 – 5 | The roster shows; the information panel names the new faction |

**Failure paths:**

- **Step 1 – 2, Back:** the roster is shown unchanged and nothing is sent (EC-09).
- **Step 3, `HasCharacters`:** the roster is shown with "Delete your characters on this server to change faction" (EC-03).
- **Other failures:** as Flow 1.

---

## 6. Functional Requirements

### FR-01 — Faction lookup on server entry

- **Requirement ID:** FR-01
- **Description:** After a successful `ConnectAsync`, the client must ask the server for the account's faction on that server before requesting the character list.
- **Expected Behavior:**
  - **Request.** `GameClient.RequestAccountFactionAsync()` (new) sends `AccountFactionRequest` (empty payload) and awaits `AccountFactionResponse`, following `RequestCharacterListAsync`'s `SendAndWait` pattern (`GameClient.cs:129-138`).
  - **Result.** On a parsed answer it returns `true` and sets `GameClient.AccountFaction` (`AccountFaction?`; `null` = no faction).
  - **Failure.** An unanswered request or a malformed payload returns `false` and leaves `AccountFaction` unchanged.
  - **Count.** Exactly one lookup per server entry.
- **Verified by:** AC-01, AC-02, AC-13, AC-14

### FR-02 — Routing after the lookup

- **Requirement ID:** FR-02
- **Description:** The lookup decides where the player goes.
- **Expected Behavior:** `AccountFaction == null` → the faction panel (Flow 1); the character list is **not** requested yet. A faction → the character list, then the roster (Flow 2). A failed lookup → the server list with "Cannot reach server".
- **Verified by:** AC-01, AC-02, AC-13

### FR-03 — Faction panel

- **Requirement ID:** FR-03
- **Description:** A full-screen panel inside Character Select where the player picks one of the two factions.
- **Expected Behavior:**
  - **Content.** Title "Choose your faction"; two authored cards (D-08):
    - **Alliance of Light**, races "Human · Elf";
    - **Union of Fury**, races "Vail · Deatheye".
  - **Selection.** Tapping a card selects it (outline on) and deselects the other.
  - **Confirm.** Interactable only when a card is selected and differs from the current faction (first visit: no current faction). It uses `PlateButton`: bronze `TA_2D_Btn_Bronze_Pressed` when not interactable, gold `TA_2D_Btn_Gold_Ready` when interactable.
  - **Back.** Returns to where the panel was opened from: the server list (Flow 1) or the roster (Flow 3).
  - **Status.** A status line shows "Joining faction..." and the FR-04 messages.
  - **Hidden.** The roster and its dais preview (T00017 FR-05) are hidden while the panel is shown.
  - **Emblems.** Each card has an emblem `Image` that stays inactive until Q-01's art arrives (D-10).
- **Verified by:** AC-03, AC-15, AC-18, AC-19, AC-22, AC-23

### FR-04 — Submitting the choice

- **Requirement ID:** FR-04
- **Description:** Confirm sends the choice; only the server's answer changes the faction.
- **Expected Behavior:**
  - **Request.** `GameClient.SelectFactionAsync(AccountFaction faction)` (new) sends `SelectFactionRequest` and returns `SelectFactionResult` (new).
  - **Busy.** While it runs, the busy guard locks the cards, Confirm and Back.
  - **`Ok`.** `GameClient.AccountFaction` takes the response's faction; the client requests the character list and shows the roster.
  - **`InvalidFaction`.** "That faction is not available"; the panel stays and unlocks.
  - **`HasCharacters`.** The roster is shown with "Delete your characters on this server to change faction".
  - **Undefined result code.** "Faction selection failed"; the panel stays and unlocks.
  - **`Unreachable`.** The server list with "Cannot reach server".
  - **Server authority.** The client never sets the faction from its own choice (D-07).
- **Verified by:** AC-04, AC-05, AC-09, AC-10, AC-11, AC-12, AC-13

### FR-05 — Change Faction on the roster

- **Requirement ID:** FR-05
- **Description:** The roster's **Change Faction** (`CharacterActionsView.ChangeFaction`) reopens the faction panel while the account has no characters on the server (D-01).
- **Expected Behavior:**
  - **Interactable.** Exactly when the character list is empty and the screen is not busy; non-interactable with 1 or more characters.
  - **Tap.** Opens the panel with the current faction selected (Flow 3).
  - **Unimplemented list.** `CharacterActionsView.UnimplementedActions()` no longer lists it.
- **Verified by:** AC-06, AC-07, AC-08

### FR-06 — Faction on the roster

- **Requirement ID:** FR-06
- **Description:** The roster's information panel names the account's faction.
- **Expected Behavior:** `CharacterProfile.Faction` is set to "Alliance of Light" or "Union of Fury" from `GameClient.AccountFaction` whenever a profile is bound. The existing label renders "Faction: Union of Fury" (`CharacterInformationView.cs:106`). With no faction known, it stays "Faction: —" (`CharacterProfile.Placeholder`).
- **Verified by:** AC-08, AC-20

### FR-07 — Opcodes and packets as data

- **Requirement ID:** FR-07
- **Description:** The four new opcodes load from the opcode table and the four new packets round-trip through `PacketSerializer`.
- **Expected Behavior:**
  - **Opcode names.** `OpcodeNames` gains `AccountFactionRequest`, `AccountFactionResponse`, `SelectFactionRequest` and `SelectFactionResponse`, each in `OpcodeNames.All`. A value missing from `opcodes.json` therefore throws at load (`OpcodeTable.cs:62-66`).
  - **Packets.** Hand-written readers and writers: no reflection, no LINQ, AOT-safe (T00005 D-08).
  - **Faction byte.** A reader rejects a faction byte other than 0 or 1 by returning `false`.
- **Verified by:** AC-14, AC-16, AC-17

### FR-08 — Fake servers answer the faction exchange

- **Requirement ID:** FR-08
- **Description:** The flow must run without a live server, in tests and in the Editor.
- **Expected Behavior:**
  - **`FakeShaiyaServer`** (`Assets/Tests/Shared/FakeShaiyaServer.cs`) gains:
    - `public Network.AccountFaction? Faction = Network.AccountFaction.Light`, so existing flow tests keep their roster path;
    - `public byte SelectFactionResult` (default 0 = `Ok`), stored on `Ok`;
    - `public int RequestCount(string opcodeName)`.
  - **`EmbeddedDemoServer`** (`NetworkSessionManager.cs:195`) answers both requests:
    - it remembers the account of the last successful `LoginRequest`;
    - `normal1` – `normal5` start with no faction and 0 characters;
    - every other demo account has faction Light and today's three characters;
    - a chosen faction is held in memory for the Play Mode session.
- **Verified by:** AC-05, AC-21

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | The faction comes only from the server. The client sends only a faction byte; the account is the session's (§13) | 0 faction values stored on the device (`PlayerPrefs`, files); every faction byte bounds-checked on read and before send |
| NFR-02 | Performance | One extra round trip per server entry, no polling, no per-frame work on the panel | 1 `AccountFactionRequest` per entry (SC-03); 0 B GC alloc over 120 idle frames (SC-04) |
| NFR-03 | Scalability | Two factions are fixed by the game; the panel's cards are authored, and no list grows with data | Exactly 2 cards; no instantiation in `FactionSelectionView` |
| NFR-04 | Maintainability | Editor-first (T00005 D-16): the panel is a prefab, its script binds `[SerializeField]`s and builds no UI. Wire values are data | `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` and `EveryInspectorReference_IsWired` green with the new script and prefab |
| NFR-05 | Reliability | A double tap, a dropped connection, or an unknown result never sends two requests or leaves the panel locked | Exactly 1 `SelectFactionRequest` per Confirm (AC-12); controls unlock after every non-`Ok` result except `Unreachable` and `HasCharacters`, which leave the panel (AC-10, AC-11) |
| NFR-06 | Usability | Touch targets meet `mobile-game.md` §2.B inside the safe area | Cards, Confirm and Back ≥ 126 × 126 units (48 dp); gaps ≥ 21 units (8 dp); `ScreenTouchTargetTests` green for the panel |

---

## 8. Technical Design

### Architecture

- **Where it fits:** the Character Select scene, between server entry and the roster. Server-authoritative: the client asks and presents (`conditional/mobile-game.md` §2.C).
- **Pattern followed:**
  - the T00005 / T00007 screen + client + packet triplet: `CharacterSelectScreen` with `GameClient` and `PacketSerializer`;
  - the editor-first view pattern: `CharacterSelectionView` / `ServerConfigPopup`, prefabs bound by `[SerializeField]`.

| Component | Status | Path |
| --- | --- | --- |
| `CharacterSelectScreen` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` |
| `FactionSelectionView` | New | `Assets/Scripts/UI/Screens/FactionSelectionView.cs` |
| `FactionSelectionUI.prefab` | New | `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` |
| `CharacterSelectionUI.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` — nests the panel, inactive |
| `CharacterActionsView` | Extended | `Assets/Scripts/UI/Screens/CharacterActionsView.cs` — Change Faction leaves `UnimplementedActions()` |
| `CharacterProfile` | Reused | `Assets/Scripts/UI/State/CharacterProfile.cs:60` — `Faction` |
| `PlateButton` | Reused | `Assets/Scripts/UI/Screens/PlateButton.cs` |
| `GlassCard.prefab` | Reused | `Assets/Prefabs/UI/Common/GlassCard.prefab` — each faction card's plate |
| `GameClient` | Extended | `Assets/Scripts/Network/GameClient.cs` |
| `PacketSerializer` | Extended | `Assets/Scripts/Network/PacketSerializer.cs` |
| `OpcodeNames` | Extended | `Assets/Scripts/Network/OpcodeTable.cs` |
| `opcodes.json` | Extended | `Assets/Resources/Network/opcodes.json` |
| `EmbeddedDemoServer` | Extended | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:195` |
| `FakeShaiyaServer` | Extended | `Assets/Tests/Shared/FakeShaiyaServer.cs` |

### Frontend

**Components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `FactionSelectionView` | `FactionSelectionView.cs` | New | `[SerializeField]`: `lightCard`, `furyCard` (`Button`), `lightOutline`, `furyOutline` (`Behaviour`), `lightEmblem`, `furyEmblem` (`Image`), `confirmButton`, `backButton` (`Button`), `title`, `statusLabel` (`TMP_Text`). `Open(AccountFaction? current)`, `Close()`, `IsOpen`, `Selected` (`AccountFaction?`), `SetBusy(bool)`, `SetStatus(string)`; events `Confirmed(AccountFaction)` and `BackRequested`. `public const string` for the title and the four messages. `static string DisplayName(AccountFaction)` → "Alliance of Light" / "Union of Fury". No `Update`, no `Instantiate` |
| `CharacterSelectScreen` | `CharacterSelectScreen.cs` | Extended | + `[SerializeField] FactionSelectionView? factionSelection`. `SelectServerAsync` runs FR-01 / FR-02 after `ConnectAsync` (`:192`) and before `RequestCharacterListAsync` (`:214`). + `ShowFactionSelection(ServerListEntry[] servers, bool fromRoster)` and `ChooseFactionAsync(AccountFaction, ServerListEntry[] servers)`. `ShowServers` and `ShowCharacters` close the panel. `ShowCharacters` sets Change Faction per FR-05 and the profile's faction per FR-06 |
| `CharacterActionsView` | `CharacterActionsView.cs` | Extended | `UnimplementedActions()` no longer yields `changeFaction` |

**Layout** — reference canvas 1920 × 1080, centres relative to the canvas centre, inside `ScreenCanvas`'s safe area

| Element | Rect | Notes |
| --- | --- | --- |
| Panel root | Stretched to the safe area | The roster backdrop stays behind it |
| Title | (0, 318), 900 × 64 | "Choose your faction", TMP 48, centred |
| `LightCard` | (−330, −20), 600 × 600 | `GlassCard` instance. Emblem (0, 150) 256 × 256, inactive. Name "Alliance of Light" (0, −40) 540 × 64, TMP 44. Races "Human · Elf" (0, −110) 540 × 44, TMP 30. Outline off |
| `FuryCard` | (330, −20), 600 × 600 | As `LightCard`: "Union of Fury", "Vail · Deatheye" |
| `ConfirmButton` | (0, −456), 423 × 126 | `PlateButton`, label "Confirm" |
| `StatusLine` | 600 × 44, its bottom 10 above `ConfirmButton` | LoginScrim plate, as T00017's status line |
| `BackButton` | 126 × 126, top-right of the safe area, 21 from both edges | As T00017 D-05 |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Account faction | `GameClient.AccountFaction` | `AccountFaction?` | A parsed `AccountFactionResponse`; an `Ok` `SelectFactionResponse`; cleared by `Logout()` |
| Panel selection | `FactionSelectionView.Selected` | `AccountFaction?` | `Open` (set to the current faction) and card taps |
| Panel origin | `CharacterSelectScreen` local | `bool fromRoster` | `ShowFactionSelection`; decides Back's destination |
| `_busy` | `CharacterSelectScreen` (existing) | `bool` | `SelectServerAsync`, `ChooseFactionAsync` |

**Scene interaction**

| Trigger | Target | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Server **Enter** | `ConnectAsync`, then `RequestAccountFactionAsync` | "Entering server...", rows locked | No faction → panel; faction → list → roster | Server list + "Cannot reach server" |
| Card tap | `FactionSelectionView` | — | Selection and Confirm state update | — |
| **Confirm** | `SelectFactionAsync` | "Joining faction...", panel locked | List → roster | FR-04 mapping |
| **Back** (panel) | Server list or roster | — | Origin shown; nothing sent | — |
| **Change Faction** | `ShowFactionSelection(servers, fromRoster: true)` | — | Panel with current faction selected | — |

### Network contract

> **Provisional values (D-06).** The opcode numbers and field order below are the client's working contract against `FakeShaiyaServer`, not values captured from `ps_game.exe`. They continue the character block after T00007's `775`–`778`. Q-02 replaces them with an `opcodes.json` edit plus a field-order change in `PacketSerializer`, which is a Minor change.

**Opcodes** — `Assets/Resources/Network/opcodes.json`

| Name | Provisional value | Direction |
| --- | --- | --- |
| `AccountFactionRequest` | 779 (`0x030B`) | client → server |
| `AccountFactionResponse` | 780 (`0x030C`) | server → client |
| `SelectFactionRequest` | 781 (`0x030D`) | client → server |
| `SelectFactionResponse` | 782 (`0x030E`) | server → client |

**Types** — `Assets/Scripts/Network/PacketSerializer.cs`, beside `LoginResultCode`

```csharp
public enum AccountFaction : byte { Light = 0, Fury = 1 }          // wire = UserMaxGrow.Country (A-02)
public enum SelectFactionResultCode : byte { Ok = 0, InvalidFaction = 1, HasCharacters = 2 }
```

**Packet structs** — little-endian, fixed width

```jsonc
// AccountFactionRequestPacket   (0 bytes) — empty payload, as CharacterListRequest
// AccountFactionResponsePacket  (2 bytes)
{ "HasFaction": "byte  // 0 = no faction on this server, 1 = Faction is valid",
  "Faction": "byte  // AccountFaction; ignored when HasFaction = 0; TryRead fails when HasFaction = 1 and Faction > 1" }
// SelectFactionRequestPacket    (1 byte)
{ "Faction": "byte  // AccountFaction" }
// SelectFactionResponsePacket   (2 bytes)
{ "Result": "byte  // SelectFactionResultCode; undefined values parse",
  "Faction": "byte  // the account's faction after the request" }
```

**`GameClient`** — `Assets/Scripts/Network/GameClient.cs`

| Member | Status | Returns | Pattern |
| --- | --- | --- | --- |
| `AccountFaction? AccountFaction { get; }` | New | — | Cached from the server only; `Logout()` (`:322`) clears it |
| `RequestAccountFactionAsync()` | New | `Task<bool>` | `SendAndWait`, as `RequestCharacterListAsync` `:129-138` |
| `SelectFactionAsync(AccountFaction)` | New | `Task<SelectFactionResult>` | `SendAndWait`, as `EnterCharacterAsync` `:141-160` |
| `enum SelectFactionResult { Ok, InvalidFaction, HasCharacters, Failed, Unreachable }` | New | — | Beside `EnterResult` (`:11`); an undefined wire code maps to `Failed` |

**Messages** — `FactionSelectionView` constants

| Constant | Text |
| --- | --- |
| `TitleText` | "Choose your faction" |
| `JoiningMessage` | "Joining faction..." |
| `InvalidFactionMessage` | "That faction is not available" |
| `HasCharactersMessage` | "Delete your characters on this server to change faction" |
| `FailedMessage` | "Faction selection failed" |
| (existing) `LoginMessages.Unreachable` | "Cannot reach server" (`Assets/Scripts/Network/LoginClient.cs:20`) |

### Backend

None in this repository. `ps_game.exe` is used as it is. The server-side storage the contract stands for is `usp_Read_User_MaxGrow_R` (read) and `usp_Save_Char_Country_E` (insert or update) in `PS_GameData` (§3).

### Database

| Table | Status | Used By | Notes |
| --- | --- | --- | --- |
| `PS_GameData.dbo.UserMaxGrow` (`ServerID`, `UserUID`, `Country`, `MaxGrow`, `Del`) | Reused (server only) | `ps_game.exe` through the two procedures above | The client never connects to it. Its `Country` is the wire `Faction` (A-02) |

### External Services

| Service | Purpose | Contract | Failure Handling |
| --- | --- | --- | --- |
| `ps_game.exe` | Answers the faction lookup and change | Provisional (D-06, Q-02) | Unanswered → `Unreachable` → the server list |
| Figma (design source) | Emblem art and a frame for this screen | Designer export (Q-01) | Emblems stay hidden (D-10) |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

`FakeShaiyaServer` is the fake from FR-08; "the panel" is `FactionSelectionUI`'s root; "the roster" is `CharacterSelectionView`'s root.

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, FR-02 | Fake with `Faction = null` and 0 characters | `SelectServerAsync` completes | The panel is active, the roster inactive, `RequestCount("AccountFactionRequest") == 1`, `RequestCount("CharacterListRequest") == 0` |
| AC-02 | FR-01, FR-02, SC-02 | Fake with `Faction = Light` and 3 characters | `SelectServerAsync` completes | The roster is active with 3 slots, the panel inactive, `RequestCount("AccountFactionRequest") == 1`, `RequestCount("SelectFactionRequest") == 0` |
| AC-03 | FR-03 | The panel open from AC-01 | Nothing tapped; then `FuryCard` tapped | First: Confirm non-interactable with sprite `TA_2D_Btn_Bronze_Pressed`, both outlines off. Then: Fury outline on, Light off, Confirm interactable with sprite `TA_2D_Btn_Gold_Ready` |
| AC-04 | FR-04 | Fury selected on the panel | Confirm tapped, fake answers `Ok` | Exactly 1 `SelectFactionRequest` with `Faction == 1`, then 1 `CharacterListRequest`; the roster active, the panel inactive; `GameClient.AccountFaction == Fury` |
| AC-05 | FR-04, FR-08 | AC-04 completed | The client reconnects and enters the same server on the same fake | The roster shows without the panel (the fake stored Fury); no `SelectFactionRequest` is sent |
| AC-06 | FR-05 | Fake with `Faction = Light` and 0 characters | The roster shows; Change Faction tapped | Change Faction was interactable; the panel opens with Light selected and Confirm non-interactable |
| AC-07 | FR-05 | Fake with `Faction = Light` and 1 character | The roster shows | Change Faction non-interactable |
| AC-08 | FR-05, FR-06 | AC-06's panel open | Fury tapped, Confirm tapped, fake answers `Ok` with `Faction = 1` | The roster shows; `GameClient.AccountFaction == Fury`; `CharacterInformationView.Faction.text == "Faction: Union of Fury"` |
| AC-09 | FR-04 | AC-06's panel, fake `SelectFactionResult = 2` | Fury selected, Confirm tapped | The roster shows; status text "Delete your characters on this server to change faction"; `GameClient.AccountFaction == Light` |
| AC-10 | FR-04, NFR-05 | Panel from AC-01, fake `SelectFactionResult = 1` | Light selected, Confirm tapped | The panel stays; status "That faction is not available"; cards, Confirm and Back interactable; `AccountFaction == null` |
| AC-11 | FR-04, NFR-05 | Panel from AC-01, fake `SelectFactionResult = 99` | Light selected, Confirm tapped | The panel stays; status "Faction selection failed"; controls interactable |
| AC-12 | FR-04, NFR-05 | Panel from AC-01, Light selected | Confirm tapped twice in one frame | `RequestCount("SelectFactionRequest") == 1` |
| AC-13 | FR-01, FR-02, FR-04 | Fake drops the connection on `AccountFactionRequest`; separately, on `SelectFactionRequest` | The request times out | The server list is shown with status "Cannot reach server" in both cases |
| AC-14 | FR-01, FR-07, NFR-01 | An `AccountFactionResponse` payload `[1, 7]` | `TryRead` runs; and the fake sends it to a client entering a server | `TryRead` returns `false` with no exception; the client shows the server list with "Cannot reach server" |
| AC-15 | FR-03 | Panel from AC-01 | Back tapped | The server list is shown; `RequestCount("SelectFactionRequest") == 0` |
| AC-16 | FR-07 | Each new packet with boundary values (`HasFaction` 0 and 1, `Faction` 0 and 1, `Result` 0 – 2 and 99) | Written, then read back | Every field equals its original; payload sizes 2, 1 and 2 bytes; a truncated payload returns `false` |
| AC-17 | FR-07 | `opcodes.json` with one of the four new names removed, in turn | `OpcodeTable.LoadFromResources()` runs | It throws `InvalidOperationException` naming that opcode |
| AC-18 | FR-03, NFR-06 | `FactionSelectionUI.prefab` under `ScreenCanvas` at 1920 × 1080 | Laid out | Cards 600 × 600, Confirm 423 × 126 and Back 126 × 126 units, all inside the safe area; the cards 60 apart; nothing overlaps |
| AC-19 | FR-03, NFR-04 | The repository | `ScreenPrefabTests` runs | `FactionSelectionUI.prefab` is a prefab asset nested in `CharacterSelectionUI.prefab`, every `FactionSelectionView` reference is wired, and `TheScreenScripts_BuildNoUiInCode` passes with `FactionSelectionView.cs` in scope |
| AC-20 | FR-06 | Fake with `Faction = Light` and 1 character "Hero" | The roster shows with "Hero" selected | The information panel's faction text reads "Faction: Alliance of Light" |
| AC-21 | FR-08 | Editor Play Mode, demo server | Log in as `normal1`, enter a realm, choose Light; then log in as `admin1` and enter a realm | `normal1`: the panel, then an empty roster with Change Faction interactable. `admin1`: the roster with its 3 characters, no panel, and "Faction: Alliance of Light" for the selected character |
| AC-22 | FR-03, D-10, NFR-02 | The panel open, before Q-01's art is delivered | 120 frames elapse with no input | GC allocation is 0 B; both emblem `Image`s are inactive and no `Image` under the panel references `TA_2D_Icon_Faction_Light` |
| AC-23 | FR-03 | Q-01's two emblems delivered and assigned | `FactionSelectionUI.prefab` is loaded | Both emblem `Image`s are active, each with its delivered sprite, 256 × 256, `preserveAspect` on |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A faction byte other than 0 or 1 from the server | `TryRead` fails; treated as no answer | AC-14 |
| EC-02 | Empty data | The account has a faction but 0 characters | The roster (empty), with Change Faction interactable | AC-06 |
| EC-03 | Permission | Change requested while the server sees characters (a race between devices) | `HasCharacters` → the roster with the message; faction unchanged | AC-09 |
| EC-04 | Failure | The connection drops during the lookup or the change | `Unreachable` → the server list with "Cannot reach server" | AC-13 |
| EC-05 | Unexpected behavior | Double tap on Confirm | The busy guard admits one request | AC-12 |
| EC-06 | Invalid input | The server rejects the faction (`InvalidFaction`) | Message; the panel stays and unlocks | AC-10 |
| EC-07 | Unexpected behavior | An undefined result code from a newer server build | "Faction selection failed"; never treated as success | AC-11 |
| EC-08 | Failure | A malformed lookup payload | As EC-04 | AC-14 |
| EC-09 | Unexpected behavior | Back from the panel | Returns to its origin; nothing sent | AC-06, AC-15 |
| EC-10 | Unexpected behavior | The same faction re-selected from Change Faction | Confirm stays non-interactable; nothing sent | AC-06 |

---

## 12. Testing Strategy

### Unit Testing (EditMode)

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketSerializer` faction structs — `Assets/Tests/EditMode/Network/FactionPacketTests.cs` (new) | Round trips, sizes, truncated payloads, `[1, 7]`, undefined result | AC-14, AC-16 |
| `OpcodeTable` — `OpcodeTableTests` (extended) | 17 names resolve; each new name missing in turn throws | AC-17 |
| `FactionSelectionUI.prefab` — `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (new) | Rects, safe area, gaps, emblem state, labels | AC-18, AC-22 (static half) |
| `ScreenPrefabTests` (extended) | Prefab asset, nesting, wiring, no UI in code | AC-19 |

### Integration Testing (PlayMode, against `FakeShaiyaServer`)

| Flow | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `GameClient` faction calls — `Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` (new) | Fake faction null / Light; forced results; dropped connection | Return values, `AccountFaction` cache, `Logout` clears it | AC-04, AC-13, AC-14 |
| Screen routing and panel — `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (new) | As each AC | Panel / roster states, request counts, messages, idle allocation | AC-01 – AC-15, AC-20, AC-22 |
| Touch targets — `ScreenTouchTargetTests` (extended) | The panel open | Every active control ≥ 48 dp | NFR-06 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode from `Login.unity`, demo server | AC-21's steps | As AC-21 | AC-21 |
| MT-02 | MT-01 done | As `normal2`: enter, choose Fury, open Change Faction, choose Light, Confirm | The roster names Alliance of Light; re-entering the realm skips the panel | FR-05, FR-06 |
| MT-03 | Android device build | Open the panel on a notched phone | Nothing clipped by the notch; cards and buttons comfortable to tap | NFR-06 |

**Test command** (from the repository root, Unity Editor closed): `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

Both requests ride the authenticated `GameClient` connection from `ConnectAsync`. An expired session yields `EnterResult.InvalidToken` before any faction request and returns to login (`CharacterSelectScreen.cs:193-199`), unchanged.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Authenticated account holder | Read and set **their own** faction on the server they entered | — |
| Same holder, with characters on that server | Read only (D-01); the client disables Change Faction | Server `HasCharacters` → "Delete your characters on this server to change faction" |
| Any other account | Nothing: the packets carry no account or server id; the server resolves both from the session | — |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `Faction` (sent) | `AccountFaction` value 0 or 1, from a card tap; never typed | Server `InvalidFaction` → "That faction is not available" |
| `HasFaction`, `Faction` (received) | `HasFaction` 0 or 1; `Faction` 0 or 1 when `HasFaction = 1`; declared length checked before reading | Read fails → "Cannot reach server" |
| `Result` (received) | Codes 0 – 2 mapped; any other value → `Failed` | "Faction selection failed" |

### Data Protection

- **Sensitive fields:** none; no token or PII in these packets.
- **Storage:** the faction is held in memory on `GameClient` for the session only; nothing is written to `PlayerPrefs` or files (NFR-01).

### API Security

- **Object access (IDOR):** no identifiers are sent, so no other account's faction can be addressed.
- **Mass assignment:** N/A — fixed-width structs with declared fields.
- **Rate limits:** the busy guard allows one request in flight. Server-side throttling is the server's concern.

---

## 14. Implementation Notes

- **Conventions to follow:**
  - `conditional/mobile-game.md` (server authority, allocation budgets, 48 dp / 8 dp, safe area);
  - T00005 spec §14 **UI architecture** (D-16);
  - `conditional/ui-design.md` (`CardPalette`, `PlateButton`, `GlassCard`);
  - `conditional/code-quality.md` (nullable annotations);
  - `conditional/testing.md`;
  - `conditional/versioning.md`.
- **Do not change:**
  - `AsyncSocketClient.cs`, `PacketReader.cs` / `PacketWriter.cs` internals, `SessionStore.cs`, `PlatformSecureStorage.cs`;
  - `LoginScreen` and its prefabs;
  - the existing packets (`CharacterListResponse` stays as it is, D-05);
  - T00007's creation scene (its change is T00007 v1.2's own work);
  - `Shaiya Core Stable v1.4/**` and the databases;
  - `ROADMAP.md`.
- **Known pitfalls:**
  - **Opcode names and values together.** A name added to `OpcodeNames.All` without its `opcodes.json` value throws at load and breaks every network test. Add both in one task.
  - **Fake default.** `FakeShaiyaServer.Faction` must default to Light. A fake that answers "no faction" by default sends every existing flow test (`LoginFlowTests`, `SessionManagerWiringTests`) to the panel.
  - **Cross-branch opcodes.** T00007's branch already uses 775 – 778. Keep 779 – 782 so the two `opcodes.json` edits merge as text, not as clashing values.
  - **Hidden dais.** The panel hides the roster and its dais preview. Opening it while the preview camera runs wastes a render target (T00017 FR-05).
  - **Change Faction while busy.** It must not be interactable while `_busy` is set, or a change can start during a list refresh.
- **Cross-ticket effects:**
  - **T00017:** must land first (A-01). Its Change Faction stays non-interactable there; this ticket wires it (T00017 spec, Minor note, 2026-11-04).
  - **T00007:** spec v1.2 removes its faction step. Creation offers the races of `GameClient.AccountFaction`; `character-options.json`'s faction ids become 0 (Light) and 1 (Fury) to match `AccountFaction`. T00007 plan rev 3, TASK-20.
  - **T00015:** it changes the same screen. Order the three tickets one after another, never in parallel branches.
- **Config / environment:** four `opcodes.json` entries. No package, define, layer or env key.
- **Deployment / rollback:** ships with the client build. Rollback is a `git revert` of the merge. The server stores factions whether or not the client asks, so there is nothing to undo.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00017 (and T00015, in the owner's chosen order) is merged before this ticket starts, and T00018 branches from it | `CharacterSelectionUI.prefab` and `CharacterSelectScreen.cs` conflict; the layout's Back / status positions do not exist yet | Unconfirmed — T00017 is spec v1.0 Draft (2026-11-04) |
| A-02 | The wire faction equals `UserMaxGrow.Country`, with 0 = Light and 1 = Fury | Two enum values swap; a data-only change in `PacketSerializer` | Unconfirmed — `UserMaxGrow` is empty locally (§3); Q-02 |
| A-03 | `ps_game.exe` answers a faction lookup after game authentication, separately from the character list, as its procedures are separate | The lookup moves into another packet; FR-01's request changes shape, not its behaviour | Unconfirmed — Q-02 |
| A-04 | "Human · Elf" (Light) and "Vail · Deatheye" (Fury) are the races to name, matching T00004's prefabs and T00007's options | Card text changes in the prefab | `Assets/Art/Generated/Prefabs/`; T00007 `character-options.json` |
| A-05 | Demo accounts `normal1` – `normal5` may become "new accounts" (no faction, 0 characters) in the Editor demo | Another demo account is chosen; one `EmbeddedDemoServer` table | Demo-only behaviour |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | The panel shows automatically only when the account has no faction on the server. Afterwards, Change Faction reopens it while the account has 0 characters there | Show it whenever the account has 0 characters; choose once, never changeable | Owner decision, 2026-11-04. Matches `usp_Save_Char_Country_E`'s update path and the button in the Figma design |
| D-02 | T00007's creation drops its faction step and offers only the account faction's races | Keep the step, locked to the account's faction | Owner decision, 2026-11-04; recorded in T00007 spec v1.2 |
| D-03 | Build the screen now in Character Select's style with stand-in art; the designer delivers emblems and a frame later | Wait for a Figma design | Owner decision, 2026-11-04 |
| D-04 | The faction step is a panel inside `CharacterSelect.unity` (`FactionSelectionUI.prefab` nested in `CharacterSelectionUI.prefab`) | A `FactionSelect.unity` scene | Server selection and the roster already live on this screen, with the connection, the server list and Back. A scene load between two round trips adds a transition and state hand-over for nothing |
| D-05 | A separate faction request / response | A field in `CharacterListResponse`; an unsolicited push | It mirrors the server's separate procedures, leaves the existing packets unchanged (T00007 A-04 calls a list change Major), and fits `SendAndWait` |
| D-06 | Provisional opcodes 779 – 782 | Other numbers | Continues the character block after T00007's 775 – 778 (T00005 D-09, T00007 D-02 precedent) |
| D-07 | The client caches the server's last answer on `GameClient` for the session and stores nothing | `PlayerPrefs`; taking the player's choice before the server answers | Server authority (`mobile-game.md` §2.C). T00007 v1.2 reads the same cache |
| D-08 | Two authored cards, not cards spawned from data | Spawning from `character-options.json` | The game has exactly two factions; only server-driven content is generated (T00005 D-16) |
| D-09 | Tap selects, **Confirm** sends | Send on tap; a confirmation popup | One deliberate step. A popup adds a third tap without new information, and the choice can be changed while the account is empty (D-01) |
| D-10 | Both emblem `Image`s stay inactive until Q-01's art arrives | Showing `TA_2D_Icon_Faction_Light` on the Light card only | That icon is 56 × 52 (too small for a 256 card slot), and Fury has none; one emblem would make the cards unequal |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | Please provide the Alliance of Light and Union of Fury emblems (transparent, at least 512 × 512, no text) and, if wanted, a Figma frame for "Choose your faction" | Ticket owner / designer | The art swap (plan TASK-10); FR-03's emblems |
| Q-02 | What are the real opcode values and layout of the server's account-faction exchange (lookup and change), and are the `Country` values 0 = Light, 1 = Fury (A-02, A-03)? | Requester / packet capture | Live-server use only; not implementation (D-06) |
| Q-03 | Does `ps_game.exe` refuse a faction change while the account has characters, and with which code? | Requester / server behaviour | Nothing: the client already disables Change Faction (D-01); this only confirms `HasCharacters` |

> Status is `Draft` while Q-01 is open; Q-02 and Q-03 do not block implementation.

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-04 | Initial | Created specification | — | All |
