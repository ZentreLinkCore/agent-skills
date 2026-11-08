# Feature Specification — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00018 |
| Feature Name | Faction Selection (Alliance of Light / Union of Fury) |
| Created Date | 2026-11-04 |
| Specification Version | 1.2 |
| Status | Done |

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
5. Show the account's faction on the roster.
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
- The account's faction on the roster, on its own label (D-26).
- Faction branches in `FakeShaiyaServer` (tests) and `EmbeddedDemoServer` (Editor), where the `normal1` – `normal5` demo accounts start as new accounts.

### Not Included

- **Race, class and name choice** — T00007. Its faction step is removed by T00007 spec v1.2 (D-02).
- **Game mode (`MaxGrow`: Easy / Normal / Hard / Ultimate)** — the server stores it beside the faction, but no requirement asks for it.
- **Changing faction while characters exist** — refused on the client (D-01). The server's own rule is Q-03.
- **Separate emblem art** — the owner's painted artwork and the Figma design (node 31:11) carry both factions, so the panel has no emblem slots (D-15; Q-01 closed in v1.1).
- **Real opcode values and field layout** — provisional, as in T00005 D-09 and T00007 D-02; Q-02.
- **Any change to `ps_game.exe` or to the database schema** — both are used as they are, and the client opens no database connection. **Since v1.2 one development tool is excepted:** `tools/DevServer/dev_server.py` answers the faction exchange and writes the chosen faction through the server's own stored procedure (FR-09, D-17). No schema changes, and no other write.
- **A confirmation popup** — tapping a card selects and **Confirm** sends (D-09).

---

## 5. User Flow

### Flow 1 — New account, first visit to a server (Player)

**Entry point:** `Assets/Scenes/CharacterSelect.unity`, server list, after login.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps a server's **Enter** | `SelectServerAsync` connects (`ConnectAsync`), then calls `RequestAccountFactionAsync` | Status reads "Entering server..." |
| 2 | — | The response says the account has no faction. The server card and the roster are hidden, and the faction panel is shown | The header banner over the two painted halves; **both halves shaded** because nothing is chosen (D-13); **Confirm** non-interactable on its bronze plate |
| 3 | Taps a half | That half's shade turns off and the other half's turns on | The chosen side is the only bright one; **Confirm** becomes interactable on its gold plate |
| 4 | Taps **Confirm** | `SelectFactionAsync(faction)` sends the choice. Cards, **Confirm** and **Back** lock | Status reads "Joining faction..." |
| 5 | — | The server answers `Ok`; the client requests the character list and shows the roster | The roster shows (empty for a new account, T00017 FR-08); **Change Faction** is interactable |

**Failure paths:**

- **Step 1, lookup unanswered or malformed while the connection is still open:** the faction step is skipped and the roster is shown with the faction unknown (Flow 4) (EC-11).
- **Step 1, connection dropped:** the server list is shown with "Cannot reach server" (`LoginMessages.Unreachable`) (EC-04, EC-08).
- **Step 4, `InvalidFaction`:** the panel stays, its controls unlock, and the status reads "That faction is not available" (EC-06).
- **Step 4, undefined result code:** the panel stays, controls unlock, and the status reads "Faction selection failed" (EC-07).
- **Step 4, no answer:** the panel stays open, its controls unlock, and the status reads "Cannot reach server"; **Back** returns to the origin (EC-04).
- **Step 4, double tap:** the busy guard sends exactly one request (EC-05).
- **Step 2 – 3, Back:** the server list is shown and nothing is sent (EC-09).

### Flow 2 — Account with a faction (Player)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps a server's **Enter** | Connects, then `RequestAccountFactionAsync` returns the account's faction | Status reads "Entering server..." |
| 2 | — | Requests the character list and shows the roster; the faction panel is never shown | The roster, as today, with the faction on its own label (FR-06) |

### Flow 3 — Change faction with no characters (Player)

**Entry point:** the roster, account with a faction and 0 characters on this server.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps **Change Faction** | The original client's question is asked first (sysmsg 10098, D-14): "Do you want to go back to where you can select the country?" | A popup with a way to say yes or no; **No** closes it and leaves the roster untouched |
| 1a | Confirms the question | The roster is hidden and the faction panel opens with the current faction selected and the other half shaded | **Confirm** non-interactable while the selection equals the current faction |
| 2 | Taps the other card | Selection moves | **Confirm** interactable |
| 3 | Taps **Confirm** | As Flow 1 steps 4 – 5 | The roster shows; its faction label names the new faction |

**Failure paths:**

- **Step 1 – 2, Back:** the roster is shown unchanged and nothing is sent (EC-09).
- **Step 3, `HasCharacters`:** the roster is shown with "Delete your characters on this server to change faction" (EC-03).
- **Other failures:** as Flow 1.

### Flow 4 — Server that does not answer the faction exchange (Player)

**Entry point:** the server list, against a `ps_game.exe` build that does not implement the faction opcodes (every build until Q-02 is answered).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps a server's **Enter** | Connects, then `RequestAccountFactionAsync` sends the lookup and gets no answer | Status reads "Entering server..." |
| 2 | — | The connection is still open, so the lookup is treated as **faction unknown**, not as a failure (D-11). The faction step is skipped | The character list is requested and the roster shows; the player can enter the realm |
| 3 | — | The roster's **Change Faction** stays non-interactable because no faction is known (D-12) | The roster's faction label reads "Faction: —" |

**Failure paths:**

- **Step 1, connection genuinely dropped:** the server list with "Cannot reach server" (EC-04).

---

## 6. Functional Requirements

### FR-01 — Faction lookup on server entry

- **Requirement ID:** FR-01
- **Description:** After a successful `ConnectAsync`, the client must ask the server for the account's faction on that server before requesting the character list.
- **Expected Behavior:**
  - **Request.** `GameClient.RequestAccountFactionAsync()` (new) sends `AccountFactionRequest` (empty payload) and awaits `AccountFactionResponse`, following `RequestCharacterListAsync`'s `SendAndWait` pattern (`GameClient.cs:129-138`).
  - **Result.** On a parsed answer it returns `true` and sets `GameClient.AccountFaction` (`AccountFaction?`; `null` = no faction).
  - **Failure.** An unanswered request or a malformed payload returns `false` and leaves `AccountFaction` as `null`.
  - **Connection state.** The caller must be able to tell an unanswered lookup on a **live** connection from a **dropped** one; `GameClient` exposes the open state of its socket for FR-02's routing (D-11).
  - **Count.** Exactly one lookup per server entry.
- **Verified by:** AC-01, AC-02, AC-13, AC-14, AC-24

### FR-02 — Routing after the lookup

- **Requirement ID:** FR-02
- **Description:** The lookup decides where the player goes.
- **Expected Behavior:**
  - **Answered, no faction** → the faction panel (Flow 1); the character list is **not** requested yet.
  - **Answered, a faction** → the character list, then the roster (Flow 2).
  - **Unanswered or malformed, connection still open** → the faction step is **skipped**: the character list is requested and the roster is shown with `AccountFaction` left `null` (Flow 4, D-11). A server that does not implement the exchange must never lock the player out of the game.
  - **Connection dropped** → the server list with "Cannot reach server".
- **Verified by:** AC-01, AC-02, AC-13, AC-24

### FR-03 — Faction panel

- **Requirement ID:** FR-03
- **Description:** A full-screen panel inside Character Select where the player picks one of the two factions.
- **Expected Behavior:**
  - **Content.** The painted faction artwork fills the panel, with the header banner `TA_2D_FactionSelect_Header` at top centre and the two halves painted into the backdrop (D-15):
    - **Union of Fury** on the **left** half, races "Vail · Deatheye";
    - **Alliance of Light** on the **right** half, races "Human · Elf".
  - **Selection.** Tapping a half selects it and deselects the other.
  - **Shading (D-13).** A half is shaded exactly when it is **not** the selected one. With nothing selected **both halves are shaded**, so the panel reads as "nothing chosen yet"; choosing a side lifts that side's shade only. The header banner and Confirm stay bright above the shades.
  - **Confirm.** Interactable **only** when a half is selected and differs from the current faction (first visit: no current faction). It uses `PlateButton`: bronze `TA_2D_Btn_Bronze_Pressed` when not interactable, gold `TA_2D_Btn_Gold_Ready` when interactable. **Its label stays legible in both states** (D-21): the bronze plate is dark, so the disabled label is a muted gold, not Enter Realm's dark brown. Because it cannot be pressed with nothing chosen, there is no "must choose a side" message (D-13 supersedes the sysmsg 5124 behaviour).
  - **Back.** Returns to where the panel was opened from: the server list (Flow 1) or the roster (Flow 3).
  - **Status.** A status line shows "Joining faction..." and the FR-04 messages.
  - **Hidden.** The roster and its dais preview (T00017 FR-05) are hidden while the panel is shown.
  - **Emblems.** None. The artwork carries both factions, so the panel has no emblem `Image`s (D-15 retires D-10).
- **Verified by:** AC-03, AC-15, AC-18, AC-19, AC-22, AC-26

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
  - **`Unreachable`.** The panel **stays open** and unlocks, status "Cannot reach server"; **Back** returns to the origin (EC-04a, AC-13). v1.0 sent the player to the server list here, which discarded the choice they had just made; v1.1 changed it and this bullet was missed (corrected by verify run v1, Case 1).
  - **Server authority.** The client never sets the faction from its own choice (D-07).
- **Verified by:** AC-04, AC-05, AC-09, AC-10, AC-11, AC-12, AC-13

### FR-05 — Change Faction on the roster

- **Requirement ID:** FR-05
- **Description:** The roster's **Change Faction** (`CharacterActionsView.ChangeFaction`) reopens the faction panel while the account has no characters on the server (D-01).
- **Expected Behavior:**
  - **Interactable.** Exactly when the character list is empty, the screen is not busy, **and the server reported a faction** (`AccountFaction` is not `null`). It is non-interactable with 1 or more characters, and non-interactable on a server that never answered the lookup (D-12), so the player is never led into a panel whose Confirm cannot be answered.
  - **Tap.** Asks the original client's question first (sysmsg 10098, D-14); on yes, opens the panel with the current faction selected and the other half shaded (Flow 3). On no, nothing changes and nothing is sent.
  - **Unimplemented list.** `CharacterActionsView.UnimplementedActions()` no longer lists it.
- **Verified by:** AC-06, AC-07, AC-08, AC-25

### FR-06 — Faction on the roster

- **Requirement ID:** FR-06
- **Description:** The roster names the account's faction.
- **Expected Behavior:** The roster carries **its own label**, `CharacterSelectionView.factionLabel`, set by `CharacterSelectionView.ShowFaction(string?)` on every bind — on the **empty** roster as well as the populated one, because an account with no characters still has a faction. It renders "Faction: Alliance of Light" / "Faction: Union of Fury", and "Faction: —" while none is known (`CharacterProfile.Placeholder`). `CharacterProfile.Faction` carries the same value, so a selected card reports what the roster shows. **Not `CharacterInformationView`**: T00017 D-14 records that the owner deleted that panel from the screen (D-26).
- **Verified by:** AC-08, AC-20

### FR-07 — Opcodes and packets as data

- **Requirement ID:** FR-07
- **Description:** The four new opcodes load from the opcode table and the four new packets round-trip through `PacketSerializer`.
- **Expected Behavior:**
  - **Opcode names.** `OpcodeNames` gains `AccountFactionRequest`, `AccountFactionResponse`, `SelectFactionRequest` and `SelectFactionResponse`, each in `OpcodeNames.All`. A value missing from `opcodes.json` therefore throws at load (`OpcodeTable.cs:62-66`).
  - **Packets.** Hand-written readers and writers: no reflection, no LINQ, AOT-safe (T00005 D-08).
  - **Faction byte.** A reader rejects a faction byte other than 0 or 1 by returning `false`.
- **Verified by:** AC-14, AC-16, AC-17

### FR-09 — The dev server answers the faction exchange from the database

- **Requirement ID:** FR-09
- **Description:** `tools/DevServer/dev_server.py` must answer both faction requests from the real Shaiya database, so the flow can be walked end to end against real accounts (D-17). Today it falls through to `log("ignored opcode")` (`dev_server.py:276`), which leaves the faction unknown and sends every account straight to the roster (FR-02).
- **Expected Behavior:**
  - **Server id.** The dev server serves one server, id **1** (`SERVERS`, `dev_server.py:76`); that is the `@ServerID` for both procedures.
  - **Lookup (`AccountFactionRequest`).** `EXEC PS_GameData.dbo.usp_Read_User_MaxGrow_R @ServerID = 1, @UserUID = <the logged-in account's UID>`:
    - a row → `HasFaction = 1`, `Faction = Country`;
    - **no row and no characters → `HasFaction = 0`** — the account has never chosen, which is exactly the case that must reach the panel;
    - **no row but the account has characters → `HasFaction = 1`, the faction those characters are on** (D-23). "No row" cannot mean "never chosen" here: D-19 makes this same server refuse the Confirm, so the account would meet the panel on every entry and the choice could never stick;
    - not logged in → `HasFaction = 0`.
  - **Change (`SelectFactionRequest`).**
    - A faction byte other than 0 or 1 → result **1** (`InvalidFaction`); nothing is written.
    - The account already has at least one character on this server → result **2** (`HasCharacters`); nothing is written (D-19).
    - Otherwise `EXEC PS_GameData.dbo.usp_Save_Char_Country_E @ServerID = 1, @UserUID = <uid>, @Country = <0 or 1>, @Insert = <1 when the lookup found no row, else 0>`, then result **0** (`Ok`) with the chosen faction. The procedure itself supplies `MaxGrow = 3` on insert (D-18).
  - **The write is the only one.** Rename, title and name colour stay refused with `EDIT_NOT_ALLOWED`; the module header names this single exception instead of claiming it writes nothing.
  - **Parameters are bound as validated integers**, never interpolated from raw packet bytes (`query()`'s own rule, `dev_server.py:121`).
- **Verified by:** AC-27, AC-28, AC-29

---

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
| NFR-05 | Reliability | A double tap, a dropped connection, or an unknown result never sends two requests or leaves the panel locked | Exactly 1 `SelectFactionRequest` per Confirm (AC-12); controls unlock after every non-`Ok` result, and only `HasCharacters` leaves the panel — `Unreachable` keeps it open with the message (AC-10, AC-11, AC-13, EC-04a) |
| NFR-06 | Usability | Touch targets meet `mobile-game.md` §2.B inside the safe area | Cards, Confirm and Back ≥ 126 × 126 units (48 dp); gaps ≥ 21 units (8 dp); `ScreenTouchTargetTests` green for the panel |
| NFR-07 | Usability | Every control stays readable in **both** states, disabled as well as enabled, and the panel fills the screen on any aspect | The disabled Confirm's label reads against the bronze plate (AC-31); no black bar at any device aspect (AC-30) |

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
| `SafeAreaAdapter` | Extended | `Assets/Scripts/UI/SafeAreaAdapter.cs` — raises `SafeAreaChanged` when the safe area moves, which `FactionSelectionView.FitBackdropToScreen` subscribes to (AC-30). Shared: it sits on `ScreenCanvas.prefab` and `HUDCanvas.prefab`, so a change here reaches every screen |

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
| `Bleed` | Stretched past the panel root (oversized), **behind** `Art` | `TA_2D_FactionSelect_Bleed.jpg` **(new)**: the backdrop downscaled to 688 × 387, gaussian-blurred and dimmed to 55%, all baked into the sprite. `raycastTarget` off and the `Image` **untinted white** — tinting a pre-dimmed sprite darkens it twice. `Art` is aspect-fitted so it cannot reach the edges of a wider screen (D-15); `Bleed` fills what is left, so the panel reads full-screen as Login does instead of sitting in black bars (D-20) |
| `Art` | Aspect-fitted to the backdrop's own ratio (**1672 : 941**) inside the panel root | `AspectRatioFitter` in `FitInParent`: nothing painted may crop, because the faction names, races and blurbs are in the image. The ratio follows the asset — a new backdrop at a different size means a new value here (D-22) |
| `Backdrop` | Stretched to `Art` | `TA_2D_FactionSelect_Backdrop.png`, 1672 × 941, `raycastTarget` off. It paints both faction names, their races and their blurbs — and **nothing else**: no Confirm plate and no title, so the live button and `TitleBanner` are each the only one of their kind on screen (D-22). Imported as a Sprite (`textureType: 8`, `spriteMode: 1`), or the reference resolves to null |
| `TitleBanner` | Top centre of the safe area | The `TA_2D_FactionSelect_Header` banner image, `raycastTarget` off, drawn **above** both shades so it stays bright while a side is shaded |
| `FuryCard` | **Left** half, ≥ 126 × 126 | The tap target over the painted Union of Fury side ("Vail · Deatheye"). No `GlassCard`, no emblem |
| `LightCard` | **Right** half, ≥ 126 × 126 | The tap target over the painted Alliance of Light side ("Human · Elf") |
| `FuryShade` / `LightShade` | Over their own half | The shade `Image` of each half, enabled exactly when that half is not selected (D-13); both enabled with nothing chosen |
| `ConfirmButton` | Low and centred, in the art's clear band of cloud, 423 × 126 | `PlateButton`, label "Confirm". The backdrop paints **no** Confirm plate (D-22), so this is the only one on screen and the size is NFR-06's 48 dp floor, not a cover for painted art. The Q-04 this row used to cite is closed |
| `StatusLine` | 600 × 44, its bottom 10 above `ConfirmButton` | LoginScrim plate, as T00017's status line |
| `BackButton` | **300 × 126** hit area, top-right of the safe area, 21 from both edges | The painted plate `TA_2D_Btn_Bronze_Pressed`, `Simple` and `preserveAspect`, so the art draws 300 × 89 centred inside a rect that still clears NFR-06's 126-unit floor. It replaced a flat generated pill stretched into a square, which was the one control on the panel that did not come from the game's art (D-24). The roster carries the same control in the same place (D-25) |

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
| `AccountFactionRequest` | 781 (`0x030D`) | client → server |
| `AccountFactionResponse` | 782 (`0x030E`) | server → client |
| `SelectFactionRequest` | 783 (`0x030F`) | client → server |
| `SelectFactionResponse` | 784 (`0x0310`) | server → client |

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

None in this repository for the shipping client: `ps_game.exe` is used as it is. The server-side storage the contract stands for is `usp_Read_User_MaxGrow_R` (read) and `usp_Save_Char_Country_E` (insert or update) in `PS_GameData` (§3). Both were read from the local instance on 2026-11-07 and their signatures are fixed:

| Procedure | Parameters | Behaviour |
| --- | --- | --- |
| `usp_Read_User_MaxGrow_R` | `@ServerID tinyint, @UserUID int` | `SELECT Country, MaxGrow FROM UserMaxGrow WHERE ServerID = @ServerID AND UserUID = @UserUID`. **Returns no row when the account has never chosen** |
| `usp_Save_Char_Country_E` | `@ServerID tinyint, @UserUID int, @Country smallint, @Insert bit = 0` | `@Insert = 1` inserts `(ServerID, UserUID, Country, MaxGrow)` with **`MaxGrow` hardcoded to 3**; `@Insert = 0` updates `Country` only. Returns 1 on success, −1 on error |

The development tool `tools/DevServer/dev_server.py` (Extended, FR-09) calls both through its existing `query()` helper; it is the only thing in this repository that touches them.

### Database

| Table | Status | Used By | Notes |
| --- | --- | --- | --- |
| `PS_GameData.dbo.UserMaxGrow` (`RowID int`, `ServerID tinyint`, `UserUID int`, `Country tinyint`, `MaxGrow tinyint`, `Del bit` — all `NOT NULL`) | Reused (server only); **written by `dev_server.py` since v1.2**, only through `usp_Save_Char_Country_E` | `ps_game.exe`, and `dev_server.py` (FR-09) | The **client** never connects to it. `Country` is the wire `Faction` (A-02). `MaxGrow` is `NOT NULL`, which is why a new row must go through the procedure rather than a hand-written `INSERT` (D-18). Verified empty on this machine on 2026-11-07 |

### External Services

| Service | Purpose | Contract | Failure Handling |
| --- | --- | --- | --- |
| `ps_game.exe` | Answers the faction lookup and change | Provisional (D-06, Q-02) | **Lookup unanswered, connection open** → faction unknown → the roster, faction step skipped (D-11). **Connection dropped** → `Unreachable` → the server list. **Change unanswered** → the panel stays open with the message |
| `tools/DevServer/dev_server.py` | Answers both faction requests from `PS_GameData` for development (FR-09) | The two procedures above, over its `query()` / `sqlcmd` helper | A `sqlcmd` failure is logged and the request is left unanswered, so the client falls back to FR-02's skip path |
| Figma (design source) | ~~Emblem art and a frame for this screen~~ | — | **Retired in v1.1** (D-15: the painted artwork is the art) |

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
| AC-03 | FR-03 | The panel open from AC-01 | Nothing tapped; then the Fury half tapped | First: Confirm non-interactable with sprite `TA_2D_Btn_Bronze_Pressed`, and **both** `FuryShade` and `LightShade` enabled. Then: `FuryShade` disabled, `LightShade` enabled, Confirm interactable with sprite `TA_2D_Btn_Gold_Ready` |
| AC-04 | FR-04 | Fury selected on the panel | Confirm tapped, fake answers `Ok` | Exactly 1 `SelectFactionRequest` with `Faction == 1`, then 1 `CharacterListRequest`; the roster active, the panel inactive; `GameClient.AccountFaction == Fury` |
| AC-05 | FR-04, FR-08 | AC-04 completed | The client reconnects and enters the same server on the same fake | The roster shows without the panel (the fake stored Fury); no `SelectFactionRequest` is sent |
| AC-06 | FR-05 | Fake with `Faction = Light` and 0 characters | The roster shows; Change Faction tapped | Change Faction was interactable; the panel opens with Light selected and Confirm non-interactable |
| AC-07 | FR-05 | Fake with `Faction = Light` and 1 character | The roster shows | Change Faction non-interactable |
| AC-08 | FR-05, FR-06 | AC-06's panel open | Fury tapped, Confirm tapped, fake answers `Ok` with `Faction = 1` | The roster shows; `GameClient.AccountFaction == Fury`; `CharacterSelectionView.FactionLabel.text == "Faction: Union of Fury"` |
| AC-09 | FR-04 | AC-06's panel, fake `SelectFactionResult = 2` | Fury selected, Confirm tapped | The roster shows; status text "Delete your characters on this server to change faction"; `GameClient.AccountFaction == Light` |
| AC-10 | FR-04, NFR-05 | Panel from AC-01, fake `SelectFactionResult = 1` | Light selected, Confirm tapped | The panel stays; status "That faction is not available"; cards, Confirm and Back interactable; `AccountFaction == null` |
| AC-11 | FR-04, NFR-05 | Panel from AC-01, fake `SelectFactionResult = 99` | Light selected, Confirm tapped | The panel stays; status "Faction selection failed"; controls interactable |
| AC-12 | FR-04, NFR-05 | Panel from AC-01, Light selected | Confirm tapped twice in one frame | `RequestCount("SelectFactionRequest") == 1` |
| AC-13 | FR-01, FR-02, FR-04 | Fake **drops the connection** on `AccountFactionRequest`; separately, on `SelectFactionRequest` | The request times out | Lookup: the server list with status "Cannot reach server". Change: the panel stays open, its controls unlock, and its status reads "Cannot reach server" |
| AC-14 | FR-01, FR-07, NFR-01 | An `AccountFactionResponse` payload `[1, 7]`, the connection staying open | `TryRead` runs; and the fake sends it to a client entering a server | `TryRead` returns `false` with no exception; the client treats the faction as unknown and shows the **roster**, with the faction step skipped and `AccountFaction` `null` |
| AC-15 | FR-03 | Panel from AC-01 | Back tapped | The server list is shown; `RequestCount("SelectFactionRequest") == 0` |
| AC-16 | FR-07 | Each new packet with boundary values (`HasFaction` 0 and 1, `Faction` 0 and 1, `Result` 0 – 2 and 99) | Written, then read back | Every field equals its original; payload sizes 2, 1 and 2 bytes; a truncated payload returns `false` |
| AC-17 | FR-07 | `opcodes.json` with one of the four new names removed, in turn | `OpcodeTable.LoadFromResources()` runs | It throws `InvalidOperationException` naming that opcode |
| AC-18 | FR-03, NFR-06 | `FactionSelectionUI.prefab` under `ScreenCanvas` at 1920 × 1080 | Laid out | Every tap target (both halves, Confirm, Back) at least 126 × 126 units inside the safe area, gaps at least 21; the **Fury** half's centre is left of the canvas centre and the **Light** half's is right of it; `TitleBanner` sits above both shades in sibling order; nothing overlaps |
| AC-19 | FR-03, NFR-04 | The repository | `ScreenPrefabTests` runs | `FactionSelectionUI.prefab` is a prefab asset nested in `CharacterSelectionUI.prefab`, every `FactionSelectionView` reference is wired, and `TheScreenScripts_BuildNoUiInCode` passes with `FactionSelectionView.cs` in scope |
| AC-20 | FR-06 | Fake with `Faction = Light` and 1 character "Hero" | The roster shows with "Hero" selected | `CharacterSelectionView.FactionLabel.text` reads "Faction: Alliance of Light" — the **rendered** text, not just `CharacterProfile.Faction`. An account with **0** characters shows it too |
| AC-21 | FR-08 | Editor Play Mode, demo server | Log in as `normal1`, enter a realm, choose Light; then log in as `admin1` and enter a realm | `normal1`: the panel, then an empty roster with Change Faction interactable. `admin1`: the roster with its 3 characters, no panel, and "Faction: Alliance of Light" for the selected character |
| AC-22 | FR-03, NFR-02 | `FactionSelectionUI.prefab` loaded | Every `MonoBehaviour` under the panel whose namespace starts `ShaiyaMobile` is inspected | None declares `Update`, `LateUpdate`, `FixedUpdate` or `OnGUI`, so an idle frame with the panel open runs no project code (D-16); the walk reaches `FactionSelectionView` and `PlateButton` |
| ~~AC-23~~ | ~~FR-03~~ | — | — | **Retired in v1.1.** The painted artwork carries both factions, so there are no emblem `Image`s to assign (D-15) |
| AC-24 | FR-01, FR-02 | Fake answers nothing on `AccountFactionRequest` but **keeps the connection open**; 1 character on the account | A server is entered | The roster is shown with that character; `AccountFaction` is `null`; the faction panel never opens; **Change Faction is non-interactable**; no `SelectFactionRequest` is sent |
| AC-25 | FR-05 | Fake with `Faction = Light` and 0 characters; the roster shown | **Change Faction** tapped, then the popup dismissed with No | The popup asked "Do you want to go back to where you can select the country?"; after No the roster is unchanged, the panel never opened, and nothing was sent |
| AC-27 | FR-09 | `dev_server.py` running against `PS_GameData`; an account with **no** `UserMaxGrow` row **and no characters** on `ServerID = 1` | The account logs in and enters the realm | The lookup is answered with `HasFaction = 0`; the client shows the faction panel and does **not** reach the roster |
| AC-28 | FR-09 | The same account, panel open | Union of Fury is chosen and Confirm tapped | The dev server answers result `0`; `SELECT Country FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = 1 AND UserUID = <uid>` returns **one** row with `Country = 1` and `MaxGrow = 3`; the roster then shows. Re-entering the realm goes straight to the roster and names the faction |
| AC-29 | FR-09 | An account that already has a `UserMaxGrow` row and at least one character on `ServerID = 1` | A faction change is requested | The dev server answers result `2` (`HasCharacters`) and `UserMaxGrow.Country` is unchanged; no second row is inserted |
| AC-30 | FR-03, NFR-07 | `FactionSelectionUI.prefab` loaded | Its hierarchy is inspected | `Bleed` carries sprite `TA_2D_FactionSelect_Bleed`, `raycastTarget` off, colour **exactly white** (the dimming is in the sprite), and a sibling index **lower** than `Art`, so the bars show blurred artwork and never a black bar |
| AC-32 | FR-03 | `TA_2D_FactionSelect_Backdrop.png` and the prefab | The artwork and the `AspectRatioFitter` are inspected | The backdrop paints **no** Confirm plate and **no** title; `AspectRatioFitter.aspectRatio` equals the asset's own width ÷ height (1672 / 941) so the art is never stretched |
| AC-31 | FR-03, NFR-07 | The panel opened with `Open(null)` | Confirm is on its bronze plate | Confirm's label colour has grayscale **> 0.45**, so a disabled Confirm is still readable on the dark plate |
| AC-26 | FR-03 | `FactionSelectionUI.prefab` loaded | Its hierarchy is inspected | No `Image` under the panel is an emblem or references `TA_2D_Icon_Faction_Light`; `TitleBanner` carries sprite `TA_2D_FactionSelect_Header` with `raycastTarget` off |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A faction byte other than 0 or 1 from the server | `TryRead` fails; treated as no answer, so EC-08 applies | AC-14 |
| EC-02 | Empty data | The account has a faction but 0 characters | The roster (empty), with Change Faction interactable | AC-06 |
| EC-03 | Permission | Change requested while the server sees characters (a race between devices) | `HasCharacters` → the roster with the message; faction unchanged | AC-09 |
| EC-04 | Failure | The **connection drops** during the lookup | `Unreachable` → the server list with "Cannot reach server" | AC-13 |
| EC-04a | Failure | The connection drops during the **change** | The panel stays open and unlocks, status "Cannot reach server"; Back returns to the origin | AC-13 |
| EC-05 | Unexpected behavior | Double tap on Confirm | The busy guard admits one request | AC-12 |
| EC-06 | Invalid input | The server rejects the faction (`InvalidFaction`) | Message; the panel stays and unlocks | AC-10 |
| EC-07 | Unexpected behavior | An undefined result code from a newer server build | "Faction selection failed"; never treated as success | AC-11 |
| EC-08 | Failure | A malformed lookup payload, the connection staying open | As EC-11: faction unknown, the roster, the faction step skipped | AC-14 |
| EC-11 | Failure | The server never answers the lookup but the connection stays open (it does not implement the exchange) | Faction unknown → the roster; the faction step is skipped and the player can enter the realm (D-11) | AC-24 |
| EC-13 | Failure | `sqlcmd` fails or the database is unreachable while the dev server handles a faction request | The error is logged and nothing is answered, so the client falls back to EC-11 (faction unknown → the roster) rather than hanging | AC-27 |
| EC-14 | Unexpected behavior | A faction is chosen for an account whose `UserMaxGrow` row was created between the lookup and the change | `@Insert = 1` would fail on the duplicate, so the dev server re-reads immediately before saving and picks `@Insert` from that read | AC-28 |
| EC-12 | Permission | **Change Faction** on a server that reported no faction | Non-interactable, so the player cannot reach a panel whose Confirm cannot be answered (D-12) | AC-24 |
| EC-09 | Unexpected behavior | Back from the panel | Returns to its origin; nothing sent | AC-06, AC-15 |
| EC-10 | Unexpected behavior | The same faction re-selected from Change Faction | Confirm stays non-interactable; nothing sent | AC-06 |

---

## 12. Testing Strategy

### Unit Testing (EditMode)

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketSerializer` faction structs — `Assets/Tests/EditMode/Network/FactionPacketTests.cs` (new) | Round trips, sizes, truncated payloads, `[1, 7]`, undefined result | AC-14, AC-16 |
| `OpcodeTable` — `OpcodeTableTests` (extended) | 17 names resolve; each new name missing in turn throws | AC-17 |
| `FactionSelectionUI.prefab` — `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (new) | Tap-target sizes, safe area, gaps, left/right sides, banner sprite and sibling order, shade state with nothing chosen and with each side chosen, Confirm's plate | AC-03, AC-18, AC-22, AC-26 |
| `ScreenPrefabTests` (extended) | Prefab asset, nesting, wiring, no UI in code | AC-19 |

### Integration Testing (PlayMode, against `FakeShaiyaServer`)

| Flow | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `GameClient` faction calls — `Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` (new) | Fake faction null / Light; forced results; dropped connection | Return values, `AccountFaction` cache, `Logout` clears it | AC-04, AC-13, AC-14 |
| Screen routing and panel — `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (new) | As each AC | Panel / roster states, request counts, messages, the skip-on-unanswered route and the disabled Change Faction | AC-01 – AC-15, AC-20, AC-24, AC-25 |
| **The Editor demo server** — `Assets/Tests/PlayMode/Network/DemoServerFactionWalkTests.cs` (new, 2026-11-08) | `NetworkSessionManager.EnsureInstance()` starts `EmbeddedDemoServer` and repoints `Config` at it; the test drives it over the real socket | `normal1` reaches the panel then an empty roster with Change Faction live; `admin1` skips the step and names Alliance of Light; `normal2` changes its faction and re-entry skips the panel. Ignored, not failed, when a live server holds the login port | AC-21, FR-08 |
| Touch targets — `ScreenTouchTargetTests` (extended) | The panel open | Every active control ≥ 48 dp | NFR-06 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| ~~MT-01~~ | — | — | **Automated 2026-11-08.** `DemoServerFactionWalkTests.MT01_Normal1_…` and `MT01_Admin1_…`. The plan's "no harness reaches the private demo server" was wrong: `EnsureInstance()` is what starts it, and it publishes the port on `Config` | AC-21 |
| ~~MT-02~~ | — | — | **Automated 2026-11-08.** `DemoServerFactionWalkTests.MT02_Normal2_ChangesItsFaction_AndReEntrySkipsThePanel` | FR-05, FR-06 |
| MT-03 | Android device build | Open the panel on a notched phone | Nothing clipped by the notch; cards and buttons comfortable to tap | NFR-06 |

> **MT-03 is the only manual step left, and it does not gate this ticket.** `FactionSelectionLayoutTests` already measures every control across five device shapes, two of them notched (iOS 1284 × 2778 and the Xiaomi Mi A3's left notch), asserting the 48 dp floor, the safe area and the 8 dp gaps. What a real handset adds is the `Screen.safeArea` the OS actually reports, real finger ergonomics and on-device rendering — worth doing on the next device build, not worth holding the ticket for (owner, 2026-11-08).

| MT-04 | The dev server **rebuilt or run from source** (§14 pitfall) against the local `PS_GameData`; a test account with no `UserMaxGrow` row and no characters on server 1 | Log in, enter the realm, choose Union of Fury, Confirm; then quit the client and enter again | First entry shows the faction panel (not the roster). After Confirm the roster shows. The second entry goes **straight** to the roster and names Union of Fury. `UserMaxGrow` holds one row, `Country = 1`, `MaxGrow = 3` | AC-27, AC-28 |
| MT-05 | The same account after MT-04, now with one character | Try to change faction | Change Faction is live (0 characters) only until a character exists; with one character it is greyed out, and a forced request answers `HasCharacters` with `Country` unchanged | AC-29 |

**Test command** (from `shaiya-mobile/`, the Editor may stay open — it mirrors shadow projects): `.	ools
un-tests.ps1` for both suites, `-Platform EditMode -Filter '.*FactionSelectionLayoutTests.*'` for one fixture. Corrected in v1.1: v1.0 named a macOS path and required closing the Editor.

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
- **Known limitations** (retired Open Questions, 2026-11-08 — none blocks this feature):
  - **No `ps_game.exe` build answers the faction opcodes** (was Q-02). Against a real server the lookup goes unanswered, so the faction step is skipped and the player still reaches the roster (D-11); Change Faction stays disabled (D-12). The provisional opcodes 781 – 784 and **A-02's `Country` encoding** are both settled by one packet capture, whenever someone wires a live server. Until then the feature is exercised through `dev_server.py` and the Editor demo server.
  - **Whether the real server refuses a faction change while characters exist is unverified** (was Q-03). It changes nothing here: the client disables the button (D-01) and the dev server refuses the request (D-19). The `HasCharacters` path is walkable against both.
- **Known pitfalls:**
  - **Opcode names and values together.** A name added to `OpcodeNames.All` without its `opcodes.json` value throws at load and breaks every network test. Add both in one task.
  - **Fake default.** `FakeShaiyaServer.Faction` must default to Light. A fake that answers "no faction" by default sends every existing flow test (`LoginFlowTests`, `SessionManagerWiringTests`) to the panel.
  - **Cross-branch opcodes.** T00007's branch already uses 775 – 778. Keep 781 – 784 so the two `opcodes.json` edits merge as text, not as clashing values.
  - **Hidden dais.** The panel hides the roster and its dais preview. Opening it while the preview camera runs wastes a render target (T00017 FR-05).
  - **Change Faction while busy.** It must not be interactable while `_busy` is set, or a change can start during a list refresh.
  - **A disabled plate is still a plate people read.** `PlateButton`'s idle colours came from Enter Realm (T00017 D-22), where dark brown on bronze is the intended "off" look. On this panel the bronze plate sits over the artwork's own painted Confirm, so a dark-brown label rendered as an empty slab and the two plates read as a doubled button. Any new `PlateButton` must be checked in its **disabled** state, not only its enabled one (D-21).
  - **`Bleed` is not decoration.** With no sprite it is a plain black Image, which is exactly the letterbox the owner reported. It must carry `TA_2D_FactionSelect_Bleed`, untinted (D-20).
  - **A replacement backdrop needs three edits, not one.** Swapping the art means: the `Backdrop` sprite reference, `AspectRatioFitter.aspectRatio` (or the new art is stretched), and a regenerated `Bleed` sprite. Deleting the old file orphans its GUID and the panel renders **empty**, not wrong-looking — easy to miss.
  - **Unity imports a dropped-in PNG as a plain texture.** `textureType: 0`, `spriteMode: 0`: no sprite sub-asset exists, so an `Image` pointing at it resolves to null. UI art must be `textureType: 8` / `spriteMode: 1`; copying a sibling sprite's `.meta` settings is the quickest way to get the rest right.
  - **Do not edit prefab YAML while the Unity Editor holds a scene that instances it.** On 2026-11-08 the Editor reconciled an on-disk prefab edit and saved `CharacterSelect.unity` with `Bleed` and `BackButton` recorded in `m_RemovedGameObjects` — the faction panel's Back button would have vanished at runtime. `ScreenPrefabTests.TheScene_RemovesNothingFromItsScreenPrefab` is what catches it; the fix is to clear those overrides (or revert them in the Editor).
  - **The dev server .exe freezes `dev_server.py` inside itself.** `build_exe.py` passes `--paths <DevServer>` so the module is bundled, which means **a code change needs `python tools/DevServer/build_exe.py` before `dist/ShaiyaDevServer.exe` has it**. Only `opcodes.json` is resolved live from the project (`_find_opcodes()` prefers the project copy over the bundled one), so opcode edits never need a rebuild and code edits always do. Running the stale `.exe` makes FR-09 look unimplemented: opcode 781 falls through to `ignored opcode` and the client takes FR-02's skip path, exactly as before the feature existed. Running `python tools/DevServer/dev_server_gui.py` from source avoids the rebuild entirely and is the faster loop while iterating.
- **Cross-ticket effects:**
  - **T00017:** must land first (A-01). Its Change Faction stays non-interactable there; this ticket wires it (T00017 spec, Minor note, 2026-11-04).
  - **T00007:** spec v1.2 removes its faction step. Creation offers the races of `GameClient.AccountFaction`; `character-options.json`'s faction ids become 0 (Light) and 1 (Fury) to match `AccountFaction`. T00007 plan rev 3, TASK-20.
  - **T00015:** it changes the same screen. Order the three tickets one after another, never in parallel branches.
- **Config / environment:** four `opcodes.json` entries. No package, define, layer or env key.
- **Deployment / rollback:** ships with the client build. Rollback is a `git revert` of the merge. The server stores factions whether or not the client asks, so there is nothing to undo.
- **Review findings:**
  - `design-review v1 #1` (MEDIUM) — **a disabled plate button must dim its label with its plate.** Unity's ColorTint tints only the target graphic, so a `Button` whose label is a child keeps its authored colour and renders as bright text on a washed-out plate. Every such control carries a `PlateButton` with the house pair — idle `(0.78, 0.69, 0.5)`, active `(1, 0.9, 0.6)` — and the screen calls `PlateButton.Sync()` after every `interactable` change → fixed 2026-11-08 on both Back buttons.
  - `design-review v1 #2` (MEDIUM) — **UI textures that ship in `Resources/` need an Android ASTC override.** Without one a device lacking ASTC decompresses to RGBA32. The backdrop uses `textureFormat: 50` (ASTC_6x6), the project's own standard across 509 art textures, not the atlas's more aggressive 53 → fixed 2026-11-08. Takes effect only on a clean APK/AAB rebuild.
  - `verify v1 #1` (BLOCKER) — **the roster must always have a way back to server selection.** Retiring T00017's empty-roster popup removed the only control that left Character Select for an account with no characters, and `CharacterSelectionView.backButton` had never been assigned in either the prefab or the scene, so a new account was trapped the moment it finished choosing a faction. A `BackButton` now sits on `CharacterSelectionUI.prefab` (top-right, 21 from both edges, as T00017 D-05 and this panel's own Back do) and is wired → fixed 2026-11-08.
  - `verify v3 #4` (BLOCKER) — **local debugging scaffolding must never reach a commit, and a guard is never deleted to make testing easier.** Four files were edited together to let a phone reach a PC's dev server: the release-build refusal in `IsPermittedUnderNonConfidentialCipher`, the `BuildMode.IsDevelopment` gates on the server-config button and on the stored host override (AC-37), the dev server's loopback bind, and its exclusive-port bind. Three of the five hunks deleted a guard and two turned suites red. The branch was kept clean by committing this ticket's files alone, and the tree was then restored — **surgically** where a file also held a legitimate change → fixed 2026-11-08. Where device testing needs a different host, it belongs behind a build-mode gate, never behind a removed check.
  - `verify v3 #5` (REQUIRED FIX) — **an acceptance criterion worded about what the player sees is verified against the rendered text, never the model.** AC-21's end-to-end walk asserted `CharacterProfile.Faction` and `GameClient.AccountFaction` while the criterion names "Faction: Alliance of Light" on screen, so it would have passed with no label in the prefab at all — the same defect as `verify v2 #3`, reintroduced in the fixture written to close it → fixed 2026-11-08.
  - `verify v2 #3` (REQUIRED FIX) — **the roster must render the faction, not merely carry it in the model.** The value had been set on `CharacterProfile` since the first build while nothing on screen showed it, because FR-06 named a panel the owner had deleted (T00017 D-14). A test that asserts `SelectedProfile.Faction` does not verify this; assert the rendered `CharacterSelectionView.FactionLabel.text` → fixed 2026-11-08 (D-26).
  - `code-review v1 #1` (MEDIUM) — **the prefab is the single source of the panel's geometry** (NFR-04). `FitBackdropToScreen` may move only what depends on the device — the full-screen bleed of `Backdrop` and the two shades, and the x of anything measured from the centre line — and must never write a size, an offset or a vertical band over what the prefab authors, or editing the panel in the Editor silently does nothing → fixed 2026-11-08.
  - `code-review v1 #2` (MEDIUM) — **`FactionSelectionView` must not be `[ExecuteAlways]`**: it writes eight sibling `RectTransform`s, so running at edit time dirties the scene on open → fixed 2026-11-08. **`SafeAreaAdapter` must keep its `[ExecuteAlways]`**, although the same finding asked for it to go: without it `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` (R00001 AC-17, 0 B per frame) fails, because the HUD relies on the safe area already being applied when play begins → **not changed**, recorded at `SafeAreaAdapter.cs:9-13`.
  - `verify v1 #2` (REQUIRED FIX) — **a dev-server database failure must leave the lookup unanswered, not answer `HasFaction = 0`** (EC-13). Answering it means "never chosen" and opens the faction panel, whose Confirm the same broken database then refuses; only silence makes the client skip the step and reach the roster → fixed 2026-11-08.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00017 (and T00015, in the owner's chosen order) is merged before this ticket starts, and T00018 branches from it | `CharacterSelectionUI.prefab` and `CharacterSelectScreen.cs` conflict; the layout's Back / status positions do not exist yet | **Confirmed 2026-11-07** — T00017 merged (`63fba02`, PR #11) and `main` is merged into `T00018` (`f81ff9d`) |
| A-02 | The wire faction equals `UserMaxGrow.Country`, with 0 = Light and 1 = Fury | Two enum values swap; a data-only change in `PacketSerializer` | **Unconfirmed, and the evidence now points the other way.** The server's only written country legend is `Server Files/PSM_Client/Bin/Data/Obelisk.ini:3` — `Default Country (0=Neutral , 1=Light, 2=Fury)`. That is territory ownership rather than an account's faction, so it is strong but not conclusive; nothing anywhere supports `0 = Light, 1 = Fury` except this client's own enum. The database cannot settle it either: `usp_Create_Char_R` takes `@Family` and **no** `@Country`, so the faction gate lives in `ps_game.exe`. **Deliberately not changed** (owner, 2026-11-08): this stack is self-consistent, the mapping is unobservable until a real server answers the opcodes, and the correction stays one line at `PacketSerializer.cs:13`. Settled by **Q-02**'s capture, not by MT-04 — our own write proves only our own round trip |
| A-03 | `ps_game.exe` answers a faction lookup after game authentication, separately from the character list, as its procedures are separate | The lookup moves into another packet; FR-01's request changes shape, not its behaviour | Unconfirmed — Q-02 |
| A-04 | "Human · Elf" (Light) and "Vail · Deatheye" (Fury) are the races to name, matching T00004's prefabs and T00007's options | Card text changes in the prefab | `Assets/Art/Generated/Prefabs/`; T00007 `character-options.json` |
| A-05 | Demo accounts `normal1` – `normal5` may become "new accounts" (no faction, 0 characters) in the Editor demo | Another demo account is chosen; one `EmbeddedDemoServer` table | Demo-only behaviour |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | The panel shows automatically only when the account has no faction on the server. Afterwards, Change Faction reopens it while the account has 0 characters there | Show it whenever the account has 0 characters; choose once, never changeable | Owner decision, 2026-11-04. Matches `usp_Save_Char_Country_E`'s update path and the button in the Figma design |
| D-02 | T00007's creation drops its faction step and offers only the account faction's races | Keep the step, locked to the account's faction | Owner decision, 2026-11-04; recorded in T00007 spec v1.2 |
| ~~D-03~~ | ~~Build now in Character Select's style with stand-in art; emblems and a frame later~~ | — | **Superseded in v1.1** by D-15: the owner delivered the artwork and the Figma design instead |
| D-04 | The faction step is a panel inside `CharacterSelect.unity` (`FactionSelectionUI.prefab` nested in `CharacterSelectionUI.prefab`) | A `FactionSelect.unity` scene | Server selection and the roster already live on this screen, with the connection, the server list and Back. A scene load between two round trips adds a transition and state hand-over for nothing |
| D-05 | A separate faction request / response | A field in `CharacterListResponse`; an unsolicited push | It mirrors the server's separate procedures, leaves the existing packets unchanged (T00007 A-04 calls a list change Major), and fits `SendAndWait` |
| D-06 | Provisional opcodes 781 – 784 | Other numbers | Continues the character block after T00005's `SetNameColor` pair at 779 – 780 (T00005 D-09, T00007 D-02 precedent). **Corrected in v1.1:** v1.0 said 779 – 782, which collided with `SetNameColorRequest` / `SetNameColorResponse` |
| D-07 | The client caches the server's last answer on `GameClient` for the session and stores nothing | `PlayerPrefs`; taking the player's choice before the server answers | Server authority (`mobile-game.md` §2.C). T00007 v1.2 reads the same cache |
| D-08 | Two authored cards, not cards spawned from data | Spawning from `character-options.json` | The game has exactly two factions; only server-driven content is generated (T00005 D-16) |
| D-09 | Tap selects, **Confirm** sends | Send on tap; a confirmation popup | One deliberate step. A popup adds a third tap without new information, and the choice can be changed while the account is empty (D-01) |
| ~~D-10~~ | ~~Both emblem `Image`s stay inactive until Q-01's art arrives~~ | — | **Retired in v1.1** by D-15: the panel has no emblem `Image`s at all |
| D-11 | An unanswered or malformed lookup on a **still-open connection** means "faction unknown", not "server unreachable": the faction step is skipped and the player reaches the roster | Bouncing to the server list (v1.0); showing the panel anyway | Owner decision, 2026-11-07. No `ps_game.exe` build answers the faction opcodes until Q-02 lands, so v1.0's rule locked the player out of their own dev server entirely. Showing the panel instead would strand them: a server that cannot answer the lookup cannot answer Confirm either. A dropped socket is still a real outage and keeps "Cannot reach server" |
| D-12 | **Change Faction** is non-interactable whenever `AccountFaction` is `null` | Leaving it live and failing on Confirm | Owner decision, 2026-11-07. Under D-11 an empty account on an unsupported server reaches the roster with no faction; a live button would open a panel whose Confirm can never be answered. The button returns by itself once Q-02 lands |
| D-13 | A half is shaded exactly when it is not the selected one, so **both** are shaded with nothing chosen, and Confirm is gated on a selection | v1.0's outlines with both halves bright; keeping the original client's always-live OK with sysmsg 5124 | Owner decision, 2026-11-07: the panel should read as "nothing chosen yet" and the proceed button should turn gold only once a side is picked. This supersedes the sysmsg 5124 message, which becomes unreachable once Confirm is gated |
| D-14 | **Change Faction** asks the original client's question (sysmsg 10098) before opening the panel | Opening the panel directly (v1.0 D-09) | Matches the original client (Shaiya Core v1.4) and gives a way back out of a destructive-looking action. D-09 still holds inside the panel: tap selects, Confirm sends |
| D-15 | The panel is the owner's painted artwork — a header banner over two painted halves, **Union of Fury left, Alliance of Light right** — with no `GlassCard`s, no TMP title and no emblem `Image`s | v1.0's two `GlassCard` cards under a TMP title, Light left | Owner's mockup (2026-11-06) and then the Figma design (node 31:11, 2026-11-07). The names and races are painted into the art, so the separate labels and emblems have nothing left to show |
| D-17 | `dev_server.py` writes the chosen faction for real, through `usp_Save_Char_Country_E` | Refusing the change as read-only; holding the faction in memory for the session; hand-written `INSERT` / `UPDATE` | Owner decision, 2026-11-07. Calling the server's own procedure is the lowest-divergence option: the insert-or-update rule stays in one place and cannot drift from what `ps_game.exe` does. A refusal makes the flow unwalkable, and an in-memory faction cannot prove AC-05 ("the server keeps it") across a restart and only duplicates `EmbeddedDemoServer`. The read-only stance is narrowed, not dropped: this is the single sanctioned write, and the repository already ships SQL that writes to these databases (`seed_admin1_roster.sql`, `repoint_priest_weapon.sql`, `fix_gamedefs_path.sql`) |
| D-18 | `MaxGrow` is left entirely to the procedure, which hardcodes **3** on insert | Choosing a game mode in the dev server; adding a column default | `UserMaxGrow.MaxGrow` is `NOT NULL`, so a new row needs a value — and the procedure already supplies one. Game mode is §4 Not Included, so the dev server must not decide it |
| D-19 | The dev server refuses a change for an account that already has a character on that server, with `HasCharacters` | Letting the write through; leaving it to the client's own guard | Mirrors the client's D-01 rule so the `HasCharacters` path (EC-03, AC-09) is walkable against a real database. The real server's own rule is still Q-03 |
| D-20 | The bars are filled by `Bleed` with a **pre-blurred, pre-dimmed** copy of the backdrop (`TA_2D_FactionSelect_Bleed.jpg`), the `Image` left untinted | A flat colour (what it was: black); the unblurred backdrop stretched and tinted to 32%; `EnvelopeParent` on `Art`, centred or bottom-aligned | Owner, 2026-11-07 / 11-08: the panel must fill the screen as Login does, and all three alternatives were seen and rejected. Black is the original bug. The unblurred stretch showed a distorted zoom of the same picture down each edge. `EnvelopeParent` fills honestly but **crops the characters' heads** — centred it also cuts the blurbs, and bottom-aligned it still cut the heads and pushed the Light card outside the safe area, failing `ScreenTouchTargetTests`. Blur hides the stretch, so the bars read as depth and **nothing is cropped**. The sprite is 688 × 387 on purpose: detail behind a heavy blur is wasted memory |
| D-22 | The backdrop is `TA_2D_FactionSelect_Backdrop.png` (1672 × 941), which paints no Confirm plate and no title, and `AspectRatioFitter.aspectRatio` follows the asset | Keeping the earlier `.jpg`, whose art painted both | Owner delivered it 2026-11-08, which **closes Q-04**: with no painted plate the live `PlateButton` is the only Confirm, and with no painted title `TitleBanner` is the only header, so neither can read as doubled. The ratio is asset-derived because a hardcoded one silently stretches the next backdrop |
| D-21 | The faction Confirm's disabled label is a muted gold, not Enter Realm's dark brown | Keeping T00017 D-22's `(0.22, 0.13, 0.02)` for consistency | D-13 put a first visit on the bronze plate for the first time, where that colour is unreadable: the button rendered as an empty slab over the artwork's painted Confirm. Consistency with Enter Realm is worth less than a control the player can read |
| D-26 | The roster names the faction on **its own label** on `CharacterSelectionView`, not on `CharacterInformationView` | Placing `CharacterInformationView` back on the screen; adding a row to the owner-built `CharacterSidePanel.prefab`; folding the faction into the status line | Owner, 2026-11-08, after verify v2 #3 showed the roster never rendered the faction at all. `CharacterInformationView` was **deleted from the screen by the owner** (T00017 D-14), and re-adding it fails `ScreenPrefabTests.EveryInspectorReference_IsWired` with 21 unwired fields — closing those means building T00017's unbuilt stats panel. The side panel was rejected because D-11 pins it to exact row heights and 23-unit gaps in owner-built art. One label on the roster root, in the clear band between the logo and the dais, keeps the requirement and touches neither |
| D-24 | Both Back buttons are the painted bronze plate in a 300 × 126 hit area, drawn `preserveAspect` | The flat generated pill `Screen_Pill_128x64_…` stretched into a 126 × 126 square; the painted `ServerBtn_cancel` sheet; placing Back beside Confirm | Owner, 2026-11-08: the pill was the only thing on the panel from a different design language, and its dark-brown label on mustard was unreadable. Beside Confirm it covered the Union of Fury blurb, so the corner stays. `preserveAspect` keeps the plate undistorted while the rect keeps the 48 dp floor |
| D-25 | T00017's empty-roster popup is retired. An empty roster shows the plates reading "Empty Slot", a status line of `"<realm> — create a character"`, and the roster's own **Back** | Keeping the popup; keeping it with its text removed | Owner, 2026-11-08: "a new account naturally has no character yet, so it needs to create one" — the popup announced the obvious and covered the roster. Its button was the only way off the screen, so `CharacterSelectionUI.prefab` gained a real `BackButton` in its place (verify v1 #1); without that the account this feature creates was trapped |
| D-23 | With no `UserMaxGrow` row but characters on the server, the dev server answers the faction those characters are on, derived from `Chars.Family` (0 Human, 1 Elf → Alliance of Light; 2 Vail, 3 Deatheater → Union of Fury) | Answering `HasFaction = 0`, as FR-09 first said; writing a `UserMaxGrow` row on the fly to make the answer true | **Spec error found by verify run v1 (Case 1).** FR-09's "no row = never chosen" and D-19's refusal cannot both hold: together they send such an account to a panel whose Confirm the same server must refuse, so the panel returns on every entry and nothing is ever saved. `ps_game.exe` writes the row before the first character exists, so the state only arises for characters inserted straight into the database — which is how a dev install gets its characters. The mapping is the one `PacketSerializer.cs:42` already states, and nothing is written: the answer is derived |
| D-16 | AC-22's idle budget is proved **by construction** — no frame callback on any of the panel's scripts — rather than measured over 120 frames | A 120-frame `Is.Not.AllocatingGCMemory()` run in PlayMode | A rendered frame also carries the engine's own allocation, which this feature does not control; `HudAllocationTests` measures in a tight loop for the same reason. Absence of `Update` / `LateUpdate` / `FixedUpdate` / `OnGUI` is the part this feature owns and is checkable in EditMode |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~The two faction emblems~~ | — | **Closed in v1.1.** Answered by the owner's artwork and the Figma design (D-15); the panel has no emblem slots to fill |
| ~~Q-02~~ | ~~Real opcode values and layout of the server's faction exchange; the `Country` encoding~~ | — | **Retired 2026-11-08 into §14 Known limitations.** It never blocked anything (D-11 skips the step on any server that does not answer), it cannot be answered from this repository, and it belongs to whoever wires a real `ps_game.exe`. A-02 rides with it |
| ~~Q-04~~ | ~~The artwork paints its own Confirm plate and title~~ | — | **Closed 2026-11-08.** The owner delivered a backdrop that paints neither (D-22), so the live button and `TitleBanner` are each the only one of their kind |
| ~~Q-03~~ | ~~Does `ps_game.exe` refuse a change while characters exist?~~ | — | **Retired 2026-11-08 into §14 Known limitations.** The client disables the button (D-01) and the dev server refuses the request (D-19), so the answer changes no code here |

> **No Open Questions remain.** Q-01 and Q-04 were answered by the owner's artwork; Q-02 and Q-03 are retired to §14 **Known limitations** because neither can be answered from this repository and neither changes code here.

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.2 | 2026-11-08 | Minor | Review findings recorded — `/webkit-fix T00018 --verify` (run v3): #4, #5 | #4 the device-testing scaffolding, discharged on both the branch and the tree, with the `#if UNITY_EDITOR` guard on `EmbeddedDemoServer` kept; #5 AC-21's walk now asserts the rendered `FactionLabel.text`. `verify.md` recomputed to **✅ PASS** as fix pass v3.1, recommendation **READY FOR MERGE**. EditMode 489/489, dev server 26/26, PlayMode 157/158 (the one failure a pre-existing `InputAllocationTests` flake) | §14 |
| 1.2 | 2026-11-08 | Minor | Review findings recorded — `/webkit-fix T00018 --verify` (run v2): #3 | Fixed in fix pass **v2.2** after v2.1's attempt was reverted: FR-06 moved off `CharacterInformationView` onto `CharacterSelectionView.factionLabel`, so T00017 **D-14** stands and the requirement is met as written. AC-20, AC-08 and the empty-roster case now assert the **rendered** text, closing the model/text gap that kept the suite green while the requirement was unmet. `verify.md` recomputed to ✅ PASS (scoped), recommendation **FULL VERIFY BEFORE MERGE** | §14 |
| 1.2 | 2026-11-08 | Minor | Review findings recorded — `/webkit-fix T00018 --design-review` (run v1): #1, #2 | Both fixed and closed by regression tests; #2 as an equivalent change (ASTC_6x6 over the atlas's ASTC_12x12). `design-review.md` recomputed to **APPROVED** as fix pass v1.1. Modern Enhancement Ideas were **not** applied — the `--design-review` contract marks them never-applied, and the three are a separate ticket, a shared-component refactor and an unspecified feature | §14 |
| 1.2 | 2026-11-08 | Minor | **FR-06 moved off the deleted information panel onto the roster's own label** (**D-26**): §2 Goal 5, §4 Included, FR-06, Flow 2 step 2, Flow 3 step 3, **AC-08** and **AC-20** all amended to name `CharacterSelectionView.FactionLabel`, and AC-20 now demands the **rendered** text. §14 records the rule | Owner decision, 2026-11-08, after verify v2 Finding #3 found the roster had never shown the faction: FR-06 named `CharacterInformationView`, which T00017 D-14 says the owner deleted from the screen. The requirement is unchanged — the roster still names the faction — so this is a UI adjustment, not a new behaviour | §2, §4, §5, §6 (FR-06), §10 (AC-08, AC-20), §14, §15, §16 |
| 1.2 | 2026-11-08 | Minor | **Ticket closed.** Owner approved v1.2 and asked for the remaining items to be decided rather than asked. MT-01 and MT-02 **automated** as `DemoServerFactionWalkTests` (§12), so the demo-server walk is no longer manual; **Q-02 and Q-03 retired** into §14 Known limitations, emptying §15; **A-02** recorded as probably wrong with the `Obelisk.ini` evidence and deliberately left unchanged; **D-24** and **D-25** record the Back button's painted plate and the retired empty-roster popup; §8's `BackButton` row corrected to the 300 × 126 build; MT-03 noted as the one manual step that does not gate the ticket | Nothing blocked the feature: Q-02 and Q-03 cannot be answered from this repository and change no code here, and A-02's correction stays one line whenever a real server is wired. Suites at close: EditMode 486/486, PlayMode 158/158, dev server 26/26 | Metadata, §8, §12, §14, §15, §16 |
| 1.2 | 2026-11-08 | Minor | Review findings recorded — `/webkit-fix T00018 --code-review` (run v1): #1, #2 | #1 fixed; #2 fixed for the panel and **declined** for `SafeAreaAdapter`, whose `[ExecuteAlways]` is required by R00001's AC-17. #3 – #6 are dev-tool and repository hygiene and need no spec rule | §14 |
| 1.2 | 2026-11-08 | Minor | Review findings recorded — `/webkit-fix T00018 --verify` (run v1): #1, #2 | Both fixed and closed by their own regression tests; `verify.md` recomputed to ✅ PASS as fix pass v1.1 | §14 |
| 1.2 | 2026-11-08 | Minor | Four specification errors corrected in place by verify run v1 (Case 1): FR-04's `Unreachable` bullet and NFR-05's target now match EC-04a / AC-13 (the panel stays open — v1.1 changed this and both were missed); §8's `ConfirmButton` layout row no longer describes the painted plate D-22 removed; **FR-09** and **AC-27** no longer read a missing `UserMaxGrow` row as "never chosen" for an account that has characters, with **D-23** recording why; and §8's component table gains `SafeAreaAdapter`, which AC-30 depends on | Each is the spec contradicting itself. FR-09 vs D-19 was the one with teeth: an account with characters and no row was sent to a panel whose Confirm the same server had to refuse, so it met the panel on every entry and the choice could never stick. No requirement moved and no code changed | §6 (FR-04, FR-09), §7, §8, §10 (AC-27), §15, §16 |
| 1.2 | 2026-11-08 | Minor | Backdrop replaced with `TA_2D_FactionSelect_Backdrop.png` (1672 × 941), which paints no Confirm plate and no title: **D-22** added, **Q-04 closed**, **AC-32** added, §8's layout rows and **D-20** / **AC-30** corrected to the pre-blurred `Bleed` sprite, and three §14 pitfalls added (three edits per art swap, PNG import settings, editing prefab YAML with the Editor open) | The owner supplied the re-export Q-04 was waiting for, which removes the doubled button and doubled banner at the source. D-20 and AC-30 described a tint that no longer exists: the bars now use a blurred sprite, because filling by cropping cut the characters' heads | §8, §10, §14, §15, §16 |
| 1.2 | 2026-11-08 | Minor | `Bleed` and `Art` added to §8's layout table with their real roles; FR-03 now requires the Confirm label to stay legible in both states; **NFR-07**, **AC-30**, **AC-31**, **D-20**, **D-21** and two §14 pitfalls added; **Q-04** opened for the artwork's painted Confirm | The panel showed black bars because `Bleed` had no sprite, and D-13's gating put the Confirm on the bronze plate where T00017's dark-brown idle label is unreadable — together they read as a doubled, empty button (owner, 2026-11-07). Both are fixed in the prefab; the painted Confirm in the art remains and needs the designer | §6 (FR-03), §7, §8, §10, §14, §15, §16 |
| 1.2 | 2026-11-07 | Minor | Recorded the dev-server `.exe` staleness pitfall in §14 and tightened MT-04's precondition to say the build must carry the change | The `.exe` bundles `dev_server.py`, so TASK-18 / TASK-19 are invisible until it is rebuilt; MT-04 against a stale build would read as FR-09 failing. No requirement changed | §12, §14, §16 |
| 1.2 | 2026-11-07 | Major | `tools/DevServer/dev_server.py` answers both faction requests from `PS_GameData` and writes the chosen faction through `usp_Save_Char_Country_E` (FR-09, D-17 – D-19). §4's "no server or database change" exclusion is narrowed to except this one development tool; no schema change and no other write. Both procedure signatures were read from the local instance and recorded in §8 | The dev server ignored opcode 781 (`dev_server.py:276`), so every account fell into v1.1's skip path and an account with no faction could never reach the panel against real data. Impact: AC-27 – AC-29, EC-13, EC-14, MT-04 and MT-05 are new; A-02 gains a way to be confirmed | §4, §6 (FR-09), §8, §10, §11, §12, §15, §16 |
| 1.1 | 2026-11-07 | Major | An unanswered faction lookup on a live connection now skips the faction step and lets the player into the roster instead of bouncing to the server list (D-11); **Change Faction** is disabled while the faction is unknown (D-12); both halves are shaded until one is chosen and Confirm is gated on a selection, retiring the sysmsg 5124 message (D-13); **Change Faction** asks sysmsg 10098 first (D-14); the panel is the owner's painted artwork with Union of Fury **left** and Alliance of Light **right**, with no `GlassCard`s, title or emblems (D-15, retiring D-10 and closing Q-01); AC-22 is proved by construction (D-16); the opcodes are corrected to 781 – 784 | Owner, 2026-11-07: no `ps_game.exe` build answers the faction opcodes, so v1.0's failure rule locked the player out of their own dev server — "dapat maka enter siya". The panel changes record the artwork and gating the owner asked for, which the code had already moved to without the spec following. Impact: AC-03, AC-13, AC-14, AC-18 and AC-22 change meaning; AC-23 is retired; AC-24 – AC-26 are new; Q-02 no longer blocks anything | §5, §6 (FR-01, FR-02, FR-03, FR-05, FR-07), §8, §10, §11, §15, §16 |
| 1.0 | 2026-11-04 | Initial | Created specification | — | All |
