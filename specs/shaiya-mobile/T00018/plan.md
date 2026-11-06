# Implementation Plan — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00018 |
| Feature Name | Faction Selection (Alliance of Light / Union of Fury) |
| Specification | `.agents/specs/shaiya-mobile/T00018/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 3 |
| Created Date | 2026-11-04 |
| Plan Status | In Progress |

> Revision 2 brings the plan to spec v1.1 (owner decisions 2026-11-06). Q-01 is answered and TASK-10 retired. The 2026-11-06 `/webkit-implement` run already built most of TASK-12 and TASK-13; what each still lacks is named in its Change. TASK-05 and TASK-11 close on the owner's Editor checks MT-01 / MT-02.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# mobile), resolved by `shaiya-mobile/Assets/` and `ProjectSettings/` (`core/project-gate.md`) |
| Backend | None in this repository — `ps_game.exe` and `PS_GameData` are used as they are (spec §8 Backend, Database) |
| Frontend | Unity 6000.6.7f1, URP, uGUI + TextMeshPro; assemblies `Network` (`Assets/Scripts/Network/`) and `UI.Screens` (`Assets/Scripts/UI/Screens/`); scene `Assets/Scenes/CharacterSelect.unity` |
| HTTP client | N/A — framed TCP through `GameClient.SendAndWait` (`GameClient.cs:165`) |
| State | `GameClient.AccountFaction` (session cache, spec D-07); `FactionSelectionView.Selected` / `Current`; `CharacterSelectScreen._busy` |
| Database conventions | N/A — the client opens no database connection |
| Design system | Editor-authored prefabs (T00005 D-16): `PlateButton` (Enter Realm's gold / bronze plates), `Popup.prefab` + `PopupController`, `CardPalette`, `CanvasMetrics` (1 dp = 2.625 units); the faction art is the owner's mockup (spec D-11) |
| Reference implementation | Packets and client: T00005's `CharacterListRequest` / `RequestCharacterListAsync` (`GameClient.cs:129-138`). Screen flow: `CharacterSelectScreen.SelectServerAsync` (`:184-222`). Views: `CharacterSelectionView` / `ServerConfigPopup` (prefab-bound `[SerializeField]`s). Flow tests: `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` on `NetFixture` |
| Checks | Compilation through the test runs below; `node .agents/scripts/check-changed.mjs` does not apply |
| Tests | Unity Test Framework, batch mode, from the repository root: `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testCategory '!ArtPipeline' -testResults <file>` (add `-nographics` for EditMode), then `-testPlatform PlayMode`; one fixture with `-testFilter`. About 3.5 and 2 minutes; the `ArtPipeline` category (about 29 minutes) runs only when art changes (owner, 2026-11-06). The Unity Editor must be closed. **Pre-existing failures:** none in the 2026-11-06 run (EditMode 438/438, PlayMode 149/149). **Unity side effect:** batch runs rewrite `ProjectSettings/ProjectSettings.asset` (drop `SENTIS_ANALYTICS_ENABLED`); restore it after each run. The private `EmbeddedDemoServer` has no test harness, so it is checked manually (MT-01), as T00007's AC-20 is The dev server's tests run with Python's standard library: `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'` from `shaiya-mobile/` (database mocked) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Faction data on the client | `grep -rn -i "faction\|country" Assets/Scripts --include="*.cs"` | `CharacterProfile.Faction` (`:60`), `CharacterInformationView.faction` (`:36,106`), `CharacterActionsView.changeFaction` (`:16`); no packet, opcode or client method | EXTEND those three; CREATE the network half |
| Faction storage on the server | Read-only `INFORMATION_SCHEMA.COLUMNS` and `OBJECT_DEFINITION` on `shaiya-mssql` | `PS_GameData.dbo.UserMaxGrow`; `usp_Read_User_MaxGrow_R`, `usp_Save_Char_Country_E` | REUSE as the contract's source (spec §3); no client access |
| Opcode registration | `Assets/Scripts/Network/OpcodeTable.cs:8-27`, `Assets/Resources/Network/opcodes.json` | 13 names; `All` validated at load. Rev 2: `main` now holds 19 names, 775 – 780 taken by T00017 | EXTEND (+4, values 781 – 784) |
| Packet structs | `Assets/Scripts/Network/PacketSerializer.cs` | Hand-written `Write` / `TryRead` per struct | EXTEND (+4 structs, +2 enums) |
| Request / response method | `grep -n "public .*Async\|SendAndWait" Assets/Scripts/Network/GameClient.cs` | `RequestCharacterListAsync:129`, `EnterCharacterAsync:141`, `SendAndWait:165` | EXTEND on the same pattern |
| Faction panel | `ls Assets/Scripts/UI/Screens/`, `ls Assets/Prefabs/UI/*/` | None. Figma file `7x7zBTJiNFpHGxcWyUWStE` has no faction frame (pages `0:1`, `31:11`, `35:21`) | CREATE `FactionSelectionView` + `FactionSelectionUI.prefab` |
| ~~Card plate~~ | `Assets/Prefabs/UI/Common/GlassCard.prefab` | The login card (logo crest, glass layers) | Not used (rev 2, spec D-11): the mockup paints the sides |
| Confirm plates | `PlateButton.cs`; `CharacterActions.prefab` `ReadyButton` | Enter Realm's gold / bronze plates with label colours (T00017 D-22) | REUSE (Confirm copies its look) |
| Faction art | `find Assets -iname "*faction*"`; `Shaiya Core Stable v1.4` client `Interface/TA_2D_Country*` (read-only, via `tools/asset-extractor/staging`) | `TA_2D_Icon_Faction_Light.png` 56 × 52; the original Country art; the owner's mockups `Assets/UI/TA_2D_FactionSelect_{Concept,2DVisual,2DVisual_Exact}.jpg` | REUSE `TA_2D_FactionSelect_2DVisual.jpg` as `Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.jpg` (spec D-11) |
| Change Faction question | `Assets/Prefabs/UI/Common/Popup.prefab`, `PopupController.cs`; `EmptyRosterPopup.prefab` (a variant) | A shared card popup with title, message, OK and Cancel | EXTEND: `ChangeFactionPopup.prefab` as a variant (spec D-12) |
| Original behaviour | `Shaiya Core Stable v1.4` `sysmsg-uni.txt` (UTF-16, read-only) | 5124 "must choose Union(Alliance)."; 10098 "do you want to go back to where you can select the country?" | REUSE the two texts (spec §8 Messages) |
| Screen host | `grep -l <CharacterSelectScreen.cs guid> Assets/Prefabs/UI/*/*.prefab` | `CharacterSelectionUI.prefab` holds `CharacterSelectScreen` and `CharacterSelectionView` | EXTEND — nest the panel there |
| Test fake | `grep -n "public " Assets/Tests/Shared/FakeShaiyaServer.cs` | Fields per answer (`Characters`, `EnterOk`, …), `ReceivedBytes`; no per-opcode count | EXTEND (+`Faction`, +`SelectFactionResult`, +`RequestCount`) |
| Editor demo server | `NetworkSessionManager.cs:195-320` | 11 demo accounts; one canned 3-character list | EXTEND (spec FR-08) |
| Database-backed dev server | `grep -n "elif opcode\|def refuse\|def query" tools/DevServer/dev_server.py`; `tools/DevServer/test_dev_server.py`; read-only `usp_Read_User_MaxGrow_R` on `shaiya-mssql` | Handlers for login, auth, list, enter and the edits; no faction branch, so the lookup is logged "ignored opcode" and the client times out. Tests mock `query` and use a `FakeSock`. The procedure reads `Country` by `ServerID` and `UserUID` with no `Del` filter | EXTEND (spec FR-08, D-15) |
| Flow test base | `Assets/Tests/PlayMode/Network/NetFixture.cs`, `LoginFlowTests.cs` | Fake + client + screen harness | REUSE |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs` | Modify | TASK-01 | FR-07 |
| 2 | `shaiya-mobile/Assets/Resources/Network/opcodes.json` | Modify | TASK-01, TASK-12 | FR-07, D-06 |
| 3 | `shaiya-mobile/Assets/Tests/EditMode/Network/OpcodeTableTests.cs` | Modify | TASK-01, TASK-12 | AC-17, AC-24 |
| 4 | `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-02 | FR-07 |
| 5 | `shaiya-mobile/Assets/Tests/EditMode/Network/FactionPacketTests.cs` **(new)** | Create | TASK-02 | AC-14, AC-16 |
| 6 | `shaiya-mobile/Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-03 | FR-08 |
| 7 | `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` | Modify | TASK-04 | FR-01, FR-04, D-07 |
| 8 | `shaiya-mobile/Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` **(new)** | Create | TASK-04 | AC-04, AC-13, AC-14 |
| 9 | `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-05 | FR-08 |
| 10 | `shaiya-mobile/Assets/Scripts/UI/Screens/FactionSelectionView.cs` **(new)** | Create | TASK-06, TASK-13 | FR-03 |
| 11 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` **(new)** | Create | TASK-06, TASK-13 | FR-03 |
| 12 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | Modify | TASK-06, TASK-07, TASK-13 | FR-03, FR-05 |
| 13 | `shaiya-mobile/Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` **(new)** | Create | TASK-06, TASK-13 | AC-03, AC-18, AC-22 |
| 14 | `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-06, TASK-13 | AC-19 |
| 15 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-07, TASK-08, TASK-13 | FR-01 – FR-06 |
| 16 | `shaiya-mobile/Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` **(new)** | Create | TASK-07, TASK-08, TASK-13 | AC-01 – AC-15, AC-20, AC-25 |
| 17 | `shaiya-mobile/Assets/Tests/PlayMode/UI/ScreenTouchTargetTests.cs` | Modify | TASK-07, TASK-13 | NFR-06 |
| 18 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterActionsView.cs` | Modify | TASK-08 | FR-05 |
| ~~19~~ | ~~`shaiya-mobile/Assets/Resources/UI/CharacterSelect/` (Q-01 emblems)~~ | — | ~~TASK-10~~ | Retired in rev 2: no emblems (spec D-11) |
| 20 | `shaiya-mobile/Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.jpg` **(new)** | Create | TASK-13 | FR-03, D-11 |
| 21 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/ChangeFactionPopup.prefab` **(new)** | Create | TASK-13 | FR-05, D-12 |
| 22 | `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | Modify | TASK-02 | FR-07 (its registry-coverage list) |
| 23 | `shaiya-mobile/tools/DevServer/dev_server.py` | Modify | TASK-14 | FR-08, D-15 |
| 24 | `shaiya-mobile/tools/DevServer/test_dev_server.py` | Modify | TASK-14 | AC-26, AC-27, AC-28 |

Each new file ships with its `.meta`.

---

## 4. Phase 1 — Preparation

- **Goal:** the four opcodes exist as data.
- **Exit check:** `-testPlatform EditMode -testFilter ShaiyaMobile.Tests.EditMode.Network.OpcodeTableTests` green, AC-24's value assertions included.

- [x] **TASK-01 — Register the four faction opcodes as data**
  - **Files:** `Assets/Scripts/Network/OpcodeTable.cs` (Modify); `Assets/Resources/Network/opcodes.json` (Modify); `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify)
  - **Change:**
    - **Names.** `AccountFactionRequest`, `AccountFactionResponse`, `SelectFactionRequest` and `SelectFactionResponse` as `const string` on `OpcodeNames` and in `OpcodeNames.All`.
    - **Values.** Their `opcodes.json` entries 779 – 782 (spec §8 Opcodes), added in the same task (spec §14 pitfall).
  - **Test:** `OpcodeTableTests`: all names resolve; removing each new name in turn throws `InvalidOperationException` naming it.
  - **Covers:** FR-07, D-06, AC-17
  - **Depends on:** §9 step 1
  - **Done when:** the fixture is green

- [ ] **TASK-12 — Opcode values 781 – 784 (spec v1.1)**
  - **Files:** `Assets/Resources/Network/opcodes.json` (Modify); `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify)
  - **Change:**
    - **Values.** The four faction entries are 781 – 784 (spec D-06, §8 Opcodes); no other entry changes. In the working tree since the 2026-11-06 run.
    - **Still missing.** `ShippedAsset_GivesEveryNameItsOwnValue` checks only that values are distinct. It must also assert `AccountFactionRequest` 781, `AccountFactionResponse` 782, `SelectFactionRequest` 783 and `SelectFactionResponse` 784.
  - **Test:** `OpcodeTableTests`: every name in `OpcodeNames.All` has its own value; the four faction values are 781 – 784 (AC-24).
  - **Covers:** FR-07, D-06, AC-24
  - **Depends on:** TASK-01
  - **Done when:** `OpcodeTableTests` green with the value assertions

---

## 5. Phase 2 — Backend (network layer)

- **Goal:** the lookup and the change round-trip against the test fake, and the Editor demo answers them.
- **Exit check:** `FactionPacketTests` and `GameClientFactionTests` green.

- [x] **TASK-02 — Faction packet structs**
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs` (Modify); `Assets/Tests/EditMode/Network/FactionPacketTests.cs` (Create)
  - **Change:**
    - **Enums.** `AccountFaction` and `SelectFactionResultCode` beside `LoginResultCode`.
    - **Structs.** `AccountFactionRequestPacket`, `AccountFactionResponsePacket`, `SelectFactionRequestPacket` and `SelectFactionResponsePacket` as `readonly struct`s with spec §8's fields and sizes.
    - **Readers and writers.** Hand-written `Write` / `TryRead` for each; no reflection, no LINQ.
    - **Validation.** `TryRead(AccountFactionResponsePacket)` returns `false` when `HasFaction > 1`, or when `HasFaction == 1` and `Faction > 1`. Undefined result codes parse.
    - **Registration.** Append the four types to `RegisteredTypes`.
  - **Test:** `FactionPacketTests`: round trip of each struct with the boundary values of AC-16; sizes 0, 2, 1, 2; `[1, 7]` and `[2, 0]` fail; truncated payloads fail without throwing; result 99 parses.
  - **Covers:** FR-07, NFR-01, AC-14 (reader), AC-16
  - **Depends on:** TASK-01
  - **Done when:** `FactionPacketTests` green

- [x] **TASK-03 — `FakeShaiyaServer` faction branches**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Modify)
  - **Change:**
    - **Fields.** `public Network.AccountFaction? Faction = Network.AccountFaction.Light` and `public byte SelectFactionResult = 0`.
    - **`AccountFactionRequest`.** Answers `HasFaction = Faction != null ? 1 : 0`.
    - **`SelectFactionRequest`.** Answers `(SelectFactionResult, faction)`. On result 0 it stores the requested faction in `Faction`, so the next connection sees it (AC-05).
    - **Counter.** `public int RequestCount(string opcodeName)`, thread-safe beside `ReceivedBytes`.
    - **Drop hooks.** A drop-on-request switch per new opcode, for AC-13.
  - **Test:** test infrastructure, exercised by TASK-04 and TASK-07. The Light default keeps `LoginFlowTests` and `SessionManagerWiringTests` on their roster path (spec §14).
  - **Covers:** FR-08
  - **Depends on:** TASK-02
  - **Done when:** the existing `LoginFlowTests` and `SessionManagerWiringTests` stay green once TASK-04 lands

- [x] **TASK-04 — `GameClient` faction lookup and change**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Modify); `Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` (Create)
  - **Change:**
    - **Members.** `public AccountFaction? AccountFaction { get; private set; }`; `enum SelectFactionResult { Ok, InvalidFaction, HasCharacters, Failed, Unreachable }` beside `EnterResult`.
    - **`RequestAccountFactionAsync()`.** On `SendAndWait`, as `RequestCharacterListAsync`. It sets `AccountFaction` on a parsed answer and returns `true`; on no answer or a parse failure it returns `false` and leaves `AccountFaction` as it was.
    - **`SelectFactionAsync(AccountFaction)`.** On `SendAndWait`. It maps codes 0 – 2 and any other code to `Failed`, and sets `AccountFaction` from the response only on `Ok`.
    - **`Logout()`.** Clears `AccountFaction`.
    - **Nothing is persisted** (spec D-07).
  - **Test:** `GameClientFactionTests` on `NetFixture`:
    - fake faction null → `true`, `AccountFaction == null`; Light → `Light`;
    - select Fury with result 0 → `Ok`, `AccountFaction == Fury`;
    - results 1, 2 and 99 → `InvalidFaction`, `HasCharacters`, `Failed`, cache unchanged;
    - dropped connection → `false` / `Unreachable`;
    - payload `[1, 7]` → `false`;
    - `Logout()` → `null`.
  - **Covers:** FR-01, FR-04, D-07, AC-04 (client), AC-13 (client), AC-14
  - **Depends on:** TASK-03
  - **Done when:** `GameClientFactionTests` green; `LoginFlowTests` and `SessionManagerWiringTests` still green

- [ ] **TASK-05 — `EmbeddedDemoServer` faction branches and new demo accounts**
  - **Files:** `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` (Modify)
  - **Change:**
    - **Account.** Record the account of the last successful `LoginRequest` (`:270-276`).
    - **New accounts.** `normal1` – `normal5` start with no faction and an empty character list.
    - **Other accounts.** Every other account answers faction Light and the existing three characters (`:300-308`).
    - **Answers.** `AccountFactionRequest` and `SelectFactionRequest` (always `Ok`) are answered; the faction is held per account in memory for the Play Mode session.
  - **Test:** manual, MT-01 / AC-21 (plan §1: no harness reaches the private demo server).
  - **Covers:** FR-08, AC-21
  - **Depends on:** TASK-02
  - **Done when:** in Editor Play Mode, `normal1` gets the faction panel and `admin1` gets its roster (checked in TASK-11)

- [ ] **TASK-14 — `dev_server.py` faction branches (spec FR-08, D-15)**
  - **Files:** `tools/DevServer/dev_server.py` (Modify); `tools/DevServer/test_dev_server.py` (Modify)
  - **Change:**
    - **Store.** A module-level `{UserUID: faction}` dict under a lock, beside `_sessions`; nothing persisted.
    - **Queries.** `account_faction(user_uid)`: the stored choice, else `SELECT TOP 1 Country FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = {SERVER_ID} AND UserUID = {int(user_uid)}`; no row or a `Country` outside 0 – 1 → `None` (logged). `character_count(user_uid)`: `SELECT COUNT(*) FROM PS_GameData.dbo.Chars WHERE UserUID = … AND ServerID = {SERVER_ID} AND Del = 0`.
    - **`handle`.** `AccountFactionRequest` → `AccountFactionResponse` `<BB` (has, faction). `SelectFactionRequest` (1 byte): > 1 → `InvalidFaction` (1); characters → `HasCharacters` (2); else store it → `Ok` (0); the response's second byte is the faction held after the request (0 when none). Without `self.user`, raise, so `dispatch` refuses.
    - **`refuse`.** `AccountFactionRequest` → `AccountFactionResponse` with an empty payload; `SelectFactionRequest` → `SelectFactionResponse` `<BB` (255, 0).
    - **Docstring.** "writes nothing" now also covers the faction choice, held in memory until restart.
  - **Test:** `test_dev_server.py`, database mocked: AC-26's three lookups; AC-27's change then lookup, with every `query` argument starting `SELECT`; AC-28's refusals (characters, byte 7, no session, a raising query).
  - **Covers:** FR-08, D-15, AC-26, AC-27, AC-28, EC-13, EC-14
  - **Depends on:** TASK-12 (the opcode values it reads from `opcodes.json`)
  - **Done when:** `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'` passes, the existing dev-server tests included

---

## 6. Phase 3 — Frontend Integration

- **Goal:** server entry routes through the faction step; the roster offers Change Faction and names the faction.
- **Exit check:** EditMode and PlayMode suites green except §1's pre-existing failures; `ScreenTouchTargetTests.CharacterSelectScreen_*` green with the panel open.

- [x] **TASK-06 — `FactionSelectionView` and its prefab**
  - **Files:** `Assets/Scripts/UI/Screens/FactionSelectionView.cs` (Create); `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` (Create); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (Create); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Script.** `FactionSelectionView` as spec §8 Components: fields, `Open` / `Close` / `IsOpen`, `Selected`, `SetBusy`, `SetStatus`, the `Confirmed` and `BackRequested` events, message constants and `DisplayName`.
      - Card taps set `Selected` and the outlines.
      - Confirm is interactable when `Selected != null && Selected != current && !busy`, then `PlateButton.Sync(confirmButton)`.
      - No `Update`, no `Instantiate`.
    - **Prefab.** Authored per spec §8 Layout; two nested `GlassCard` instances; emblems inactive with no sprite (D-10).
    - **Nesting.** Nested in `CharacterSelectionUI.prefab` as a sibling of `CharacterSelection`, inactive.
  - **Test:**
    - `FactionSelectionLayoutTests`:
      - rects and sizes of AC-18 inside the safe area, and the cards 60 apart;
      - labels "Choose your faction", "Alliance of Light", "Human · Elf", "Union of Fury", "Vail · Deatheye", "Confirm";
      - both emblems inactive and no `TA_2D_Icon_Faction_Light` reference (AC-22, static half);
      - `Open(null)` → Confirm non-interactable; tap Fury → Confirm interactable; `Open(Light)` → Light selected, Confirm non-interactable (EC-10).
    - `ScreenPrefabTests`: the prefab joins `EveryScreenPart_IsAPrefabAsset` and `EveryInspectorReference_IsWired`; `TheScreenScripts_BuildNoUiInCode` covers `FactionSelectionView.cs` (AC-19).
  - **Covers:** FR-03, NFR-03, NFR-04, NFR-06, D-08, D-09, D-10, AC-03 (view), AC-18, AC-19
  - **Depends on:** TASK-02
  - **Done when:** both fixtures green

- [x] **TASK-07 — Route server entry through the faction lookup**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Create); `Assets/Tests/PlayMode/UI/ScreenTouchTargetTests.cs` (Modify)
  - **Change:**
    - **Field.** + `[SerializeField] FactionSelectionView? factionSelection`, wired in the prefab.
    - **`SelectServerAsync`.** Between the `Ok` connect (`:207-212`) and `RequestCharacterListAsync` (`:214`):
      - `RequestAccountFactionAsync()` returns `false` → `ShowServers(servers)` + `LoginMessages.Unreachable`;
      - `AccountFaction == null` → `ShowFactionSelection(servers, fromRoster: false)`;
      - otherwise → the list, as today.
    - **`ShowFactionSelection`.** Hides the server card and the roster (and with it the dais preview) and calls `factionSelection.Open(_game.AccountFaction)`. `BackRequested` → `ShowServers(servers)` from the server list, or `ShowCharacters(lastList, servers)` from the roster.
    - **`ChooseFactionAsync`.** Raised by `Confirmed`: busy guard, `SetBusy(true)`, status `JoiningMessage`, `SelectFactionAsync`, then spec FR-04's mapping; `Ok` → list → `ShowCharacters`.
    - **Closing.** `ShowServers` and `ShowCharacters` close the panel.
  - **Test:**
    - `CharacterSelectFactionTests` (on `NetFixture`, as `LoginFlowTests`): AC-01 – AC-05, AC-10 – AC-15, and AC-22's 120-frame `Is.Not.AllocatingGCMemory()` with the panel open.
    - `ScreenTouchTargetTests`: a case with the panel open (NFR-06).
  - **Covers:** FR-01, FR-02, FR-03, FR-04, NFR-02, NFR-05, NFR-06, AC-01 – AC-05, AC-10 – AC-15, AC-22
  - **Depends on:** TASK-04, TASK-06
  - **Done when:** both fixtures green; `LoginFlowTests` and `SessionManagerWiringTests` still green

- [x] **TASK-08 — Change Faction and the faction on the roster**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Scripts/UI/Screens/CharacterActionsView.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:**
    - **Change Faction.** In `ShowCharacters`, `ChangeFaction.interactable = characters.Length == 0 && !_busy`. Its `onClick` calls `ShowFactionSelection(servers, fromRoster: true)`. Busy locks it.
    - **Unimplemented list.** `CharacterActionsView.UnimplementedActions()` no longer yields `changeFaction`.
    - **Faction on the profile.** Every profile bound to `CharacterInformationView`, including the empty-roster placeholder, gets `Faction = FactionSelectionView.DisplayName(_game.AccountFaction)` when known.
  - **Test:** `CharacterSelectFactionTests`: AC-06 – AC-09, AC-20.
  - **Covers:** FR-05, FR-06, AC-06 – AC-09, AC-20
  - **Depends on:** TASK-07
  - **Done when:** `CharacterSelectFactionTests` green; `CharacterSelectionLayoutTests` still green

- [x] **TASK-09 — Cross-check the routing with T00017's roster states**
  - **Files:** `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:**
    - Panel → `Ok` → empty roster: T00017's empty-account state holds (5 "Empty Slot" cards, no popup, Enter Realm bronze).
    - Panel open: the dais preview is hidden (spec §14 pitfall).
    - Back from a roster-origin panel restores the same roster with no request sent.
  - **Test:** this task is the test.
  - **Covers:** FR-02, FR-03, FR-05, EC-02, EC-09
  - **Depends on:** TASK-08; T00017 merged (spec A-01)
  - **Done when:** the three cases are green

- [ ] ~~**TASK-10 — Swap in the emblem art** — BLOCKED (Q-01)~~ — RETIRED in rev 2
  - ~~Assign the two Q-01 emblems in `FactionSelectionUI.prefab` and replace AC-22's static case with AC-23.~~
  - **Why retired:** Q-01 is answered by the owner's mockup (spec D-11). FR-03 has no emblems and AC-23 is retired; the art lands in TASK-13.

- [ ] **TASK-13 — The faction step on the owner's mockup, with the original client's behaviour (spec v1.1)**
  - **Files:** `Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.jpg` (Create, a Sprite copy of `Assets/UI/TA_2D_FactionSelect_2DVisual.jpg`); `Assets/Scripts/UI/Screens/FactionSelectionView.cs`, `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab`, `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab`, `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Prefabs/UI/CharacterSelect/ChangeFactionPopup.prefab` (Create); the tests below
  - **Change:**
    - **Panel.** Spec §8 Layout v1.1: `Art` FitInParent 1376 : 768 over a black bleed; the backdrop; two tap halves; two shades; Confirm (Enter Realm's `PlateButton`) anchored to `Art` over the painted plate; the status line above it; Back top-right. `FactionSelectionView` per spec §8 Components, `title` optional (D-11, D-13, D-14).
    - **Behaviour.** FR-03's Confirm rules and `MustChooseMessage` (D-12).
    - **Question.** `ChangeFactionPopup.prefab`, a `Popup.prefab` variant: title "CHANGE FACTION", message `ChangeFactionPrompt`, OK and Cancel. Nested last in `CharacterSelectionUI.prefab`; the panel nested right after `CharacterSelection`; both inactive and wired to `CharacterSelectScreen`.
    - **Screen.** Change Faction → the question → OK opens the panel (FR-05); `HasCharacters` requests the list again (FR-04); every profile carries the faction (FR-06).
    - **Still missing.** All of the above is in the working tree since the 2026-11-06 run, except AC-25's `RequestCount("SelectFactionRequest") == 0` assertion after Cancel.
  - **Test:**
    - `FactionSelectionLayoutTests`: AC-18, AC-22, the view half of AC-03, EC-10, the busy lock, the question's text and variant.
    - `ScreenPrefabTests`: AC-19 (nesting, order, wiring; `FactionSelectionView.title` optional).
    - `CharacterSelectFactionTests`: AC-03, AC-06 (raycast over the empty-roster popup), AC-08, AC-13, AC-20, AC-25, and TASK-09's cases.
    - `ScreenTouchTargetTests`: the panel open, no exemption (NFR-06).
  - **Covers:** FR-03, FR-04, FR-05, FR-06, NFR-02, NFR-06, D-11 – D-14, AC-03, AC-06, AC-08, AC-13, AC-18, AC-19, AC-20, AC-22, AC-25, EC-11, EC-12
  - **Depends on:** TASK-06 – TASK-09
  - **Done when:** the four fixtures green, AC-25's assertion included

---

## 7. Phase 4 — Validation

- **Goal:** every AC in spec §10 is exercised, and both suites run together.
- **Exit check:** EditMode and PlayMode suites green except §1's pre-existing failures; MT-01 and MT-02 recorded; MT-03 recorded, or pending with its reason.

- [ ] **TASK-11 — Full suites and manual checks**
  - **Files:** None — runs and manual checks
  - **Change:** run both suites with `-testCategory '!ArtPipeline'` (§1), and the dev server's tests. Walk MT-01 and MT-02 in the Editor against the demo server, and MT-04 against the dev server. Walk MT-03 on a notched phone, or record it as pending.
  - **Covers:** AC-01 – AC-22, AC-24 – AC-28, SC-01 – SC-05
  - **Depends on:** TASK-01 – TASK-09, TASK-12 – TASK-14
  - **Done when:** both suite commands report no failure beyond §1's pre-existing list; MT-01 and MT-02 recorded with what was seen

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.CharacterSelectFactionTests` | TASK-07 |
| AC-02 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-03 | Automated | `FactionSelectionLayoutTests` · `CharacterSelectFactionTests` | TASK-06, TASK-07, TASK-13 |
| AC-04 | Automated | `GameClientFactionTests` · `CharacterSelectFactionTests` | TASK-04, TASK-07 |
| AC-05 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-06 | Automated | `CharacterSelectFactionTests` | TASK-08, TASK-13 |
| AC-07 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-08 | Automated | `CharacterSelectFactionTests` | TASK-08, TASK-13 |
| AC-09 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-10 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-11 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-12 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-13 | Automated | `GameClientFactionTests` · `CharacterSelectFactionTests` | TASK-04, TASK-07, TASK-13 |
| AC-14 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.Network.FactionPacketTests` · `GameClientFactionTests` · `CharacterSelectFactionTests` | TASK-02, TASK-04, TASK-07 |
| AC-15 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-16 | Automated | `FactionPacketTests` | TASK-02 |
| AC-17 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.Network.OpcodeTableTests` | TASK-01 |
| AC-18 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.FactionSelectionLayoutTests` | TASK-06, TASK-13 |
| AC-19 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` | TASK-06, TASK-13 |
| AC-20 | Automated | `CharacterSelectFactionTests` | TASK-08, TASK-13 |
| AC-21 | Manual | MT-01 — Editor Play Mode against the demo server | TASK-05, TASK-11 |
| AC-22 | Automated | `FactionSelectionLayoutTests` (no per-frame code on the panel) | TASK-13 |
| ~~AC-23~~ | — | Retired in spec v1.1 | ~~TASK-10~~ |
| AC-24 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.Network.OpcodeTableTests` | TASK-12 |
| AC-25 | Automated | `CharacterSelectFactionTests` | TASK-13 |
| AC-26 | Automated | `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'` | TASK-14 |
| AC-27 | Automated | `test_dev_server.py` | TASK-14 |
| AC-28 | Automated | `test_dev_server.py` | TASK-14 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | ~~Land T00017 (and T00015, in the order you choose for those two) first~~ — done 2026-11-06: T00017 merged, T00018 branched from `main`; T00015 follows this ticket (spec A-01) | Before TASK-01 | N/A — ordering |
| 2 | Close the Unity Editor before each implement run | Each run | N/A |
| ~~3~~ | ~~Ask the designer for the two emblems in spec Q-01~~ — retired in rev 2: Q-01 answered by the owner's mockup (spec D-11) | — | — |
| 4 | After this ticket merges, continue T00007 (plan rev 3): its TASK-20 reads `GameClient.AccountFaction`, and its create / delete opcodes (775 – 778) must move off `main`'s 775 – 784 | After merge | N/A — ordering |
| 5 | Walk MT-01 and MT-02 in the Editor (Play Mode from `Login.unity`) and report what you saw | Before `/webkit-verify` closes TASK-05 and TASK-11 | N/A |
| 6 | Answer spec Q-04: where the roster shows the account's faction | Any time; it does not block | N/A |
| 7 | MT-04: from `shaiya-mobile/`, `SHAIYA_DB_CONTAINER=shaiya-mssql python3 tools/DevServer/dev_server.py`, then Editor Play Mode (`admin1`; then a database account with no characters) | After TASK-14 | Stop the dev server (Ctrl+C); the Editor falls back to its demo server |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-04 | 1.0 | Created plan | All |
| 2 | 2026-11-06 | 1.1 | Brought to spec v1.1 (Major): the owner's mockup and the original client's behaviour, opcodes 781 – 784. Also records the 2026-11-06 implement run's drift: ticked TASK-06 still describes v1.0's GlassCards and emblems (TASK-13 supersedes it); ticked TASK-09 expected "no popup" on the empty account, but T00017 as merged keeps its empty-roster popup open, and Change Faction is reached over it (spec EC-12); `PacketSerializerTests.cs` joined §3 for its registry list; the test command excludes the `ArtPipeline` category | §1, §2, §3, §8, §9; TASK-10 retired; TASK-11 edited; TASK-12 and TASK-13 added |
| 3 | 2026-11-06 | 1.1 | Spec Minor change: the dev server answers the faction exchange (FR-08, D-15). TASK-14 added; TASK-11 now also runs the dev server's tests and MT-04 | §1, §2, §3, §8, §9; TASK-11 edited; TASK-14 added |
