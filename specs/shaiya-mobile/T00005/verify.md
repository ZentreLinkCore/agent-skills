# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (base `c8182c3` on `origin/main`, where T00005's network client merged as 0.6.0 in PR #8; 12 commits `84a4bdb`…`997e30f` plus the uncommitted working tree; 327 files changed, `.meta` excluded) |
| Specification File | [spec.md](./spec.md) — version 1.3, status **In Review** (the owner confirmed it for the 2026-11-06 implement run; the document was not flipped) |
| Verification Date | 2026-11-06 |
| Verification Run | v5.2 — fix pass 2026-11-06 by /webkit-fix: Finding #7 already resolved by the §14 amendment; not re-reviewed. (v5.1: Findings #5 and #6 fixed. v5: full run against spec v1.3, every AC, FR, flow, edge case and §13 rule re-graded) |

**Implementation Scope**

- **Frontend:**
  - `Assets/Scripts/UI/Screens/`: 23 files, including the editor-first `LoginScreen`, `CharacterSelectScreen` and `NetworkSessionManager`, and the new `ServerConfigPopup`, `TextEntryPopup`, `NameColorPopup`, `RosterFields`, `MapNameTable`, `CharacterSidePanelView`, `CharacterDaisPreview`, `WeaponMount` and `WeaponModelTable`.
  - `Assets/Scripts/UI/{CardPalette,CathedralAtmosphereEffect,FitHeightToParent}.cs` and `UI/State/CharacterProfile.cs`.
  - 15 new prefabs under `Assets/Prefabs/UI/{Common,Login,CharacterSelect}/`, and **8 modified T00003 prefabs** (Finding #5).
  - Scenes `Login.unity` and `CharacterSelect.unity`; 20 sprites under `Assets/UI/Screens/`; 134 PNGs under `Assets/Resources/UI/`.
- **Backend:** `Assets/Scripts/Network/{PacketSerializer,GameClient,OpcodeTable}.cs` and `Assets/Resources/Network/opcodes.json` (FR-10, FR-11). Every other `Network/` file is unchanged since the base.
- **Database:** None in the client. No SQL or connection string exists under `Assets/Scripts/`. `tools/DevServer/` reads the local `shaiya-mssql` database in its own process, read-only (D-18).
- **Other:**
  - Tests: 30 files under `Assets/Tests/`.
  - `Assets/Editor/AssetPipeline/` (7) and `Assets/Scripts/Formats/` (3).
  - `ProjectSettings/` (6) and `Packages/manifest.json`, `packages-lock.json`.
  - `tools/`: DevServer (2), `asset-extractor` (1), `data-extractor` (1), and an untracked `unity-mcp-server.sh`.
  - `tests/DataBridge.Tests/DataParityTests.cs`, and `CHANGELOG.md` (0.7.0).

---

## 1. Verification Summary

### Overall Status

✅ PASS (1 AC pending manual check) (after fix pass v5.2)

### Summary

Fix pass v5.2 (2026-11-06): Finding #7 was found already resolved by /webkit-fix. §14 now carries the owner's exception for the work it named, and the branch matches that list. No BLOCKER or REQUIRED FIX remains open.

Fix pass v5.1 (2026-11-06): Findings #5 and #6 were fixed by /webkit-fix and confirmed by their own scenarios: a regression test that failed before and passes now, and an empty diff against the base. Finding #7 stays open by the owner's decision, pending a `/webkit-specify` amendment of §14.

Spec v1.3's behaviour is fully implemented. All eleven FRs, five flows, ten edge cases and every §13 rule have enforcement at a cited `file:line`. 44 of 45 acceptance criteria are met by tests reproduced in this run (EditMode **402/402**, PlayMode **115/115**, 0 failures). AC-10 stays UNVERIFIED on its IL2CPP device half.

Three REQUIRED FIX findings come from what else the branch carries, not from the feature, and each breaks a rule written into spec §14:

- **Finding #5:** eight T00003 prefabs were rewritten by a builder re-run. This is v2's Finding #3 regressed, and four of the eight carry real changes.
- **Finding #6:** two `tools/` projects were edited against §14's do-not-change list. One edit hardcodes a database password.
- **Finding #7:** other tickets' work and unrelated packages ride on this branch, against verify v1 #13's rule.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS (fixed: Finding #6; resolved: Finding #7) | Every §4 Included item exists, the v1.3 additions included: `CharacterListEntry` fields at `PacketSerializer.cs:21-57`, the edit exchanges at `GameClient.cs:154-178`, and `tools/DevServer/dev_server.py`. Nothing in Not Included was built: a negative grep finds no Item Mall purchase, combat or entity sync, chat, party, guild, trade, mail, gateway, registration or password reset. The branch also carries out-of-scope work (Finding #7, open by the owner's decision). The `tools/` changes §14 forbids were restored (Finding #6, fixed in v5.1). |
| User Flow | PASS | **Flow 1:** steps 1–5 and all six failure paths (`LoginFlowTests`, green). **Flow 2** (`StateBridgeTests`) and **Flow 3** (`ReconnectTests`, `SessionManagerWiringTests`). **Flow 4** (`HostModalTests`, `HostOverrideTests`). **Flow 5**, new: step 1 opens "CHANGE NAME" prefilled and limited to 30 (`CharacterSelectScreen.cs:482`); steps 2–3 at `:485-489`; step 4 at `:497-504`; step 5 at `:514-522`; the three failure paths at `:526-558` and `TextEntryPopup.ConfirmAsync`, proven end to end by `ARefusedEdit_LeavesTheCharacterUnchanged_AndThePopupOpen`. The header buttons are wired at `:318` → `:462-467`. |
| Functional Requirements | PASS | FR-01 `AsyncSocketClient.cs:291` (`Interlocked.Exchange` dispose-once) · FR-02 `PacketReader.cs:74` · FR-03 no reflection, emit or LINQ on the path (`SerialisationPath_ReferencesNoReflectionEmitOrLinq`; the only `GetType()` in `Network/` is a log line in a catch, `GameClient.cs:125`) · FR-04 `IPacketCipher.cs:37-39` · FR-05 the three rejection messages (`GameClient.cs:19-22`, `LoginClient.cs` `LoginMessages`) · FR-06 `SessionStore` has no password API · FR-07 `ReconnectPolicy.cs:13-14`, `GameClient.cs:300-322` · FR-08 `ServerPlayerStateProvider.cs:29` · FR-09 `NetworkConfig.cs:132` · **FR-10** layout and sentinels at `PacketSerializer.cs:23-56, 271-272, 349-353`, with the "not known, never displayed" rule at `RosterFields.cs:24-27` and `CharacterDaisPreview.cs:82-88` (unknown race → dais hidden) · **FR-11** `GameClient.cs:154-178` (`Unreachable` at `:177`, via `SendAndWait` `:192-214`), validation and messages at `CharacterSelectScreen.cs:526-558`, display changed only on `Ok` (`:486-489, 501-504, 519-522`). |
| Non-functional Requirements | PASS | NFR-01 · NFR-02: `Int32BitsToSingle` at `PacketSerializer.cs:209`; drain budget 0.5 ms at `AsyncSocketClient.cs:26` (`ReceiveAllocationTests`, `DrainBudgetTests` green) · NFR-03 (65,535 cap, `PacketReader.cs:74`) · NFR-04 (opcodes in one JSON, now 19 entries, all provisional) · NFR-05 (`GameClient.cs:251-254`). |
| Technical Design | PASS (fixed: Finding #5) | Every §8 component exists at its path, including the v1.3 rows (`CharacterEditResult`, the edit packets, `EmbeddedDemoServer` extended inside `#if UNITY_EDITOR` at `NetworkSessionManager.cs:175-384`, the dev server). Both wire layouts match §8 field by field: entry `u32 · 32-byte ASCII · u8 · u8 u8 u16 u32 u32 u8 u8 u8` = 52 bytes; edits `u32 + 32-byte ASCII` / `u32 + u32` → `u8`. **FAIL:** §8's `StatusHud` row ("Reused — unchanged by this ticket") does not hold (Finding #5). |
| Acceptance Criteria | PASS | **44/45 met.** UNVERIFIED: AC-10, the IL2CPP device half (§6, MT-04); its static half is proven. Each of the remaining 44 has a passing test in this run. AC-33's badge clause passes by reading the code, not by a test (Improvement #8). Manual halves remain for AC-18/19 (MT-05), AC-33/36/37 (MT-06, MT-07) and AC-39/44 (MT-08), each with automated coverage. |
| Edge Cases | PASS | EC-01 to EC-07 as v4, at current lines. **EC-08:** sentinel → placeholder (`RosterFields.cs:24-27`; `Fill_LeavesWhatTheEntryDoesNotCarryToThePlaceholder`; `AnUnknownRace_HidesTheDais(255)`). **EC-09:** the popups refuse re-entry (`TextEntryPopup.ConfirmAsync`, `NameColorPopup.cs:103-113`) and `SendAndWait` refuses a second exchange (`GameClient.cs:203`). **EC-10:** exact messages, nothing changed on screen (the new PlayMode test; the dev server answers 3 = NotAllowed, probe below). |
| Security Requirements | PASS (fixed: Finding #6) | Every §13 client rule holds (§4). `tools/data-extractor/Program.cs`, with its hardcoded database password, is restored to the base (Finding #6). |

---

## 3. Findings

**Earlier findings, re-tested from scratch rather than trusted:**

| Finding | Re-test in run v5 | Result |
| --- | --- | --- |
| #1 (v2) — `UI.Screens` did not compile | Both suites built and ran in this run (517 tests), and both test assemblies reference `UI.Screens` | Holds |
| #2 (v2) — hardcoded host | `grep -rn 'Config\.Host\s*=\s*"[0-9]' Assets/Scripts/` → nothing; `NetworkConfigTests` green | Holds |
| #3 (v2) — prefab `fileID` churn in eight T00003 prefabs | `git diff c8182c3 -- Assets/Prefabs/UI/{Cards,Hud}/… CombatActionWheel HUDCanvas VirtualJoystick` → all eight differ again | **Does not hold → Finding #5** |
| #4 (v3) — host-override widening not compiled out | `NetworkConfig.cs:132` `#if DEVELOPMENT_BUILD \|\| UNITY_EDITOR`; `HostOverrideTests` green | Holds |

### BLOCKER

None.

### REQUIRED FIX

#### Finding #5

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Prefabs/UI/Cards/{CharacterSheetCard,ItemMallCard}.prefab`, `Assets/Prefabs/UI/{CombatActionWheel,HUDCanvas,VirtualJoystick}.prefab`, `Assets/Prefabs/UI/Hud/{QuickPotionBar,SideUtilityBar,StatusHud}.prefab`. All eight were introduced by commit `84a4bdb` ("temp fixed", 2026-11-03), which also added the `Assets/Editor/ScreenPrefabBuilder.cs` that `bfd5445` later deleted.
- **Specification Reference:** §8 Technical Design — Frontend, `StatusHud` row ("Reused — unchanged by this ticket"); §14 Review findings — verify v1 #12 and verify v2 #3 ("generated assets that §8 marks unchanged stay reverted, and the `Assets/Editor` prefab builders are not re-run on a feature branch").
- **Problem:** v2's Finding #3 has regressed. The same eight prefabs that fix pass v2.1 restored on 2026-11-01 were rewritten again by a builder re-run, and this time four of them carry **real changes**, not only new ids. Merging T00005 would change T00003's HUD and cards without T00003's review.
- **Expected:** These assets are identical to the base; T00005 adds screens and network code and does not touch T00003's HUD.
- **Actual:** All eight are committed and pushed with symmetric diffs (159/509/808/305/334/280/1,191/4 lines). Comparing each file with the base after masking ids (≥ 5-digit numbers):
  - **Ids only:** `CharacterSheetCard`, `ItemMallCard`, `HUDCanvas`, `VirtualJoystick`.
  - **Real changes:**
    - `TouchScaleFeedback.m_Target` goes from `{fileID: 0}` to a set reference on 24 buttons: 12 in `CombatActionWheel`, 8 in `QuickPotionBar`, 4 in `SideUtilityBar`. Which transform each press scales has changed.
    - `StatusHud`: **PortraitFrame loses its sprite** (`m_Sprite` → `{fileID: 0}`) and becomes a raycast target (`m_RaycastTarget: 0 → 1`). The `Level` placeholder text changes from `1` to `70`.
- **Required Action:** Restore the eight files to the base in their own commit: `git checkout c8182c3 -- 'Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab' 'Assets/Prefabs/UI/Cards/ItemMallCard.prefab' 'Assets/Prefabs/UI/CombatActionWheel.prefab' 'Assets/Prefabs/UI/HUDCanvas.prefab' 'Assets/Prefabs/UI/Hud/QuickPotionBar.prefab' 'Assets/Prefabs/UI/Hud/SideUtilityBar.prefab' 'Assets/Prefabs/UI/Hud/StatusHud.prefab' 'Assets/Prefabs/UI/VirtualJoystick.prefab'`, committed as `chore(unity): restore the T00003 prefabs re-serialised by 84a4bdb`. Then confirm `git diff --stat c8182c3 -- Assets/Prefabs/UI/Cards Assets/Prefabs/UI/Hud Assets/Prefabs/UI/CombatActionWheel.prefab Assets/Prefabs/UI/HUDCanvas.prefab Assets/Prefabs/UI/VirtualJoystick.prefab` is empty, and re-run both suites. If the owner wants any of the four real changes (the press-scale targets, or the PortraitFrame sprite), they are T00003 work with their own review, not part of this branch. Do not re-run `Assets/Editor/{CardUIPrefabBuilder,HudStyleBuilder,ScaffoldBuilder}.cs` on this branch.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: all eight prefabs restored to `c8182c3` with `git restore --source=c8182c3 --worktree`, after the owner confirmed none of the four real changes was theirs. Nothing was staged or committed.
  - **Scenario check:** `git diff --stat c8182c3 -- <the eight paths>` is empty, and was still empty after two further Unity runs.
  - **Test:** `Assets/Tests/EditMode/UI/HudDesignTests.cs` `PortraitFrame_KeepsItsRoundFrameSprite`. It failed before (`Expected: not null / But was: null`) and passes now.
  - **Suites:** EditMode **403/403**, PlayMode **115/115**, including all 28 HUD-area tests.

#### Finding #6

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/tools/asset-extractor/AssetExtractor.csproj` (`net8.0` → `net9.0`) and `shaiya-mobile/tools/data-extractor/Program.cs`, both in commit `f761ae6` ("kani lang sa for now", 2026-11-03), committed and pushed. Also the untracked `shaiya-mobile/tools/unity-mcp-server.sh` in the working tree.
- **Specification Reference:** §14 Implementation Notes — Do not change: "`Tools/`, `tools/` (except `tools/DevServer/`, this ticket's development server, D-18)".
- **Problem:** Two of the T00001/T00004 extraction tools were changed on this branch. `data-extractor/Program.cs` now reads its connection string from `SHAIYA_SQL_CONNECTION_STRING` and, failing that on a non-Windows machine, falls back to a literal `Server=localhost,1433;Database=PS_GameDefs;User Id=shaiya;Password=shaiya123;…` compiled into the source.
- **Expected:** No file under `tools/` other than `tools/DevServer/` changes on T00005's branch.
- **Actual:**
  - `git diff c8182c3 -- tools/asset-extractor tools/data-extractor` shows 1 and 5 changed lines, as described above.
  - `git status` shows `?? tools/unity-mcp-server.sh`.
  - The password is a localhost-only development login, and the tool is not part of the shipped client. That is why this is a REQUIRED FIX and not a BLOCKER. It is still a credential in a pushed repository.
- **Required Action:**
  - Restore both files to the base on this branch: `git checkout c8182c3 -- tools/asset-extractor/AssetExtractor.csproj tools/data-extractor/Program.cs`.
  - If the macOS build fix is wanted, carry it on the owning ticket's branch with the fallback removed, so the connection string comes from the environment only.
  - Do not commit `tools/unity-mcp-server.sh` on this branch.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `tools/asset-extractor/AssetExtractor.csproj` and `tools/data-extractor/Program.cs` restored to `c8182c3` (`git restore --source=c8182c3 --worktree`), on the owner's choice.
  - **Scenario check:** `git diff --stat c8182c3 -- tools/asset-extractor tools/data-extractor` is empty, and `grep -rn 'Password=' tools/asset-extractor tools/data-extractor` finds nothing. Before, there were 1 and 5 changed lines and the `shaiya123` literal.
  - **Test:** none. These are two files outside every test runner, restored to their base content; the scenario check above is the evidence.
  - **Not done:** `tools/unity-mcp-server.sh` is left untracked and uncommitted, because the owner's Unity MCP server (`.mcp.json`) runs it.
  - **Owner's to do:** the macOS build fix for the extractors, if still wanted, goes on its own branch.

#### Finding #7

- **Category:** REQUIRED FIX
- **Location:** the branch as a whole:
  - **T00017 (Character Select redesign):** `CharacterDaisPreview.cs`, `WeaponMount.cs`, `WeaponModelTable.cs`, `KillRankTable.cs`, `FitHeightToParent.cs`, the dais rig and layer in `CharacterSelect.unity` and `ProjectSettings/TagManager.asset`, `CharacterSidePanel.prefab` and the roster pages. In commits `40c9fd3` and `49e651c`, and in the uncommitted 2026-11-06 work.
  - **T00004 (asset pipeline):** `Assets/Editor/AssetPipeline/{CharacterPrefabBuilder,CharacterAnimationImporter,ShaiyaRaceSourceLoader,ShaiyaSeed,WeaponArtBuilder,DaisBodyWiring}.cs`, `Assets/Scripts/Formats/{Shaiya3doReader,ShaiyaAniReader,TextureConverter}.cs` and their Art tests (`49e651c`, uncommitted).
  - **T00001:** `tests/DataBridge.Tests/DataParityTests.cs` (`f761ae6`).
  - **Unrelated packages:** `com.unity.ai.assistant` 2.21.0-**pre**.2 and `com.unity.ai.inference` 2.6.1 in `Packages/manifest.json` (`84a4bdb`), plus `ProjectSettings/Packages/com.unity.ai.assistant/` and `com.unity.multiplayer.center/`.
- **Specification Reference:** §14 Review findings — verify v1 #13 ("a branch carries only its own ticket's work; unrelated changes move to their own branch"); §14 Config / environment ("No new package is required beyond T00002's set"); §4 Not Included ("Where the edit buttons, the roster cards and their pages, and the dais model sit and how they look are owned by T00017").
- **Problem:** Merging T00005 would also merge T00017's redesign, T00004's pipeline changes and two Editor AI packages under T00005's verification. None of those has been verified against its own spec: T00017's spec is a v1.1 Draft and records no verify run.
- **Expected:** T00005's branch carries T00005's work only. Other tickets' work moves to their own branches.
- **Actual:**
  - The files above sit on this branch.
  - `com.unity.ai.inference` causes the `SENTIS_ANALYTICS_ENABLED` scripting define to be removed from `ProjectSettings.asset` on every Unity launch. This run's suites produced that diff again, a recompile-and-churn cost noted in `task.md` on 2026-11-06.
  - T00005's own behaviour is unaffected: every T00005 AC passes with this work present.
- **Required Action:** Move the T00017 and T00004 work, and the two AI packages, off this branch. Either rebase them onto the `T00017` branch and a T00004 follow-up branch, or revert them here and re-apply them there. Then re-run both suites here. T00017 then gets its own `/webkit-verify T00017` before it merges. **If the owner instead intends these to ship together on T00005**, that is a stakeholder decision that changes §14's v1 #13 rule and its package line. It is a Case 2 amendment for `/webkit-specify T00005`, not something verify can apply, and until it is made this finding stands.
- **Resolution:** ✅ ALREADY RESOLVED — 2026-11-06 (fix pass v5.2): the rule this finding graded against now carries the owner's exception. Nothing was moved; the v5.1 pass recorded the owner's decision (keep the work on T00005, because `40c9fd3` mixes T00005's edit popups with T00017's layout and the Unity MCP server needs `com.unity.ai.assistant`).
  - **The exception:** `/webkit-specify` (Minor, spec stays v1.3) amended §14 to carry it (`spec.md:695`). It lists everything the branch may carry: T00017's redesign and dais, T00004's `Assets/Editor/AssetPipeline/**` and `Assets/Scripts/Formats/**`, T00001's `DataParityTests.cs`, and three Editor packages. The Config line no longer claims "no new package" for the branch (`spec.md:663`).
  - **Evidence the branch matches the list:**
    - `git diff c8182c3 -- Packages/manifest.json` adds exactly the three packages §14 names: `com.unity.ai.assistant` 2.21.0-pre.2, `com.unity.ai.inference` 2.6.1 and `com.unity.device-simulator.devices` 1.0.1.
    - The one file this finding's Location named that the exception does not list is `ProjectSettings/Packages/com.unity.multiplayer.center/MultiplayerCenterSettings.asset`. It is Unity's settings file for `com.unity.multiplayer.center` 2.1.0, which is already in `main`'s manifest (`c8182c3:Packages/manifest.json:9`), so it is not another ticket's work.
  - **The exception's condition stands:** T00017 is verified against its own spec (`/webkit-verify T00017`) before the merge request.

### IMPROVEMENT

#### Improvement #1

- **Area:** Build size — `shaiya-mobile/Assets/Resources/UI/`
- **Current Situation:** **Grown since v4: 4.3 MB → 31.2 MB** in 150 PNGs (`Login/` 22 MB, `CharacterSelect/` 9 MB). No code loads them any more: the only `Resources.Load` calls under `Assets/Scripts/` are for `NetworkConfig` and `opcodes.json`, since D-16 retired `ScreenImageSkin`. Matching asset GUIDs against every prefab, scene and asset gives 37 PNGs (13.0 MB) referenced, and **113 PNGs (18.2 MB) referenced by nothing**. Everything under `Resources/` is packed into every build regardless.
- **Suggestion:** Delete the 113 unreferenced PNGs after confirming with the owner. Move the 37 referenced ones out of `Resources/`, for example beside the D-16 sprites in `Assets/UI/Screens/`: a direct prefab reference keeps them in the build without `Resources/`.
- **Reason:** `mobile-game.md` §2 routes bundled content through Addressables or `StreamingAssets`. 18 MB that nothing uses is a large share of a mobile download.
- **Resolution:** Open — the 4.3 MB version was deferred by the user on 2026-11-01; the situation has changed since.

#### Improvement #2

- **Area:** Test doubles — `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs:175-384`
- **Current Situation:** `EmbeddedDemoServer`, a ~190-line scripted responder with a credential table (`admin1`…, `:199`), lives in a production file behind `#if UNITY_EDITOR`. It duplicates `FakeShaiyaServer`, and v1.3 grew it again: a mock roster with FR-10 fields, and answers to the three edits.
- **Suggestion:** As v4 recorded, the direct fix is blocked: `Tests.Shared` is constrained to `UNITY_INCLUDE_TESTS`. The dev server (D-18) now covers the Editor's realistic case, which makes shrinking the embedded one to the minimum the Editor needs a reasonable alternative.
- **Reason:** Two fake servers drift. They already answer an edit differently: the embedded one answers `NameTaken` for a mock name, the shared one returns a scripted result.
- **Resolution:** ❌ NOT FIXED — not applicable as written (v2.1), carried.

#### Improvements #3–#6

Resolved in fix pass v2.1 and re-checked this run, all holding:

- **#3:** `opcodes.json` carries `_note` and `_confirmed`; the six v1.3 opcodes are outside `_confirmed`.
- **#4:** suspended send guard at `GameClient.cs:199`.
- **#5:** tightened NFR-02 assertions.
- **#6:** `ReadFixedString` span overload.

#### Improvement #7

- **Area:** Test reliability — `shaiya-mobile/Assets/Tests/PlayMode/Network/DrainBudgetTests.cs:77`
- **Current Situation:** Unchanged since v4. The distribution assertions (`:73-76`) are now joined by the wall-clock `worstMs < 2.0` against a 0.5 ms budget. It passed in both suite runs on 2026-11-06; it failed once in five runs on 2026-11-01 under load.
- **Suggestion:** Keep the distribution assertions as the gate, and make the wall-clock one a loose ceiling or condition it on a quiet machine.
- **Reason:** A gate that goes red on unchanged code teaches re-running until green.
- **Resolution:** Open

#### Improvement #8

- **Area:** Coverage of AC-33 — `shaiya-mobile/Assets/Tests/PlayMode/Network/HostModalTests.cs`
- **Current Situation:** Still no assertion on the badge. After the editor-first refactor, the badge is written by `LoginScreen.RefreshServerBadge` (`LoginScreen.cs:198-203`), handed to `ServerConfigPopup.Open` as the save callback (`:210`). It is correct by reading the code, but nothing would catch it breaking.
- **Suggestion:** In `SavingAHost_PersistsIt_AndLeavesBothPortsAlone`, assert that `serverBadgeText` contains `Server: 192.168.1.20`.
- **Reason:** The badge is the only feedback that the override took effect.
- **Resolution:** Open

#### Improvement #9

- **Area:** Query construction — `shaiya-mobile/tools/DevServer/dev_server.py:72, 92`
- **Current Situation:** SQL is built with f-strings and passed to `sqlcmd`. §13's development-server row is met: the account is allow-listed against `^[A-Za-z0-9_]{1,12}$` before `:72`, and the ids are integers. So nothing is injectable today.
- **Suggestion:** Pass values as `sqlcmd -v` variables (`$(account)`) instead of interpolating them, per `core/security-baseline.md` ("Bind parameters in every custom query; no interpolated raw SQL").
- **Reason:** The allow-list is the only barrier. A later query that takes a character name, which the edit packets now carry, would not be covered by it.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Capture the live wire format from `ps_login.exe` / `sdev.dll` and replace the provisional framing widths, opcode values (now 19, all provisional) and the pass-through cipher.
- **Reason Not Included:** D-09, D-10 and D-17 deliberately keep all of it as data and configuration.
- **Future Consideration:** Before MT-01 and before any non-loopback host. The D-10 guard blocks the unsafe path until then.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS |
| Authorization | PASS |
| Input Validation | PASS |
| Data Exposure | PASS (fixed: Finding #6) |
| API Security | PASS |
| Transport Confidentiality (§13) | PASS |

**Issues:** None open. Finding #6, a database password literal in `tools/data-extractor/Program.cs`, was fixed in fix pass v5.1.

Each §13 rule was re-checked against source in this run:

- **Authentication:**
  - The password is never stored: `SessionStore` has no API for it.
  - The token is persisted only when `Resumable`.
  - The dev server compares passwords with `hmac.compare_digest`, after the account allow-list (`dev_server.py:70-72, 134`).
- **Authorization, FR-11:**
  - An edit carries only `SelectedProfile.Id`, from the received roster (`CharacterSelectScreen.cs:459-460`).
  - Every refusal leaves the character unchanged (new PlayMode test).
  - The dev server returns an empty roster without a session, and refuses a bogus token (probe, §6).
- **Input validation:**
  - Name: 1–30 ASCII letters and digits. Title: 0–30 printable ASCII, empty clears (`CharacterSelectScreen.cs:526-545`).
  - Colour: palette only (`NameColorPopup.cs:24, 43`).
  - Inbound roster: count capped at 64 (`PacketSerializer.cs:349`), and a short payload fails the whole read (`r.Ok`).
  - Frame length bounds-checked before sizing (`PacketReader.cs:74`).
- **Data exposure:**
  - No password or token in logs or `PlayerPrefs`; the only key written is `Shaiya_ServerHost`.
  - Mock credentials and the `EDITOR-SESSION-TOKEN` sit inside `#if UNITY_EDITOR` (`NetworkSessionManager.cs:175-384`).
  - **FAIL** for the `tools/` password (#6).
- **Transport confidentiality:** unchanged since v4. `LoginClient.cs:108` goes through `IsPermittedUnderNonConfidentialCipher(BuildMode.IsDevelopment)`, and the widening is compiled out (`NetworkConfig.cs:132`).

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — the client issues no query (§8 Database). The dev server's queries are development-only and outside the client |
| API Performance | PASS |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** None open against a spec target.

- **NFR-02:** re-measured, both tests green.
- **§14 slim dais bodies:** `TheDais_BodiesInstanceTheirSlimDaisPrefabs` is green, so the server list is not held up by 1,166 clips.
- **§14 canvas depth:** `EveryGraphic_IsDrawnAtTheCanvasDepth` is green.
- **Build size:** 18.2 MB of unreferenced art ships in every build (Improvement #1). No spec limit applies, so it is not a FAIL.

---

## 6. Testing Review

### Existing Tests

- **Status:** **Passing — reproduced in this run** (2026-11-06 11:45–11:51):
  - `Unity -batchmode -nographics -projectPath shaiya-mobile -runTests -testPlatform EditMode` → **402/402 passed**, 0 failed, 0 skipped.
  - `-testPlatform PlayMode` → **115/115 passed**, 0 failed, 0 skipped.
- **Implemented:** YES. v1.3 adds `CharacterEditTests` (PlayMode, 5 tests including the two from the 2026-11-06 implement run), `RosterAndHeaderActionTests` (EditMode) and round-trip cases in `PacketSerializerTests`. `EveryRegisteredType_HasARoundTripCase` covers all four new packet types.
- **Coverage:** Every v1.3 AC has a passing test: AC-38 to AC-45 map to the tests named in plan §8, all green. Two notes:
  - AC-44's test lives in PlayMode `CharacterEditTests`, not the EditMode file plan TASK-33 names. This is plan drift recorded by the implement run, for `/webkit-specify`.
  - Build mode is still the structural limit: the Editor is always a development build, so AC-37's release branches can be proven only by MT-07.

### Manual Verification

> T00005 closed on 2026-11-01 with TASK-24 and TASK-25 **retired, not completed**; spec v1.3 reopened it. This table is where the manual scenarios are tracked.

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| Full EditMode suite | All pass | 402/402 passed, 0 failed | PASS |
| Full PlayMode suite | All pass | 115/115 passed, 0 failed | PASS |
| AC-10 / MT-04: iOS IL2CPP device build | Serialisation works; no AOT or JIT exception | Static half re-proven (`SerialisationPath_ReferencesNoReflectionEmitOrLinq` green; no reflection in the new packet code). The device half has never been built | Not run — needs iOS hardware and the iOS build module |
| MT-01: real-server login | Reaches character select against the real server | The development database is now restored in Docker (`shaiya-mssql`), but the six `ps_*` services are Windows services that this macOS machine does not run | Not run |
| MT-02 / MT-03: aeroplane mode 3 s; background 30 s | Reconnect within 5 s; resume without credentials | Covered in the Editor by `ReconnectTests` (green); radio and OS behaviour unverified | Not run — needs a phone |
| MT-05: inspect `PlayerPrefs` and storage after login | No password or token in plaintext | Re-verified statically; Keystore and Keychain code has never executed | Not run — needs a device |
| MT-06 / MT-07: development build on a LAN; release build with a stored override | Badge updates and guard permits; no gear in release | `HostModalTests`, `HostOverrideTests` green | Not run — needs devices |
| **MT-08** (new): dev server + Editor login with a local account | Database roster shown; no `EmbeddedDemoServer`; rename → "This character cannot be changed." | **Server half run this session:** read-only probe of `dev_server.py` (PID 24539, `127.0.0.1:30800/30810`), 6/6 PASS — malformed account rejected (result 1); bogus token refused (code 2); roster empty without a session; Rename, SetTitle and SetNameColor each answered NotAllowed (result 3). **Editor half not run:** it needs a real local account; no credential was read from the database | Partly run — the Editor login remains (closes plan TASK-34) |

---

## 7. Specification Impact Decision

### NO SPEC CHANGE REQUIRED

**Reason:** Spec v1.3 is implementable as written and is implemented. No Case 1 error was found.

- The spec's §14 rules are what Findings #5–#7 grade against, and they are internally consistent. §8 Frontend lists the dais among the screen's components while §4 assigns its specification to T00017; that describes the screen's composition and does not authorise carrying T00017's commits.
- Finding #7 could become a **Case 2** change if the owner decides the other tickets' work ships with T00005. That would be `/webkit-specify T00005`, not applied here.
- The plan drift (the AC-44 test's location) is a plan-only correction for `/webkit-specify`, not a spec error.

**Applied:** No — nothing to apply.

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes: #5 and #6 were fixed in fix pass v5.1, and #7 was resolved by the §14 amendment in fix pass v5.2.

**Before the merge request, none of them a finding:**

0. **§14's exception has a condition:** the T00017 work this branch carries is verified against T00017's own spec first, with `/webkit-verify T00017`. This report certifies T00005's spec only.

1. **The spec is still `In Review`.** v1.3 was a Major change. The owner confirmed it for implementation, but only `/webkit-specify` can flip the Status.
2. **The working tree holds uncommitted work.** That covers the 2026-11-06 owner sessions, and this ticket's implement-run changes: `CharacterEditTests.cs`, `FakeShaiyaServer.cs`, `CHANGELOG.md`, and `ProjectSettings.asset` with 0.7.0 / versionCode 7. `ProjectSettings.asset` also carries the `SENTIS_ANALYTICS_ENABLED` removal (`com.unity.ai.inference`'s side effect, recorded in §14 Config). Since fix pass v5.1 it also carries the eight restored prefabs, the two restored `tools/` files and the new `HudDesignTests` case.
3. **TASK-34 is the one unticked task.** MT-08's Editor login closes it.

Open improvements, none required: #1 (31.2 MB of `Resources/UI`, 18.2 MB unreferenced), #2, #7, #8, #9.

<!-- Run history -->
- v1 — 2026-10-31 — initial adversarial run; 1 BLOCKER, 12 REQUIRED FIX, 5 IMPROVEMENT, 1 OUT OF SCOPE; 25/32 AC met — ❌ FAILED
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: Findings #1–#11 fixed, #12 and #13 open; 31/32 AC met — ⚠ PASS WITH FIXES
- v1.2 — 2026-11-01 — fix pass by /webkit-fix: #12 and #13 reverted on approval; all 13 closed, 31/32 AC met, AC-10 pending MT-04 — ✅ PASS
- v2 — 2026-11-01 — full re-run against the working tree; uncommitted UI/Screens work breaks the `UI.Screens` build (9 × CS0103) and takes the whole PlayMode suite with it; adds an unspecified host override; Finding #12's prefab churn regressed. 1 BLOCKER, 2 REQUIRED FIX, 6 IMPROVEMENT, 1 OUT OF SCOPE; 13/32 AC met — ❌ FAILED
- v2.1 — 2026-11-01 — fix pass by /webkit-fix: Findings #1 and #3 fixed, #2 partially applied and still open; Improvements #3–#6 fixed, #1 deferred, #2 not applicable; both suites run for the first time since the BLOCKER (EditMode 175/175, PlayMode 95/95); 31/32 AC met — ⚠ PASS WITH FIXES
- v3 — 2026-11-01 — scoped (AC-30, AC-33–AC-37 + FR-09, EC-06/07, Flow 4, §13, D-14/15, Finding #2): all six scoped AC met and Finding #2 closed; new Finding #4 — §13's "compiled out" mechanism not implemented; Case 1 spec error corrected in D-14; EditMode 183/183, PlayMode 98/99 (one load-sensitive drain failure, green in isolation) — ⚠ PASS WITH FIXES (scoped)
- v3.1 — 2026-11-01 — fix pass by /webkit-fix: Finding #4 fixed (`BuildMode` now compile-time via `#if DEVELOPMENT_BUILD || UNITY_EDITOR`), confirmed by a test that failed before and passes now; EditMode 184/184, PlayMode 99/99 — ✅ PASS (scoped)
- v4 — 2026-11-01 — full run, the merge gate; all nine FRs, seven ECs, five NFRs and §13 re-checked at source; all four prior findings re-tested and holding; 36/37 AC met (AC-10 pending MT-04); EditMode 184/184, PlayMode 99/99 — ✅ PASS, READY FOR MERGE
- v5 — 2026-11-06 — full run against spec v1.3 (FR-10, FR-11, Flow 5, D-17–D-19, AC-38–AC-45); behaviour complete, 44/45 AC met (AC-10 pending MT-04); EditMode 402/402, PlayMode 115/115; v2 Finding #3 regressed with real changes (Finding #5); `tools/` edited against §14 with a hardcoded DB password (Finding #6); T00017 / T00004 work and Editor AI packages on the branch against v1 #13 (Finding #7). 0 BLOCKER, 3 REQUIRED FIX, 6 open IMPROVEMENT, 1 OUT OF SCOPE — ⚠ PASS WITH FIXES
- v5.1 — 2026-11-06 — fix pass by /webkit-fix: #5 fixed (eight prefabs restored; `PortraitFrame_KeepsItsRoundFrameSprite` failed before and passes now); #6 fixed (two `tools/` files restored; password literal gone); #7 not fixed (owner decision; to `/webkit-specify`); EditMode 403/403, PlayMode 115/115 — ⚠ PASS WITH FIXES (after fix pass v5.1)
- v5.2 — 2026-11-06 — fix pass by /webkit-fix: #7 already resolved by `/webkit-specify`'s §14 amendment (owner's exception to verify v1 #13); the branch's packages and carried work match the exception's list; no code changed — ✅ PASS (1 AC pending manual check) (after fix pass v5.2)
