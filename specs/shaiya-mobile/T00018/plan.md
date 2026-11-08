# Implementation Plan — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00018 |
| Feature Name | Faction Selection (Alliance of Light / Union of Fury) |
| Specification | `.agents/specs/shaiya-mobile/T00018/spec.md` |
| Based on Spec Version | 1.2 |
| Plan Revision | 8 |
| Created Date | 2026-11-04 |
| Plan Status | Done |

> TASK-01 – TASK-09 and TASK-12 – TASK-17 are ticked and describe code that exists. **TASK-18 – TASK-20 carry spec v1.2's dev-server work** and are the work left, together with the manual TASK-05 and TASK-11. No Open Question blocks any of them.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# mobile), resolved by `shaiya-mobile/Assets/` and `ProjectSettings/` (`core/project-gate.md`) |
| Backend | None in this repository — `ps_game.exe` and `PS_GameData` are used as they are (spec §8 Backend, Database) |
| Frontend | Unity 6000.6.7f1, URP, uGUI + TextMeshPro; assemblies `Network` (`Assets/Scripts/Network/`) and `UI.Screens` (`Assets/Scripts/UI/Screens/`); scene `Assets/Scenes/CharacterSelect.unity` |
| HTTP client | N/A — framed TCP through `GameClient.SendAndWait` (`GameClient.cs:165`) |
| State | `GameClient.AccountFaction` (session cache, spec D-07); `FactionSelectionView.Selected`; `CharacterSelectScreen._busy` |
| Database conventions | N/A — the client opens no database connection |
| Design system | Editor-authored prefabs (T00005 D-16): `GlassCard.prefab`, `PlateButton`, `CardPalette`, `CanvasMetrics` (1 dp = 2.625 units) |
| Reference implementation | Packets and client: T00005's `CharacterListRequest` / `RequestCharacterListAsync` (`GameClient.cs:129-138`). Screen flow: `CharacterSelectScreen.SelectServerAsync` (`:184-222`). Views: `CharacterSelectionView` / `ServerConfigPopup` (prefab-bound `[SerializeField]`s). Flow tests: `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` on `NetFixture` |
| Dev server | `tools/DevServer/`. `python -m unittest discover -s tools/DevServer -p 'test_*.py'` runs its suite (standard library, database mocked). **`dist/ShaiyaDevServer.exe` bundles `dev_server.py`, so a code change needs `python tools/DevServer/build_exe.py`**; `python tools/DevServer/dev_server_gui.py` runs the same GUI from source with no rebuild (spec §14 pitfall) |
| Checks | Compilation through the test runs below; `node .agents/scripts/check-changed.mjs` does not apply |
| Tests | Unity Test Framework through `shaiya-mobile/tools/run-tests.ps1` (**corrected in rev 2**; rev 1 named a macOS path): `.	ools
un-tests.ps1` runs both suites in shadow projects, so **the Editor may stay open**; `-Platform EditMode -Filter '.*FactionSelectionLayoutTests.*'` runs one fixture. Results and logs land in `../.shaiya-mobile-tests/results`. **Pre-existing failures:** `HudAllocationTests.AC18_*`, `ScreenTouchTargetTests.LoginScreen_*`. **Unity side effect:** batch runs rewrite `ProjectSettings/ProjectSettings.asset` (drop `SENTIS_ANALYTICS_ENABLED`) and `shaiya-mobile.slnx`; restore both after each run. The private `EmbeddedDemoServer` has no test harness, so it is checked manually (MT-01), as T00007's AC-20 is |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Faction data on the client | `grep -rn -i "faction\|country" Assets/Scripts --include="*.cs"` | `CharacterProfile.Faction` (`:60`), `CharacterInformationView.faction` (`:36,106`), `CharacterActionsView.changeFaction` (`:16`); no packet, opcode or client method | EXTEND those three; CREATE the network half |
| Faction storage on the server | Read-only `INFORMATION_SCHEMA.COLUMNS` and `OBJECT_DEFINITION` on `shaiya-mssql` | `PS_GameData.dbo.UserMaxGrow`; `usp_Read_User_MaxGrow_R`, `usp_Save_Char_Country_E` | REUSE as the contract's source (spec §3); no client access |
| Opcode registration | `Assets/Scripts/Network/OpcodeTable.cs:8-27`, `Assets/Resources/Network/opcodes.json` | 13 names; `All` validated at load | EXTEND (+4) |
| Packet structs | `Assets/Scripts/Network/PacketSerializer.cs` | Hand-written `Write` / `TryRead` per struct | EXTEND (+4 structs, +2 enums) |
| Request / response method | `grep -n "public .*Async\|SendAndWait" Assets/Scripts/Network/GameClient.cs` | `RequestCharacterListAsync:129`, `EnterCharacterAsync:141`, `SendAndWait:165` | EXTEND on the same pattern |
| Faction panel | `ls Assets/Scripts/UI/Screens/`, `ls Assets/Prefabs/UI/*/` | None. Figma file `7x7zBTJiNFpHGxcWyUWStE` has no faction frame (pages `0:1`, `31:11`, `35:21`) | CREATE `FactionSelectionView` + `FactionSelectionUI.prefab` |
| Card plate | `Assets/Prefabs/UI/Common/GlassCard.prefab` | Shared card (`ScreenPrefabTests.TheGlassCard_IsOneSharedPrefab`) | REUSE as a nested instance per card |
| Confirm plates | `PlateButton.cs`; `Assets/Resources/UI/Login/TA_2D_Btn_{Gold_Ready,Bronze_Pressed}.png` | Idle / active sprites by `interactable` | REUSE |
| Emblem art | `find Assets -iname "*faction*"` | `TA_2D_Icon_Faction_Light.png` 56 × 52 only; no Fury emblem | Not used (spec D-10); Q-01 |
| Screen host | `grep -l <CharacterSelectScreen.cs guid> Assets/Prefabs/UI/*/*.prefab` | `CharacterSelectionUI.prefab` holds `CharacterSelectScreen` and `CharacterSelectionView` | EXTEND — nest the panel there |
| Test fake | `grep -n "public " Assets/Tests/Shared/FakeShaiyaServer.cs` | Fields per answer (`Characters`, `EnterOk`, …), `ReceivedBytes`; no per-opcode count | EXTEND (+`Faction`, +`SelectFactionResult`, +`RequestCount`) |
| Editor demo server | `NetworkSessionManager.cs:195-320` | 11 demo accounts; one canned 3-character list | EXTEND (spec FR-08) |
| Flow test base | `Assets/Tests/PlayMode/Network/NetFixture.cs`, `LoginFlowTests.cs` | Fake + client + screen harness | REUSE |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs` | Modify | TASK-01 | FR-07 |
| 2 | `shaiya-mobile/Assets/Resources/Network/opcodes.json` | Modify | TASK-01 | FR-07, D-06 |
| 3 | `shaiya-mobile/Assets/Tests/EditMode/Network/OpcodeTableTests.cs` | Modify | TASK-01 | AC-17 |
| 4 | `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-02 | FR-07 |
| 5 | `shaiya-mobile/Assets/Tests/EditMode/Network/FactionPacketTests.cs` **(new)** | Create | TASK-02 | AC-14, AC-16 |
| 6 | `shaiya-mobile/Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-03 | FR-08 |
| 7 | `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` | Modify | TASK-04 | FR-01, FR-04, D-07 |
| 8 | `shaiya-mobile/Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` **(new)** | Create | TASK-04 | AC-04, AC-13, AC-14 |
| 9 | `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-05 | FR-08 |
| 10 | `shaiya-mobile/Assets/Scripts/UI/Screens/FactionSelectionView.cs` **(new)** | Create | TASK-06 | FR-03 |
| 11 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` **(new)** | Create | TASK-06, TASK-10 | FR-03 |
| 12 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | Modify | TASK-06, TASK-07 | FR-03 |
| 13 | `shaiya-mobile/Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` **(new)** | Create | TASK-06, TASK-10 | AC-18, AC-22, AC-23 |
| 14 | `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-06 | AC-19 |
| 15 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-07, TASK-08 | FR-01 – FR-06 |
| 16 | `shaiya-mobile/Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` **(new)** | Create | TASK-07, TASK-08 | AC-01 – AC-15, AC-20, AC-22 |
| 17 | `shaiya-mobile/Assets/Tests/PlayMode/UI/ScreenTouchTargetTests.cs` | Modify | TASK-07 | NFR-06 |
| 18 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterActionsView.cs` | Modify | TASK-08 | FR-05 |
| ~~19~~ | ~~`Assets/Resources/UI/CharacterSelect/` (Q-01 emblems)~~ | — | ~~TASK-10~~ | **Retired in rev 2** (spec D-15: no emblem slots) |
| 20 | `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` | Modify | TASK-12 | FR-01, D-11 |
| 21 | `shaiya-mobile/Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` | Modify | TASK-12 | AC-24 |
| 22 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-13, TASK-14, TASK-15 | FR-02, FR-05, D-11, D-12 |
| 23 | `shaiya-mobile/Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` | Modify | TASK-13, TASK-14, TASK-15, TASK-16, TASK-17 | AC-03, AC-13, AC-14, AC-24, AC-25 |
| 24 | `shaiya-mobile/Assets/Scripts/UI/Screens/FactionSelectionView.cs` | Modify | TASK-16 | FR-03, D-13 |
| 25 | `shaiya-mobile/Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` | Modify | TASK-16, TASK-17 | AC-03, AC-18, AC-22, AC-26 |
| 26 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` | Modify | TASK-17 | FR-03, D-15 |
| 27 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/ChangeFactionPopup.prefab` | Modify | TASK-17 | FR-05, D-14 |
| 28 | `shaiya-mobile/Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Header.png` **(new)** | Create | TASK-17 | FR-03, D-15 |
| 29 | `shaiya-mobile/tools/DevServer/dev_server.py` | Modify | TASK-18, TASK-19 | FR-09, D-17 – D-19 |
| 30 | `shaiya-mobile/tools/DevServer/test_dev_server.py` | Modify | TASK-18, TASK-19 | AC-27, AC-28, AC-29 |
| 31 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` | Modify | TASK-21 | FR-03, NFR-07, D-20, D-21 |
| 32 | `shaiya-mobile/Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` | Modify | TASK-21, TASK-22 | AC-30, AC-31, AC-32 |
| 33 | `shaiya-mobile/Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.png` **(new, owner-supplied)** + `.meta` | Create | TASK-22 | FR-03, D-22 |
| ~~34~~ | ~~`...TA_2D_FactionSelect_Backdrop.jpg`~~ | Delete | TASK-22 | Replaced by row 33 |
| 35 | `shaiya-mobile/Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Bleed.jpg` **(new, generated)** + `.meta` | Create | TASK-21, TASK-22 | FR-03, NFR-07, D-20 |
| 36 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` | Modify | TASK-22 | FR-03, D-22 |
| 37 | `shaiya-mobile/Assets/Scenes/CharacterSelect.unity` | Modify | TASK-22 | §14 pitfall — clear the Editor's stray `m_RemovedGameObjects` |
| 39 | `shaiya-mobile/Assets/Tests/PlayMode/Network/DemoServerFactionWalkTests.cs` **(new)** | Create | TASK-05, TASK-11 | AC-21, FR-08 — automates MT-01 and MT-02 against the Editor demo server |
| 38 | `shaiya-mobile/Assets/Scripts/UI/SafeAreaAdapter.cs` | Modify | TASK-21 | FR-03, NFR-07, AC-30 — raises `SafeAreaChanged` for `FitBackdropToScreen`. **Shared** with every `ScreenCanvas` and `HUDCanvas`. Added by verify run v1 (Case 1): the file was changed on the branch and no row named it |

Each new file ships with its `.meta`.

---

## 4. Phase 1 — Preparation

- **Goal:** the four opcodes exist as data.
- **Exit check:** `-testPlatform EditMode -testFilter ShaiyaMobile.Tests.EditMode.Network.OpcodeTableTests` green.

- [x] **TASK-01 — Register the four faction opcodes as data**
  - **Files:** `Assets/Scripts/Network/OpcodeTable.cs` (Modify); `Assets/Resources/Network/opcodes.json` (Modify); `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify)
  - **Change:**
    - **Names.** `AccountFactionRequest`, `AccountFactionResponse`, `SelectFactionRequest` and `SelectFactionResponse` as `const string` on `OpcodeNames` and in `OpcodeNames.All`.
    - **Values.** Their `opcodes.json` entries 779 – 782 (spec §8 Opcodes), added in the same task (spec §14 pitfall).
  - **Test:** `OpcodeTableTests`: all names resolve; removing each new name in turn throws `InvalidOperationException` naming it.
  - **Covers:** FR-07, D-06, AC-17
  - **Depends on:** §9 step 1
  - **Done when:** the fixture is green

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

- [x] **TASK-05 — `EmbeddedDemoServer` faction branches and new demo accounts**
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

- [x] **TASK-12 — `GameClient` reports whether the connection is still open**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Modify); `Assets/Tests/PlayMode/Network/GameClientFactionTests.cs` (Modify)
  - **Change:** expose the socket's open state (e.g. `public bool IsConnected`) so a caller can tell an unanswered request on a live connection from a dropped one. `RequestAccountFactionAsync` keeps returning `false` in both cases and keeps leaving `AccountFaction` `null`; the routing decision belongs to TASK-13, not here.
  - **Test:** `GameClientFactionTests`: after a lookup the fake never answers but the connection stays open, `IsConnected` is `true` and the call returned `false`; after a dropped connection it is `false`.
  - **Covers:** FR-01, D-11, AC-24
  - **Depends on:** TASK-04
  - **Done when:** `GameClientFactionTests` green

- [x] **TASK-18 — The dev server answers the faction lookup from `UserMaxGrow`**
  - **Files:** `tools/DevServer/dev_server.py` (Modify); `tools/DevServer/test_dev_server.py` (Modify)
  - **Change:**
    - A `faction(user_uid)` reader beside `characters()` / `character_stats()`, running `EXEC PS_GameData.dbo.usp_Read_User_MaxGrow_R @ServerID = 1, @UserUID = <uid>` through the existing `query()` helper. **No row → `None`** (never chosen).
    - A branch in `handle()` for `OP["AccountFactionRequest"]`, before the `else: ignored opcode` fallback: answers `AccountFactionResponse` with `HasFaction` / `Faction` per spec §8. Not logged in, or a `query()` failure → log and answer `HasFaction = 0` (EC-13).
    - `ServerID` comes from `SERVERS` (`dev_server.py:76`), not a literal scattered through the file.
  - **Test:** `test_dev_server.py`: the lookup with a stubbed `query()` returning no row answers `HasFaction = 0`; one row `Country = 1` answers `HasFaction = 1, Faction = 1`; a `query()` that raises answers `HasFaction = 0` and does not propagate.
  - **Covers:** FR-09, EC-13, AC-27
  - **Depends on:** TASK-01
  - **Done when:** `test_dev_server.py` passes

- [x] **TASK-19 — The dev server writes the chosen faction through the stored procedure**
  - **Files:** `tools/DevServer/dev_server.py` (Modify); `tools/DevServer/test_dev_server.py` (Modify)
  - **Change:**
    - A branch for `OP["SelectFactionRequest"]`: a byte other than 0 or 1 → result **1**; an account with at least one character on this server → result **2** and no write (D-19); otherwise **re-read** the row (EC-14) and `EXEC PS_GameData.dbo.usp_Save_Char_Country_E @ServerID = 1, @UserUID = <uid>, @Country = <0|1>, @Insert = <1 when no row, else 0>`, then result **0** with the chosen faction.
    - `@Country` and `@UserUID` are bound as validated integers, never interpolated from raw packet bytes.
    - The module header (`dev_server.py:20`) stops claiming it "writes nothing" and names this single exception; rename, title and name colour stay refused.
  - **Test:** `test_dev_server.py`: a valid choice with no existing row calls the save with `@Insert = 1` and answers `0`; with an existing row, `@Insert = 0`; faction byte `7` answers `1` with no save; an account with a character answers `2` with no save.
  - **Covers:** FR-09, D-17 – D-19, EC-14, AC-28, AC-29
  - **Depends on:** TASK-18
  - **Done when:** `test_dev_server.py` passes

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

- [ ] ~~**TASK-10 — Swap in the emblem art**~~ — **RETIRED in rev 2.** Spec v1.1 D-15 removed the emblem `Image`s entirely: the owner's painted artwork carries both factions, so there is nothing to assign. Q-01 is closed and AC-23 is retired.

- [x] **TASK-13 — Skip the faction step when the lookup goes unanswered on a live connection**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:** in `SelectServerAsync`, a `false` from `RequestAccountFactionAsync` no longer always bounces. With `_game.IsConnected` still `true`, fall through to `RequestCharacterListAsync` and `ShowCharacters` with `AccountFaction` left `null` (spec Flow 4). Only a dropped connection keeps `ShowServers` + `LoginMessages.Unreachable`.
  - **Test:** `CharacterSelectFactionTests`: AC-24 (fake silent on `AccountFactionRequest`, connection open, 1 character → the roster shows it, panel never opens, no `SelectFactionRequest`); AC-14 rewritten (payload `[1, 7]` → the roster, not the server list); AC-13's lookup half still bounces on a dropped connection.
  - **Covers:** FR-02, D-11, EC-08, EC-11, AC-13, AC-14, AC-24
  - **Depends on:** TASK-12
  - **Done when:** `CharacterSelectFactionTests` green

- [x] **TASK-14 — An unanswered change keeps the panel open**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:** in `ChooseFactionAsync`, `SelectFactionResult.Unreachable` no longer returns to the server list. The panel stays open, `SetBusy(false)` unlocks it, and the status line reads `LoginMessages.Unreachable`; **Back** still returns to the panel's origin (spec EC-04a).
  - **Test:** `CharacterSelectFactionTests`: AC-13's change half — after an unanswered `SelectFactionRequest` the panel is still open, its controls interactable, status "Cannot reach server"; Back returns to the origin.
  - **Covers:** FR-04, EC-04a, AC-13
  - **Depends on:** TASK-07
  - **Done when:** `CharacterSelectFactionTests` green

- [x] **TASK-15 — Disable Change Faction while the faction is unknown**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:** in `ShowCharacters`, add `_game.AccountFaction.HasValue` to Change Faction's interactable condition, so an empty roster on a server that never reported a faction leaves the button greyed out (spec EC-12).
  - **Test:** `CharacterSelectFactionTests`: AC-24's roster has Change Faction non-interactable; AC-06 (faction known, 0 characters) still has it interactable.
  - **Covers:** FR-05, D-12, EC-12, AC-24
  - **Depends on:** TASK-13
  - **Done when:** `CharacterSelectFactionTests` green, AC-06 still green

- [x] **TASK-16 — Shade both halves until one is chosen, and gate Confirm**
  - **Files:** `Assets/Scripts/UI/Screens/FactionSelectionView.cs` (Modify); `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:**
    - **Shading (D-13).** `Refresh` sets each shade by `enabled = Selected != <that half>`, so nothing chosen leaves **both** shaded. Update the method's comment, which currently states the opposite.
    - **Confirm (D-13).** `interactable = !_busy && Selected.HasValue && Selected != Current` — the first-visit exemption goes. Keep `PlateButton.Sync`.
    - **Message.** Remove `MustChooseMessage` and the empty-choice branch in `Confirm()`: Confirm can no longer be pressed with nothing selected, so sysmsg 5124 is unreachable.
  - **Test:** `FactionSelectionLayoutTests`: `Open(null)` → both shades enabled and Confirm non-interactable on `TA_2D_Btn_Bronze_Pressed`; tap Fury → only `LightShade` enabled, Confirm interactable on `TA_2D_Btn_Gold_Ready`; `Open(Light)` → Light selected, `LightShade` off, `FuryShade` on, Confirm non-interactable. `CharacterSelectFactionTests`: AC-03 rewritten to the same expectations; the old "both halves bright" and sysmsg 5124 assertions go.
  - **Covers:** FR-03, D-13, AC-03, AC-18
  - **Depends on:** TASK-06
  - **Done when:** both fixtures green

- [x] **TASK-17 — Hold the painted panel and the Change Faction question to the spec**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/ChangeFactionPopup.prefab` (Modify); `Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Header.png` (Create); `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` (Modify)
  - **Change:** the Figma revision (node 31:11) is already in the working tree, uncommitted — land it and hold it to spec §8's layout table: `TitleBanner` with sprite `TA_2D_FactionSelect_Header`, `raycastTarget` off, above both shades in sibling order; **Union of Fury left, Alliance of Light right**; no emblem `Image`s. `ChangeFactionPopup` asks sysmsg 10098 with a way to say no (D-14).
  - **Test:** `FactionSelectionLayoutTests`: AC-26 (banner sprite and raycast, no emblem `Image`), AC-18's left/right sides and tap-target sizes, AC-22 by construction (D-16). `CharacterSelectFactionTests`: AC-25 — Change Faction asks the question and **No** leaves the roster untouched with nothing sent.
  - **Covers:** FR-03, FR-05, D-14, D-15, D-16, AC-18, AC-22, AC-25, AC-26
  - **Depends on:** TASK-16
  - **Done when:** both fixtures green and the working-tree art is committed

- [x] **TASK-21 — Fill the letterbox and keep the disabled Confirm readable**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` (Modify); `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (Modify)
  - **Change:**
    - **`Bleed`** (D-20): it is an existing full-screen `Image` with no sprite and solid black, which is the letterbox the owner reported. Give it the `TA_2D_FactionSelect_Backdrop` sprite and a dim tint (~0.32 grey), `raycastTarget` off, kept **behind** `Art` in sibling order. `Art` keeps `FitInParent`: nothing painted may crop.
    - **`PlateButton.idleLabelColor`** on `ConfirmButton` (D-21): from T00017's dark brown `(0.22, 0.13, 0.02)` to a muted gold `(0.78, 0.69, 0.5)`, so a disabled Confirm reads on the bronze plate. Only this panel's plate changes; Enter Realm keeps its own.
  - **Test:** `FactionSelectionLayoutTests`: AC-30 (`Bleed`'s sprite, raycast, dim colour and sibling index below `Art`) and AC-31 (the disabled Confirm's label grayscale > 0.45).
  - **Covers:** FR-03, NFR-07, D-20, D-21, AC-30, AC-31
  - **Depends on:** TASK-16, TASK-17
  - **Done when:** `FactionSelectionLayoutTests` is green

- [x] **TASK-22 — Swap in the owner's backdrop that paints no Confirm and no title**
  - **Files:** `Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.png` (+ `.meta`); the old `.jpg` (+ `.meta`) deleted; `TA_2D_FactionSelect_Bleed.jpg` regenerated; `Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab` (Modify); `Assets/Scenes/CharacterSelect.unity` (Modify); `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` (Modify)
  - **Change:**
    - **Import.** The PNG must be `textureType: 8` / `spriteMode: 1`; dropped in, Unity makes it a plain texture and the `Image` resolves to null (§14).
    - **Reference.** Point `Backdrop` at the PNG's GUID — deleting the `.jpg` orphans the old one.
    - **Ratio.** `AspectRatioFitter.aspectRatio` → `1672 / 941` (D-22), or the art is stretched.
    - **Bleed.** Regenerate `TA_2D_FactionSelect_Bleed.jpg` from the new PNG, same recipe as D-20.
    - **Scene.** Clear any `m_RemovedGameObjects` the Editor recorded on the `CharacterSelectionUI` instance while the prefab changed on disk (§14).
    - **Confirm's test.** The old `Confirm_LiesOverThePaintedPlate` asserted it covered a plate that no longer exists; it becomes a check that Confirm sits low and centred with nothing painted behind it.
  - **Test:** `FactionSelectionLayoutTests` (AC-30's new sprite and white tint, AC-32's asset-derived ratio) and `ScreenPrefabTests.TheScene_RemovesNothingFromItsScreenPrefab`.
  - **Covers:** FR-03, NFR-07, D-20, D-22, AC-30, AC-32
  - **Depends on:** TASK-21
  - **Done when:** `FactionSelectionLayoutTests` and `ScreenPrefabTests` are green

---

## 7. Phase 4 — Validation

- **Goal:** every AC in spec §10 is exercised, and both suites run together.
- **Exit check:** EditMode and PlayMode suites green except §1's pre-existing failures; MT-01 and MT-02 recorded; MT-03 recorded, or pending with its reason.

- [x] **TASK-20 — Walk the faction flow against the real database**
  - **Files:** None — manual checks
  - **Change:** run MT-04 and MT-05 with `dev_server.py` pointed at the local `PS_GameData`. Record the `UserMaxGrow` row read back after MT-04, which is what finally confirms or refutes **A-02** (`Country` 0 = Light, 1 = Fury). If it refutes it, the two enum values swap in `PacketSerializer` and that is a Minor spec change, not this task's work.
  - **Covers:** AC-27, AC-28, AC-29, A-02
  - **Depends on:** TASK-19
  - **Done when:** MT-04 and MT-05 are recorded with what was seen, including the stored `Country` value

- [x] **TASK-11 — Full suites and manual checks**
  - **Files:** None — runs and manual checks
  - **Change:** run both suites. Walk MT-01 and MT-02 in the Editor against the demo server. Walk MT-03 on a notched phone, or record it as pending.
  - **Covers:** AC-01 – AC-23, SC-01 – SC-05
  - **Depends on:** TASK-01 – TASK-09 (TASK-10 when Q-01 is answered)
  - **Done when:** both suite commands report no failure beyond §1's pre-existing list; MT-01 and MT-02 recorded with what was seen

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.CharacterSelectFactionTests` | TASK-07 |
| AC-02 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-03 | Automated | `FactionSelectionLayoutTests` · `CharacterSelectFactionTests` (both shaded → one shaded; bronze → gold) | TASK-16 |
| AC-04 | Automated | `GameClientFactionTests` · `CharacterSelectFactionTests` | TASK-04, TASK-07 |
| AC-05 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-06 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-07 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-08 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-09 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-10 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-11 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-12 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-13 | Automated | `GameClientFactionTests` · `CharacterSelectFactionTests` (lookup → server list; change → panel stays open) | TASK-13, TASK-14 |
| AC-14 | Automated | `FactionPacketTests` · `GameClientFactionTests` · `CharacterSelectFactionTests` (malformed → the **roster**, faction unknown) | TASK-02, TASK-13 |
| AC-15 | Automated | `CharacterSelectFactionTests` | TASK-07 |
| AC-16 | Automated | `FactionPacketTests` | TASK-02 |
| AC-17 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.Network.OpcodeTableTests` | TASK-01 |
| AC-18 | Automated | `FactionSelectionLayoutTests` (tap targets, safe area, Fury left / Light right, banner above the shades) | TASK-16, TASK-17 |
| AC-19 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` | TASK-06 |
| AC-20 | Automated | `CharacterSelectFactionTests` | TASK-08 |
| AC-21 | Manual | MT-01 — Editor Play Mode against the demo server | TASK-05, TASK-11 |
| AC-22 | Automated | `FactionSelectionLayoutTests` — by construction, no frame callback on the panel's scripts (D-16) | TASK-17 |
| ~~AC-23~~ | — | **Retired in spec v1.1** (D-15: no emblem `Image`s) | ~~TASK-10~~ |
| AC-24 | Automated | `GameClientFactionTests` · `CharacterSelectFactionTests` (silent lookup, connection open → roster; Change Faction greyed out) | TASK-12, TASK-13, TASK-15 |
| AC-25 | Automated | `CharacterSelectFactionTests` (sysmsg 10098 asked; **No** leaves the roster untouched) | TASK-17 |
| AC-26 | Automated | `FactionSelectionLayoutTests` (banner sprite and raycast; no emblem `Image`) | TASK-17 |
| AC-27 | Automated; Manual | `test_dev_server.py` (lookup branches) · MT-04 | TASK-18, TASK-20 |
| AC-28 | Automated; Manual | `test_dev_server.py` (save with `@Insert` 1 / 0) · MT-04, which reads `UserMaxGrow` back | TASK-19, TASK-20 |
| AC-30 | Automated | `FactionSelectionLayoutTests` (`Bleed`'s sprite, dim tint and order) | TASK-21 |
| AC-31 | Automated | `FactionSelectionLayoutTests` (disabled Confirm label grayscale) | TASK-21 |
| AC-32 | Automated | `FactionSelectionLayoutTests` (asset-derived aspect; no painted plate behind Confirm) | TASK-22 |
| AC-29 | Automated; Manual | `test_dev_server.py` (`HasCharacters`, no write) · MT-05 | TASK-19, TASK-20 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| ~~1~~ | ~~Land T00017 first~~ | — | **Done** — T00017 merged (`63fba02`), `main` merged into `T00018` (`f81ff9d`) |
| ~~2~~ | ~~Close the Unity Editor before each implement run~~ | — | **Superseded in rev 2** — `tools/run-tests.ps1` mirrors shadow projects, so the Editor may stay open |
| ~~3~~ | ~~Ask the designer for the two emblems (Q-01)~~ | — | **Retired in rev 2** — spec v1.1 D-15 removed the emblem slots |
| 5 | In the Unity Editor run `Shaiya > Build Character Prefabs`, then `Shaiya > Build Weapon Art`, then `Shaiya > Rebuild Character Select Dais`, and commit the rewritten scene. `CharacterSelect.unity` holds 16 dais-body GUIDs that exist on no machine, so it will not open and 7 `ScreenPrefabTests` fail. Pre-existing, owned by T00017's pipeline | Before TASK-11 | The scene is regenerated, so re-run the three commands |
| 6 | Walk MT-01 and MT-02 in Editor Play Mode against the demo server (**stop any dev server first** — `EmbeddedDemoServer` only runs when nothing holds port 30800) | TASK-05, TASK-11 | N/A — read-only checks |
| 4 | After this ticket merges, continue T00007 (plan rev 3): its TASK-20 reads `GameClient.AccountFaction` | After merge | N/A — ordering |
| 7 | Answer spec Q-02 with a packet capture when you want the faction step to work against a live **`ps_game.exe`**. The dev server no longer needs it (FR-09) | Any time | N/A |
| 7b | **Before MT-04, make the running dev server carry TASK-18 / TASK-19.** Either `python tools/DevServer/build_exe.py` (rebuilds `dist/ShaiyaDevServer.exe`, installs PyInstaller when missing) **or** run `python tools/DevServer/dev_server_gui.py` from source and skip the rebuild. Omitting this walks MT-04 against the old binary, where opcode 781 is still ignored and FR-09 reads as unimplemented | Before TASK-20 | Keep the previous `dist/ShaiyaDevServer.exe`; nothing else is written |
| 8 | Have `sqlcmd` on PATH and `PS_GameData` ONLINE before walking MT-04 / MT-05; `dev_server.py` reads it over Windows authentication, or set `SHAIYA_DB_CONTAINER` for a docker instance | Before TASK-20 | N/A — read path unchanged |
| ~~10~~ | ~~Re-export the backdrop without its painted Confirm (Q-04)~~ | — | **Done 2026-11-08** — the owner supplied `TA_2D_FactionSelect_Backdrop.png` (D-22) |
| 11 | **Close the Unity Editor, or at least the Character Select scene, before a run that edits prefab YAML.** On 2026-11-08 an open Editor saved the scene with `Bleed` and `BackButton` marked removed from the prefab instance | Each run that touches a prefab | Clear `m_RemovedGameObjects` on that instance, or revert the overrides in the Editor |
| 9 | MT-04 **writes** a `UserMaxGrow` row for the test account. To re-run it from scratch: `DELETE FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = 1 AND UserUID = <uid>` | After TASK-20 | That DELETE is the rollback |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.

| Revision | Date | Spec Version | Change | Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-04 | 1.0 | Created plan | All |
| 6 | 2026-11-08 | 1.2 | Added **TASK-22** for the owner's backdrop swap, §3 rows 33 – 37 (the `.jpg` retired), §8's AC-32 row, §9 command 11 (close the Editor before prefab edits) and retired command 10 with Q-04. Ticked tasks untouched | TASK-22 |
| 5 | 2026-11-08 | 1.2 | Added **TASK-21** for the two prefab corrections the owner reported (black letterbox, unreadable disabled Confirm), §3 rows 31 – 32, §8 rows for AC-30 / AC-31, and §9 command 10 for Q-04's art re-export. Ticked tasks untouched | TASK-21 |
| 4 | 2026-11-07 | 1.2 | **Plan-only correction.** §9 had no row for rebuilding `dist/ShaiyaDevServer.exe`, which bundles `dev_server.py`, so MT-04 would have been walked against a build without TASK-18 / TASK-19. Added command 7b (rebuild, or run from source) and named the dev server's run and test commands in §1. No task changed | — (§1, §9) |
| 3 | 2026-11-07 | 1.2 | Added TASK-18 (dev-server lookup), TASK-19 (dev-server write through `usp_Save_Char_Country_E`) and TASK-20 (walk MT-04 / MT-05, which also settles A-02). §3 gained `dev_server.py` and `test_dev_server.py`; §8 gained AC-27 – AC-29; §9 gained the sqlcmd prerequisite and the row-delete rollback. Ticked tasks untouched | TASK-18 – TASK-20 |
| 2 | 2026-11-07 | 1.1 | Brought the plan to spec v1.1: added TASK-12 (connection state), TASK-13 (skip the faction step on a silent lookup), TASK-14 (an unanswered change keeps the panel open), TASK-15 (Change Faction off while the faction is unknown), TASK-16 (both halves shaded, Confirm gated), TASK-17 (land the painted panel and the sysmsg 10098 question). Retired TASK-10 with Q-01 and AC-23. Corrected §1's test command to `tools/run-tests.ps1`, §3's opcode row, and §9's commands; added the dais rebuild and MT-01 commands. Ticked tasks untouched | TASK-10, TASK-12 – TASK-17 |
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 8 | 2026-11-08 | 1.2 | **Plan closed.** TASK-05, TASK-11 and TASK-20 ticked and Plan Status set to `Done`. §1's claim that "no harness reaches the private demo server" was wrong — `NetworkSessionManager.EnsureInstance()` is what starts it and publishes its port on `Config` — so MT-01 and MT-02 were automated as `DemoServerFactionWalkTests` (§3 row 39) instead of walked by hand. MT-04 was walked by the owner; MT-05's two halves are proven by AC-07, the live `admin1` refusal and the unit test asserting no write. MT-03 stays manual and explicitly does not gate the ticket | TASK-05, TASK-11, TASK-20 |
| 7 | 2026-11-08 | 1.2 | Plan side of verify run v1's Case 1 spec correction: §3 gains row 38 for `SafeAreaAdapter`, which the branch modified and no row named, and which AC-30 depends on. No task added, edited, re-ordered or unticked — the corrected FR-09 / AC-27 text describes what TASK-18 already built, and the two open findings (#1, #2) belong to `/webkit-fix`, not the plan | None |
| 1 | 2026-11-04 | 1.0 | Created plan | All |
