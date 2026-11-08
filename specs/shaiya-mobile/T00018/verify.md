# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Branch | `T00018` (base `origin/main`, 3 commits, 49 files committed) + **12 modified working-tree files**. v3 grades the **working tree**, because T00018's own FR-06 fix is not yet committed — and that same tree carries four hunks of unrelated device-testing scaffolding (Finding #4) |
| Specification File | [spec.md](./spec.md) — version 1.2, status Draft |
| Verification Date | 2026-11-08 |
| Verification Run | v3.1 — fix pass 2026-11-08 by /webkit-fix: Findings #4 and #5 fixed; not re-reviewed |

**Implementation Scope**

- **Frontend:** `FactionSelectionView.cs` (new), `CharacterSelectScreen.cs`, `CharacterActionsView.cs`, `SafeAreaAdapter.cs`, `FactionSelectionUI.prefab` (new), `CharacterSelectionUI.prefab`, `CharacterSelect.unity`, the backdrop / bleed / header art
- **Backend:** `GameClient.cs`, `PacketSerializer.cs`, `OpcodeTable.cs`, `opcodes.json`, `NetworkSessionManager.cs` (`EmbeddedDemoServer`), `tools/DevServer/dev_server.py`
- **Database:** none in this repository. `PS_GameData.dbo.UserMaxGrow` is written only by `usp_Save_Char_Country_E`, called from `dev_server.py` (FR-09, D-17). No schema change
- **Other:** `FakeShaiyaServer.cs`, 5 Unity test fixtures, `test_dev_server.py`, `CHANGELOG.md`, `ProjectSettings.asset` (0.8.0 / 8 → 0.9.0 / 9)

---

## 1. Verification Summary

### Overall Status

✅ PASS (after fix pass v3.1)

### Summary

**Fix pass v3.1 (2026-11-08): Findings #4 and #5 fixed by /webkit-fix and confirmed by their own scenarios.** EditMode **489/489** (`HostOverrideTests` back to 9/9), `test_dev_server` **26/26**, and all three `DemoServerFactionWalkTests` pass while asserting the **rendered** `FactionLabel.text`. Every active acceptance criterion is now met, and the branch carries none of the scaffolding. The one remaining PlayMode failure is the pre-existing `InputAllocationTests` flake — a sixth distinct control and frame (`Utility_Rest` f82) on 2026-11-08 — which belongs to R00001 / T00017.

**Full run v3 (2026-11-08) — the faction feature is complete; the working tree is not merge-clean.**

**T00018's own work passes, and the branch is merge-safe.** Findings #1, #2 and #3 are closed and were re-tested here rather than taken on their Resolution lines. With port 30800 freed, **PlayMode ran 158/158, 0 failed, 0 skipped**, and `DemoServerFactionWalkTests` **walked AC-21 for the first time** — all three cases passed against the real `EmbeddedDemoServer`. 29 of 30 active ACs are fully met; **AC-21 is PARTIAL** because its own fixture asserts the model where the criterion is worded about rendered text (Finding #5).

**The ❌ FAILED status is about this working tree, not about the branch.** T00018's four files were committed alone (`38991a7`) and the branch tip was then checked guard by guard: no scaffolding ever entered it (Finding #4's Resolution). A merge of `T00018` carries none of it.

**One BLOCKER, and it is not this feature's code.** The working tree carries four hunks of device-testing scaffolding — in `NetworkConfig.cs`, `LoginScreen.cs` and `dev_server.py` — that no T00018 requirement authorises and that remove three guards. Two of them break tests **deterministically**: `HostOverrideTests.PrivateRanges_ArePermitted_OnlyInADevelopmentBuild` (8/9) and two of `test_dev_server.py`'s 26. That makes the status ❌ FAILED by **SC-05**, which requires both suites at 100% except failures recorded before this ticket. The fix costs a minute — do not stage those hunks (Finding #4). Nothing in the faction feature changes.

**Fix pass v2.2 (2026-11-08): Finding #3 fixed by /webkit-fix and confirmed by its own scenario.** The faction now renders on the roster from a label on `CharacterSelectionView`, so the requirement is met without reviving the panel T00017 D-14 removed. Evidence below; EditMode **489/489**, `CharacterSelectFactionTests` **21/21**.

**Fix pass v2.1 (2026-11-08): Finding #3 was attempted and reverted — it cannot be closed by code.** The fix passed its own scenario (21/21) and then failed `EveryInspectorReference_IsWired` with 21 unwired fields, because T00017 D-14 records that the owner **deleted** this panel from the screen. Finding #3 stays open as a **Case 2** requirement decision (§7). The tree is back to its committed state: EditMode **489/489**, PlayMode **158/158**.

**Scoped run v2 (2026-11-08) — FR-06 is not delivered.** The roster never shows the account's faction: `CharacterSelectScreen.cs:640` guards the render behind `if (Information != null)`, and `CharacterSelectionView.information` is `{fileID: 0}` in both the prefab and the scene, so `CharacterInformationView.Bind` is never called. **AC-20 moves MET → NOT MET** and **AC-08 MET → PARTIAL**: v1 graded them on tests that assert `SelectedProfile.Faction` — the model — while both ACs are worded about rendered text. Finding #3 opened. Everything outside the scope carries from v1 / v1.1, which fixed Findings #1 and #2.

The faction feature itself is built to the specification: 27 of 31 active acceptance criteria are met with automated evidence, and the dev-server half is now confirmed against the live database — `UserMaxGrow` holds two real rows written through `usp_Save_Char_Country_E` with `MaxGrow = 3`, and re-entry is answered from them. One blocker is unrelated to the faction flow but lands on its exit path: removing T00017's empty-roster popup on 2026-11-08 took away the only control that leaves Character Select for an account with no characters, which is exactly the account this feature creates. One required fix remains in the dev server's database-failure path, and the spec contradicts itself in four places, all corrected in place here.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS *(fixed: Finding #4)* | Everything in Included exists, and the faction feature adds nothing the spec did not authorise. The scaffolding that breached §4 has been restored; the only change left outside the spec is `NetworkSessionManager.cs`'s `#if UNITY_EDITOR` guard around `_demoServer`, which keeps T00018's own Editor demo server out of device builds and was kept deliberately. Nothing in Not Included was built: no race/class/name choice, no game-mode selection (`MaxGrow` is left to the procedure, D-18), no emblem `Image`s (AC-26), no confirmation popup inside the panel (D-09; the sysmsg 10098 question is D-14's, outside it). The §4 exception for `dev_server.py` is honoured — it makes exactly one write |
| User Flow | PASS *(fixed: Finding #3)* | Flows 1 and 4 implemented as written; Flow 1's exit now has a wired Back. Flow 2 step 2 and Flow 3 step 3 now hold — the roster names the faction from `CharacterSelectionView.factionLabel`, the panel having been removed by T00017 D-14 |
| Functional Requirements | PASS *(fixed: Finding #3)* | FR-01 – FR-05, FR-07, FR-08 implemented and evidenced; FR-09 fixed in v1.1. **FR-06 now met**: the model half at `CharacterSelectScreen.cs:384` and the render half at `CharacterSelectionView.cs:56-59`, called at `CharacterSelectScreen.cs:336` before the empty/populated branch |
| Non-functional Requirements | PASS | NFR-01 no faction reaches `PlayerPrefs` or any file (`grep PlayerPrefs … \| grep -i faction` → empty); NFR-02 / AC-22 by construction (D-16); NFR-03 two authored cards; NFR-04 `ScreenPrefabTests` green; NFR-05 verified by AC-10 – AC-13; NFR-06 `ScreenTouchTargetTests` green and every control ≥ 126 units; NFR-07 AC-30 / AC-31 green |
| Technical Design | PASS | Every component, opcode, packet and procedure contract matches §8. Two stale §8 rows (`ConfirmButton`, the missing `SafeAreaAdapter`) were corrected in place as Case 1. The `BackButton` row's `126 × 126` still lags the build — that is Case 2 spec text, not a code defect, and AC-18 / NFR-06 are met |
| Acceptance Criteria | PASS *(fixed: Finding #5)* | **30/30 active met** (AC-23 retired in v1.1). AC-20, AC-08 and now **AC-21** assert the rendered `FactionLabel.text`. AC-27, AC-28 and AC-29 remain evidenced partly by the owner's database walk rather than their literal Given (§6) |
| Edge Cases | PASS *(fixed: Finding #2)* | EC-01 – EC-14 implemented and evidenced, EC-13 included |
| Security Requirements | PASS *(fixed: Finding #4)* | §13 holds in full (see §4). R00001's §13 is restored too: `NetworkConfig.cs:79` refuses a private-range host in a release build again, and `HostOverrideTests` is 9/9 |

---

## 3. Findings

### BLOCKER

#### Finding #4

- **Category:** BLOCKER
- **Location:** `Assets/Scripts/Network/NetworkConfig.cs:79`; `Assets/Scripts/UI/Screens/LoginScreen.cs:139`; `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:100-101`; `tools/DevServer/dev_server.py:71` and `:420` — all **uncommitted working-tree changes**, and all four files carry the identical mtime **20:56:23** on 2026-11-08, after this branch's last commit: one batch edit, not four unrelated ones
- **Specification Reference:** §2 SC-05 (both suites at 100%); §4 Not Included ("Any change to `ps_game.exe` or to the database schema"; the `dev_server.py` exception is FR-09's **one** write, nothing else). The guards themselves belong to R00001 / D-14 and its §13
- **Problem:** The working tree carries four hunks of device-testing scaffolding that no T00018 requirement authorises, three of which remove a guard. They are plainly deliberate — together they let a physical phone reach a PC's dev server over the LAN, and an APK was built at 20:11 — but they are not this ticket's code and they must not be committed.
- **Expected Behavior:** SC-05 requires EditMode and PlayMode at 100%, except failures recorded before this ticket. R00001 §13 requires a release build to refuse a private-range host under a non-confidential cipher; `HostOverrideTests:47` states it as "§13 is absolute there". `dev_server.py`'s own comment at `:417-419` requires a second dev server to **fail** on a taken port rather than silently steal the first one's clients.
- **Actual Behavior:** Four changes, by evidence:
  1. `NetworkConfig.cs:79` — `if (!developmentBuild) return false;` deleted, so `IsPermittedUnderNonConfidentialCipher` now returns true for any RFC 1918 host **in a release build**. Confirmed red: `HostOverrideTests` **8 passed, 1 failed**, `PrivateRanges_ArePermitted_OnlyInADevelopmentBuild` → "10.0.0.5 must be refused in a release build".
  2. `LoginScreen.cs:139` — `BuildMode.IsDevelopment` replaced by the literal `true`, so the server-config button is active in a release build. **No test catches this**: `HostModalTests:47` asserts the Editor *is* a development build, so the literal and the real value agree wherever the suites run. It is visible only in a shipped build.
  3. `dev_server.py:71` — `HOST` moved from `127.0.0.1` to `0.0.0.0`, putting a server that executes SQL against the live `PS_GameData` on every interface of the machine.
  4. `dev_server.py:420` — `SO_EXCLUSIVEADDRUSE` replaced by `SO_REUSEADDR`, removing the "mine alone" bind. Confirmed red: `test_dev_server.py` **24 passed, 2 failed** — `test_a_taken_port_fails_before_the_banner` and `test_a_taken_second_port_leaves_the_first_closed_too`.
  5. `NetworkSessionManager.cs:100-101` — `BuildMode.IsDevelopment` replaced by the literal `true` in both the `PlayerPrefs` read and the `ResolveHost` call, so a **release** build now applies a stored host override. This contradicts **AC-37** directly ("a release build ignores an override an earlier development build left behind") and is **untested**: `HostOverrideTests.StoredOverride_IsUsed_OnlyInADevelopmentBuild` exercises `NetworkConfig.ResolveHost` with an explicit flag, so it never sees this caller.

  **One change in that file is not scaffolding and should be kept:** the `#if UNITY_EDITOR` guards around `_demoServer` (`:25-27`, `:171-173`) keep the Editor demo server out of device builds, which is correct. `NetworkSessionManager.cs` therefore cannot be reverted wholesale — its two hunks must be separated.
- **Impact:** Committed as they stand, a release APK would accept a private-range server under a non-confidential cipher — the exact case R00001 §13 calls absolute, because that is the path a password takes off the device — and would expose the host-override UI to players. (3) and (4) compound each other: a dev server now reachable from the whole LAN can also be silently displaced by a second one binding the same port. The suites are red today, so SC-05 is unmet regardless.
- **Required Action:** **Do not stage these hunks.** Commit T00018's own four files only — `CharacterSelectionUI.prefab`, `CharacterSelectScreen.cs`, `CharacterSelectionView.cs`, `CharacterSelectFactionTests.cs` — which keeps the **branch** clean whatever the working tree holds; `NetworkSessionManager.cs` is excluded because its `#if UNITY_EDITOR` fix and its AC-37 scaffolding sit in the same file and must be split first. Keep the scaffolding locally while testing on the phone, and restore those files before the merge. If LAN device testing should become a supported mode, that is its own ticket: a build-mode-gated host setting, not a deleted guard. Re-run both suites plus `python -m unittest test_dev_server` afterwards; all three must be green for SC-05.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: discharged in both halves. **Branch half:** T00018's files were committed alone (`38991a7`) and the tip checked guard by guard, so no scaffolding ever entered the branch. **Tree half:** `NetworkConfig.cs`, `LoginScreen.cs` and `dev_server.py` restored to `HEAD`, and `NetworkSessionManager.cs:98-101` reverted **surgically** — its `#if UNITY_EDITOR` guards around `_demoServer` are correct and were kept, so the file now differs from `HEAD` by those four lines only. The five hunks were saved first as `lan-device-testing.patch`, so the phone-testing setup can be restored with one `git apply`. Test: `HostOverrideTests` **9/9** inside EditMode **489/489** (was 8/9), and `python -m unittest test_dev_server` **26/26** (was 24/26) — both failed before, both pass now.

#### Finding #5

- **Category:** REQUIRED FIX
- **Location:** `Assets/Tests/PlayMode/Network/DemoServerFactionWalkTests.cs:136` and `:170`
- **Specification Reference:** §10 AC-21
- **Problem:** AC-21's automation asserts the **model**, not the rendered text — the same defect Finding #3 was opened for, reintroduced in the fixture written to close AC-21.
- **Expected Behavior:** AC-21 ends: "`admin1`: the roster with its 3 characters, no panel, and **'Faction: Alliance of Light'**". That is a string on screen, so the assertion belongs on `CharacterSelectionView.FactionLabel.text`.
- **Actual Behavior:** `:136` asserts `_screen.SelectedProfile!.Faction` — `CharacterProfile`, the model. `:170` asserts `_manager.GameClient.AccountFaction` under the message "the roster now names Alliance of Light", where "names" describes a label the assertion never reads. Both passed in run v3 (3/3, 158/158), so AC-21 is currently signed off by checks that cannot observe the clause they stand for: delete `factionLabel` from the prefab and these two still pass.
- **Impact:** Bounded today — Finding #3's three tests do assert the rendered text for AC-20, AC-08 and the empty roster, so the label is genuinely covered. The damage is to AC-21 specifically: the one criterion whose whole purpose is an end-to-end walk against a real demo server is the one not checking what the player sees. This is exactly how FR-06 stayed unbuilt through two green reviews.
- **Required Action:** At `:136`, replace the model assertion with `Assert.AreEqual("Faction: Alliance of Light", _roster.FactionLabel!.text)`. At `:170`, add the same assertion for Light alongside the existing `AccountFaction` check, or reword the message to say what it actually asserts. Keep the `AccountFaction` assertions: they are the server-authority half (D-07) and are worth checking on their own.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: `DemoServerFactionWalkTests:136` and `:170` now assert `_roster.FactionLabel!.text == "Faction: Alliance of Light"`, the string AC-21 words. Applied as an **addition** rather than the report's literal replacement at `:136`: the `SelectedProfile.Faction` check was kept beside it, because FR-06 also requires the selected card to report what the roster shows, and dropping it would lose coverage the finding never asked to remove. The `AccountFaction` assertion at `:170` was kept as the report directs (server authority, D-07) and its message corrected to say what it asserts. Test: all three walk cases **Passed** against the real `EmbeddedDemoServer` in a **0-skipped** PlayMode run; the assertion is falsifiable by construction, since an unwired `factionLabel` makes `FactionLabel` null and `!.` throw.

#### Finding #1

- **Category:** BLOCKER
- **Location:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:330-361`; `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab:342`; `Assets/Scenes/CharacterSelect.unity:2019-2022`
- **Specification Reference:** §5 Flow 1, step 5 ("the roster shows, empty for a new account"); otherwise N/A — release blocker (the player cannot leave the screen)
- **Problem:** A new account that completes the faction step lands on an empty roster and has no control that leaves it. Until 2026-11-08 the empty branch opened `EmptyRosterPopup` and wired its `PrimaryButton` to `ShowServers(servers)` — the only way out for an account with no characters. That call was removed. The branch now reads `characterSelection.BackButton`, which is `{fileID: 0}` in the prefab (`:342`) **and** overridden to `{fileID: 0}` again in the scene instance (`CharacterSelect.unity:2019-2022`), so the `if (back != null)` guard at `:353` never fires.
- **Expected Behavior:** A new account that finishes Flow 1 can return to server selection, as it could before this branch.
- **Actual Behavior:** On the empty roster: Enter Realm is disabled (`ScreenPrefabRuntimeTests` asserts `ready.interactable` is false), Create / Delete / Settings are disabled by `DisableUntilImplemented`, Change Faction is interactable but reopens the panel whose Back returns to the same roster (`_factionFromRoster: true` → `ShowCharacters`, `CharacterSelectScreen.cs:462-464`), and the page bar only pages. `grep -rn "KeyCode.Escape\|OnBackPressed" Assets/Scripts/` returns nothing, so there is no hardware-back route either. The only exit is killing the app.
- **Impact:** The account this feature exists for — a brand-new one — is trapped on Character Select immediately after using it. This is a regression introduced on this branch today, not a pre-existing gap: the popup's button was a working exit yesterday.
- **Required Action:** Give the roster a real Back. Preferred: add a `BackButton` GameObject to `CharacterSelectionUI.prefab`, assign `CharacterSelectionView.backButton` to its `Button`, and clear the scene override at `CharacterSelect.unity:2019-2022` — the wiring already exists on both paths (`CharacterSelectScreen.cs:353-360` for the empty roster, `:409-415` for the populated one), so nothing else changes. Alternative: restore `ShowEmptyRoster()` but with the popup's title and body text removed, keeping only its button. Placement on the roster is the owner's call.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: took the preferred option. Added a `BackButton` to the roster prefab (`CharacterSelectionUI.prefab:1546-1790`), wired `CharacterSelectionView.backButton` to its `Button` (`:343`), added it to `CharacterSelection`'s children, and deleted the scene override that re-nulled it (`CharacterSelect.unity`, the 4-line `propertyPath: backButton` entry). Placement follows the convention the codebase already states — top-right, 21 from both edges, the painted bronze plate drawn `preserveAspect` inside a 300 × 126 hit area, identical to the faction panel's Back (T00017 D-05; `CharacterSelectionLayoutTests.cs:174`). Nothing else was anchored top-right in either the prefab or the scene, and the Logo stops at x ±190. Test: `Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` → `TheEmptyRoster_HasNoPopup_AndItsBackReturnsToTheServers` (this assertion threw `NullReferenceException` on the old code during verify run v1; it now taps Back and lands on server selection). **Placement is still the owner's to move** — the fix is the button existing and being wired.

### REQUIRED FIX

#### Finding #2

- **Category:** REQUIRED FIX
- **Location:** `tools/DevServer/dev_server.py:317-327`
- **Specification Reference:** §11 Edge Cases — EC-13; §8 Technical Design — External Services, the `dev_server.py` row
- **Problem:** When `sqlcmd` fails or the database is unreachable, the lookup handler catches the exception, sets `faction = None`, and line 327 still sends a frame — encoding `None` as `HasFaction = 0`. The client reads `HasFaction = 0` as **"answered, no faction"** and opens the faction panel (FR-02; `CharacterSelectScreen.cs:291-297`). Confirm then calls the same broken database and answers `3`, so the player gets "Faction selection failed" on a panel they should never have seen.
- **Expected:** EC-13 — "The error is logged and **nothing is answered**, so the client falls back to EC-11 (faction unknown → the roster) rather than hanging." §8 says the same: "A `sqlcmd` failure is logged and the request is left unanswered, so the client falls back to FR-02's skip path."
- **Actual:** The request **is** answered. The comment at `:318-319` asserts the opposite of what the code achieves — it claims answering "no faction" makes the client "skip the step entirely", when `HasFaction = 0` is precisely the value that opens the panel. Proven by `test_a_database_failure_answers_none_instead_of_nothing` (`tools/DevServer/test_dev_server.py:203-207`), which asserts the frame `(0, 0)` is sent.
- **Required Action:** In the `except` branch of `dev_server.py:322-324`, log and `return` without calling `self.send`, so the client takes EC-11's skip path. Correct the comment at `:318-319`, and change that test to assert **no** frame is sent (`self.assertEqual(self.sock.sent, b"")`).
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: the `except` branch now logs "leaving it unanswered" and `return`s without sending, so the client reads silence as "faction unknown" and takes EC-11's skip path to the roster (`tools/DevServer/dev_server.py:317-330`). The comment was rewritten to say what the code does. Test: `tools/DevServer/test_dev_server.py` → `test_a_database_failure_is_answered_with_nothing_at_all` (failed first on the old code with the frame `06 00 0e 03 00 00` — opcode 782, body `00 00` — and passes now).

#### Finding #3

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:640`; `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab:339`; `Assets/Scenes/CharacterSelect.unity` (the `information` override)
- **Specification Reference:** §6 FR-06; §10 AC-20 and AC-08; §4 Included ("The account's faction on the roster's information panel"); §2 Main Goal 5; §5 Flow 2 step 2 and Flow 3 step 3
- **Problem:** The roster never shows the account's faction. Enter a realm as any account with a faction — `normal1`, or `admin1` whose faction is derived — and no "Faction: ..." text appears anywhere on the roster, in any state.
- **Expected Behavior:** FR-06: "The roster's information panel names the account's faction", rendering "Faction: Union of Fury" / "Faction: Alliance of Light", and "Faction: —" when none is known. AC-20 requires the text to read "Faction: Alliance of Light"; AC-08 requires "Faction: Union of Fury" after a change.
- **Actual Behavior:** Only the **model** half is implemented. `CharacterSelectScreen.cs:372-378` sets `_profiles[i].Faction` from `GameClient.AccountFaction` — correct and tested. The **render** half, `CharacterInformationView.cs:107`, is never reached: the single call site is `CharacterSelectScreen.cs:640`, `if (characterSelection.Information != null) characterSelection.Information.Bind(profile);`, and `CharacterSelectionView.information` is `{fileID: 0}` in `CharacterSelectionUI.prefab:339` **and** overridden to `{fileID: 0}` again in `CharacterSelect.unity`. Searching every prefab and scene for `CharacterInformationView`'s own script guid `9ee6872ebecf041efa460500d40bb944` returns **nothing** — on this branch and on `origin/main`. The component exists only as a script.
- **Impact:** A player can never see which faction their account is on, which is one of the spec's five Main Goals and an explicit §4 Included item. Nothing crashes: the null guard means the omission is silent.
- **Why two reviews missed it:** v1 graded AC-20 and AC-08 **MET** on `CharacterSelectFactionTests` — but `AC20_TheRoster_CarriesTheAccountsFaction:370` asserts `_screen.SelectedProfile.Faction`, and `AC08_ChangingToFury...:220` the same. Both assert the **model**; both ACs are worded about **rendered text**. The suite is green and the requirement is unmet at the same time. FR-06's own wording helped it through: its second sentence, "The existing label renders ... (`CharacterInformationView.cs:106`)", reads as a statement of fact about working code, when that label has never been on screen.
- **Required Action:** Place a `CharacterInformationView` in the roster and assign it. Concretely: add the information panel to `CharacterSelectionUI.prefab` with a `TMP_Text` bound to its `faction` field, set `CharacterSelectionView.information` to that component, and delete the `propertyPath: information` override in `CharacterSelect.unity` so the instance inherits it — the same shape as the `backButton` fix in Finding #1. Then change `AC20_TheRoster_CarriesTheAccountsFaction` to assert the rendered `Information.Faction.text`, not `SelectedProfile.Faction`, or the gap can reopen unnoticed. **If the owner decides the roster should not carry an information panel at all, that is a requirement change (Case 2) for `/webkit-specify`, not this fix** — §4, §2, FR-06, AC-08, AC-20, Flow 2 and Flow 3 would all need amending together.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: **the requirement was moved off the panel the owner deleted, not dropped.** `CharacterSelectionView` gained a `factionLabel` (`CharacterSelectionView.cs:29`, accessor `:49`, `ShowFaction` `:56-59`), placed in `CharacterSelectionUI.prefab` as a 600 × 44 TMP at (0, 200) — clear of the Logo above (bottom 287) and the dais below (top 127) — and wired there, with **no scene override**, so `CharacterSelect.unity` inherits it. `CharacterSelectScreen.ShowCharacters` computes the faction **before** the empty/populated branch (`:331-336`), because an account with no characters still has a faction to show. No `CharacterInformationView` is revived, so T00017 D-14 and `EveryInspectorReference_IsWired` stay intact — which is what the v2.1 attempt proved was required. Spec §8's component for FR-06 changed accordingly (Minor, §16); §2 Goal 5, §4 Included, FR-06, AC-08, AC-20 and both Flow rows keep their wording, because the visible outcome they ask for is unchanged. Test: `Assets/Tests/PlayMode/Network/CharacterSelectFactionTests.cs` → `AC20_TheRoster_CarriesTheAccountsFaction:374`, `AC08_ChangingToFury_LandsAndTheRosterNamesIt:221` and `Task09_AFirstChoice_LandsOnTheEmptyAccountRoster:391` now assert the **rendered** `FactionLabel.text` (all three failed before, on a label that did not exist; **21/21** pass now). EditMode **489/489**.

  *The gap that let this through two reviews is closed:* `AC20_TheRoster_CarriesTheAccountsFaction` asserted `SelectedProfile.Faction` — the model — while AC-20 is worded about rendered text, so the suite could be green with the requirement unmet. It now asserts `FactionLabel.text`, and the AC and its test are worded about the same thing.

### IMPROVEMENT

#### Improvement #1

- **Area:** `Assets/Scripts/UI/SafeAreaAdapter.cs:9`
- **Current Situation:** The branch adds `[ExecuteAlways]` to `SafeAreaAdapter`, together with a public `SafeAreaChanged` event (`:25`), `OnRectTransformDimensionsChange` (`:37-43`) and anchor dirty-checking (`:87-110`). The component sits on `Assets/Prefabs/UI/Common/ScreenCanvas.prefab` — every screen — and on `Assets/Prefabs/UI/HUDCanvas.prefab`.
- **Suggestion:** Confirm `[ExecuteAlways]` is needed in the Editor for every canvas, or narrow it (an `#if UNITY_EDITOR`-guarded hook, or moving the edit-time fit to the faction panel's own component).
- **Reason:** The event and the dirty-check are what `FactionSelectionView.FitBackdropToScreen` subscribes to (`FactionSelectionView.cs:165-180`), so AC-30 needs them; `[ExecuteAlways]` is the one part whose blast radius is every screen plus the HUD, and it now re-anchors them at edit time. Nothing observed is broken — both suites are green — so this is a question, not a defect.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Give the **populated** roster a way back to server selection too.
- **Reason Not Included:** `CharacterSelectScreen.cs:408` already says "Leaving the roster is not in the concept, but the screen still needs a way back", and wires `selection.BackButton` — which has never been assigned. That is T00017's layout, not T00018's. Finding #1 covers only the empty roster, where this branch removed a working exit.
- **Future Consideration:** Fold into T00017's follow-up, or into T00007 when Create makes the empty roster actionable.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS |
| Authorization | PASS |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | PASS |

**Issues (v3): one, and it is Finding #4, not the faction exchange.** `NetworkConfig.cs:79` has had its release-build refusal deleted in the working tree, so `IsPermittedUnderNonConfidentialCipher` now returns true for any RFC 1918 host in a release build; `HostOverrideTests` is red on it. `LoginScreen.cs:139` exposes the host-override UI in release builds, untested. `dev_server.py` binds `0.0.0.0`, putting a process that runs SQL against live `PS_GameData` on every interface. None is committed; none is T00018's code.

**The faction exchange itself is clean.** Both requests ride the authenticated connection and carry no account or server id, so no other account's faction is addressable (§13 IDOR). The faction byte is bounds-checked before send (`GameClient.cs:184`) and on read (`PacketSerializer` rejects `Faction > 1` when `HasFaction = 1`, AC-14). `dev_server.py` passes only `int()`-cast values into both procedures (`:206`, `:220-222`) — no packet bytes are interpolated. Nothing is written to `PlayerPrefs` or any file (NFR-01). The one database write is the sanctioned one and goes through the server's own stored procedure.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | PASS |
| API Performance | PASS |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** No performance concerns found. Exactly one `AccountFactionRequest` per server entry (SC-03, AC-01 / AC-02). `account_faction` costs one procedure call, and a second only when the account has no row (the characters query, already used by the list handler). No panel script declares `Update`, `LateUpdate`, `FixedUpdate` or `OnGUI` (AC-22, D-16). The panel hides the roster and its dais preview, so the preview camera stops (`ShowFactionSelection`, `CharacterSelectScreen.cs:443-445`). The `Bleed` sprite is deliberately 688 × 387 behind a heavy blur (D-20).

---

## 6. Testing Review

### Existing Tests

- **Status:** passing, all three suites, no failure of any kind:
  - `tools/run-tests.ps1 -Platform EditMode` → **484 passed, 0 failed, 0 skipped, of 484** (09:14)
  - `tools/run-tests.ps1 -Platform PlayMode` → **155 passed, 0 failed, 0 skipped, of 155** (04:08)
  - `python -m unittest discover -s tools/DevServer -p 'test_*.py'` → **25 passed**

  This clears **SC-05** outright: the pre-existing `ScreenPrefabTests` dais failures the plan's §1 list allowed for are gone (the owner rebuilt the dais on 2026-11-07), so there is no exception left to carry.

  **After fix pass v1.1** the same three suites were re-run in full and are unchanged: EditMode **484/484**, PlayMode **155/155**, dev server **25/25** — now including the two regression tests the fixes added.

  **Scoped run v2** re-ran the whole test command, as a scoped run must: EditMode **489/489**, PlayMode **158/158**, both green. That is itself part of Finding #3's evidence — the suite is green while AC-20 is not met, because the tests assert the model and the AC is worded about rendered text.

  **Full run v3 — the suites are red, and not because of this feature:**

  | Suite | Result | Reading |
  | --- | --- | --- |
  | EditMode (full, 20:10–20:25) | **489 / 489** | Green, on the tree **before** the 20:56 scaffolding landed |
  | `HostOverrideTests` (re-run, 21:20) | **8 / 9** | `PrivateRanges_ArePermitted_OnlyInADevelopmentBuild` red — Finding #4 (1) |
  | `CharacterSelectFactionTests` | **21 / 21** | Finding #3's evidence, on the current tree |
  | `python -m unittest test_dev_server` | **24 / 26** | Both failures are the taken-port guard — Finding #4 (4) |
  | PlayMode (full, 30800 held) | 154 passed, 1 failed, **3 skipped** | The skips were `DemoServerFactionWalkTests`, ignored **by design** while a live server held 30800. The failure was `InputAllocationTests`, **flaky** |
  | **PlayMode (full, 30800 free)** | **158 / 158, 0 failed, 0 skipped** | The owner stopped `ShaiyaDevServer.exe`, so all three walk cases ran and **passed**. All four `InputAllocationTests` passed this time, consistent with the measured flake rate |

  **`InputAllocationTests` is nondeterministic, not a regression.** It failed five times on 2026-11-08 at a different control and frame each time (`Slot_7` f97, `Potion_5` f226, `AutoButton` f8, joystick fade f52, `Potion_7` f112). Three consecutive filtered runs of that fixture on one unchanged tree gave **pass, pass, fail**. The fixture asserts `AllocatingGCMemory()` on roughly 1,200 single-delegate calls per run, so one stray main-thread allocation anywhere fails it. It belongs to R00001 / T00017 AC-15 and AC-17, and nothing on this branch touches the input, joystick or HUD path. Hand-off: `/webkit-investigate`.

  **That flake also weakens one conclusion this ticket drew.** Code-review #2 asked for `[ExecuteAlways]` to come off `SafeAreaAdapter`; it was kept because removing it failed `InputAllocationTests` **twice** and passed **4/4** once restored, and `SafeAreaAdapter.cs:9-13` records that as the reason. At roughly one failure in three, two failures and four passes are what chance alone produces. The attribute is kept — it is the status quo and nothing observed is broken — but the causal claim behind it is not established.
- **Implemented:** YES
- **Coverage:** FR-01 – FR-08 are each covered by at least one automated fixture (`FactionPacketTests`, `OpcodeTableTests`, `FactionSelectionLayoutTests`, `ScreenPrefabTests`, `GameClientFactionTests`, `CharacterSelectFactionTests`, `ScreenTouchTargetTests`). FR-09 is covered by `test_dev_server.py` (`FactionLookup`, `FactionChange`) **except EC-13**, whose test asserts the wrong behaviour (Finding #2). FR-08's `EmbeddedDemoServer` half has no harness by design (plan §1), leaving AC-21 manual.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| AC-27 / MT-04: an account with no `UserMaxGrow` row enters the realm | `HasFaction = 0`; the faction panel, not the roster | The owner walked this between 2026-11-08 morning and this run: `UserMaxGrow` was empty at 08:0x and now holds rows for `normal1` and `normal2`, which only the panel's Confirm can create | PASS (accounts with no characters) |
| AC-27, account **with** characters and no row | `HasFaction = 0` → the panel | `admin1` (6 characters, no row) is answered `HasFaction = 1, Faction = 0` — derived from `Chars.Family`. Deviates from AC-27 as written; the spec text is the error (§7 Case 1, correction 3) | PARTIAL |
| AC-28 / MT-04: the row after choosing | one row, `Country = 1`, `MaxGrow = 3`; re-entry goes straight to the roster and names the faction | `SELECT … FROM UserMaxGrow` → `RowID 2, ServerID 1, UserUID 6 (normal1), Country 1, MaxGrow 3, Del 0` and the same for `normal2`. `stored_faction(6)` → `1`, `account_faction(6)` → `1`, so re-entry answers `HasFaction = 1` and skips the panel | PARTIAL — every clause met except "names **Union of Fury**", which is A-02 |
| A-02: does `Country = 1` mean the side that was tapped? | `Country 1` ⇔ Union of Fury | Both rows hold `Country = 1`. Which half was tapped is not recorded anywhere this run can read | Not run — needs one answer from the owner (see §8) |
| AC-29 / MT-05: a change refused for an account with a row **and** a character | result `2`; `Country` unchanged; no second row | The refusal and the no-write half are proven: `admin1` (6 characters) was driven through login → auth → lookup → `SelectFactionRequest(1)` and answered `SelectFactionResponse result=2 (HasCharacters)`, with `UserMaxGrow` unchanged. The exact Given is still unreproduced — `normal1`/`normal2` have rows but no characters, `admin1` has characters but no row | PARTIAL |
| **AC-20 / FR-06: does the roster show "Faction: ..." at all?** | The roster names the account's faction | **Yes, in both roster states.** `CharacterSelectionView.factionLabel` is wired in `CharacterSelectionUI.prefab:345` with no scene override, and `CharacterSelectScreen.cs:336` calls `ShowFaction` before the empty/populated branch. Asserted as rendered text by three tests, 21/21 | **✅ PASS** *(fixed: Finding #3)* |
| AC-21 / MT-01 / MT-02: Editor demo server, `normal1`, `admin1`, `normal2` | `normal1` panel → empty roster with Change Faction live; `admin1` roster with 3 characters naming Alliance of Light; `normal2` changes faction and re-entry skips the panel | **Walked for the first time**, port 30800 free: all three `DemoServerFactionWalkTests` **Passed** (0.39s / 0.37s / 0.52s), in a **158/158, 0 skipped** PlayMode run. Every behavioural clause holds — panel shown/not shown, roster slot counts, Change Faction interactable both ways, re-entry skipping. **But the "Faction: Alliance of Light" clause is asserted against the model, not the label** (Finding #5) | **PARTIAL** — behaviour MET, the rendered-text clause unverified |
| MT-02: change faction from the roster as `normal2` | The roster names Alliance of Light; re-entry skips the panel | Not run | Not run — manual only |
| MT-03: notched Android device | Nothing clipped; comfortable targets | Not run — needs a device build | Not run — manual only |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Reason:** Two separate cases.

**Case 1 — specification errors (four), corrected in place here.** Each is the spec contradicting itself or an established rule; none changes a requirement.

1. **FR-04's `Unreachable` bullet and NFR-05's parenthetical** say the panel is left for the server list. EC-04a, AC-13 and D-11 (all v1.1) say the panel stays open and unlocks. v1.1 changed the behaviour and these two sentences were missed. The code follows EC-04a / AC-13 (`CharacterSelectScreen.cs:493-497`).
2. **§8 Layout, the `ConfirmButton` row** still reads "Centred on the art's painted plate … covers rather than aligns (Q-04)". D-22 and AC-32 record that the delivered backdrop paints **no** Confirm plate, and Q-04 is closed. The row contradicts them.
3. **FR-09's lookup rule and AC-27's Given** say a missing `UserMaxGrow` row means "never chosen", full stop. D-19 in the same spec requires the dev server to **refuse** a change for an account that has characters. An account with characters and no row therefore has to be sent to a panel whose Confirm the spec itself forbids succeeding — impossible to satisfy. The rule the game already has is that characters settle the faction (`Chars.Family`: 0 Human / 1 Elf are Light, 2 Vail / 3 Deatheater are Fury, as `PacketSerializer.cs:42` states).
4. **§8's component table and plan §3** omit `SafeAreaAdapter`, although AC-30's `FitBackdropToScreen` subscribes to the `SafeAreaChanged` event added to it. `grep -c SafeAreaAdapter spec.md plan.md` → `0, 0`: the spec cannot explain its own AC-30.

**Case 2 — approved requirement changes (two), NOT applied here.** Both are owner decisions taken on 2026-11-08, after spec v1.2 was written; recording them is `/webkit-specify`'s.

1. **The faction panel's Back button.** §8's layout row says `126 × 126`. The build is a `300 × 126` hit area carrying the painted `TA_2D_Btn_Bronze_Pressed` plate with `preserveAspect`, so the plate draws 300 × 89 inside it (`FactionSelectionUI.prefab:40, 70-72`). AC-18 and NFR-06 ("at least 126 × 126") are still met, so this is drift in §8 only.
2. **T00017's empty-roster popup, retired.** `ShowEmptyRoster()`, the `emptyRosterPopup` field and `NoCharactersMessage` are gone; the empty roster's status line is now `"<realm> — create a character"` (`CharacterSelectScreen.cs:33, 351`). The popup belongs to T00017 D-20, so its spec change is T00017's, and Finding #1 must be settled first.

**Changed Sections:**

- §6 FR-04 — the `Unreachable` bullet contradicts EC-04a / AC-13 (Case 1.1)
- §7 NFR-05 — same contradiction in its target column (Case 1.1)
- §8 Technical Design, Layout — the `ConfirmButton` row contradicts D-22 / AC-32 (Case 1.2)
- §6 FR-09 and §10 AC-27 — "no row = never chosen" contradicts D-19 (Case 1.3)
- §8 Technical Design, components — `SafeAreaAdapter` missing although AC-30 depends on it (Case 1.4)
- §15 Technical Decisions — D-23 added, recording the characters-settle-the-faction rule behind Case 1.3
- §16 Change Log — one Minor row under the current version 1.2

**Applied:** Case 1 — Yes: spec §16 Minor row 2026-11-08 (version stays 1.2); plan revision 6 → 7. Case 2 — No: a requirement change needs the owner's spec run, `/webkit-specify T00018`.

---

### Full run v3 (2026-11-08) — NO SPEC CHANGE REQUIRED

**Reason:** Finding #4 is unauthorised code, not a specification problem. The spec is right and the tree disagrees with it: SC-05 asks for green suites, §4 excepts `dev_server.py` only for FR-09's single write, and R00001 §13 already states the guard that was deleted. **Case 1 was considered and rejected** — nothing in the spec contradicts itself or the business, so there is nothing to correct. **Case 2 does not apply** — no stakeholder has asked for LAN device testing as a requirement; if that becomes one, it is its own ticket for a build-mode-gated host setting, never a deleted guard. The remaining Minor corrections of v1 and v2.2 are already applied.

**Applied:** Not applicable — no spec change.

---

### Fix pass v2.2 (2026-11-08) — SPEC UPDATE REQUIRED (Case 2, answered by the owner and applied)

**Reason:** **v2.1's Case 2 question was put to the owner, and the owner answered it.** v2.1 was right that code alone could not close Finding #3: T00018 named a component T00017 D-14 had the owner delete. But the disagreement was only over **which component renders the faction**, never over **whether the roster shows it** — §2 Goal 5, §4 Included, FR-06, AC-08, AC-20, Flow 2 step 2 and Flow 3 step 3 all ask for one visible outcome, and that outcome is deliverable on the owner's own layout. The owner chose to keep the requirement and move it to a label that exists. Because **no requirement changed**, the spec edit is **Minor**: Specification Version stays **1.2**, with no `/webkit-specify` run.

**Changed Sections** (all applied; spec §16 row 2026-11-08):

- §2 Main Goals 5, §4 Included — the faction sits on the roster's **own label**, no panel named
- §6 FR-06 — Expected Behavior rewritten around `CharacterSelectionView.factionLabel` / `ShowFaction`, stating explicitly that it is **not** `CharacterInformationView` and why
- §5 Flow 2 step 2, Flow 3 step 3 — "its faction label names the faction", in place of the information panel
- §10 AC-08, AC-20 — both now demand `CharacterSelectionView.FactionLabel.text`, and **AC-20 demands the rendered text**, not `CharacterProfile.Faction`
- §15 **D-26** added, with the rejected alternatives; §14 Review findings; §16 Change Log

**Rejected alternatives** (D-26): reviving `CharacterInformationView` — built in v2.1, then failed `EveryInspectorReference_IsWired` with 21 unwired fields, because wiring them means building T00017's unbuilt stats panel; and placing the label in `CharacterSidePanel.prefab` — D-11 pins that prefab to exact row heights and 23-unit gaps in owner-built art.

---

### Fix pass v2.1 (2026-11-08) — SPEC UPDATE REQUIRED (Case 2, answered in v2.2)

**Reason:** **Case 2 — an approved requirement change is needed.** v2 judged Finding #3 an implementation gap. Applying the fix disproved that: T00017 **D-14** records that the owner **deleted** `CharacterInformation` from the screen prefab, and `ScreenPrefabTests:105-113` encodes the decision. T00018's spec therefore asks, in six places, for a panel the owner removed — so the two specs disagree, and only the owner can settle which wins.

**Changed Sections** (for `/webkit-specify`, **not** applied here):

- §2 Main Goals, item 5 — "Show the account's faction on the roster's information panel"
- §4 Scope, Included — "The account's faction on the roster's information panel"
- §6 FR-06 — its Description and its premise sentence about `CharacterInformationView.cs:106`
- §10 AC-08 and AC-20 — both worded as rendered `CharacterInformationView` text
- §5 Flow 2 step 2 and Flow 3 step 3 — both end "the information panel names the faction"

**Applied:** No — a requirement change needs the owner: `/webkit-specify T00018`. The options are to render the faction somewhere the owner's layout actually has (the side panel beside name and title, or the status line), or to drop the requirement and retire AC-20 with AC-08's faction clause.

---

### Scoped run v2 (2026-11-08) — NO SPEC CHANGE REQUIRED

**Reason:** Finding #3 is an implementation gap, not a specification error. **Case 1 was considered and rejected:** the requirement is coherent and implementable, and §2 Main Goal 5, §4 Included, FR-06, AC-08, AC-20, Flow 2 step 2 and Flow 3 step 3 all ask for the same visible outcome — they agree with one another, so there is nothing self-contradictory to correct. The one inaccuracy is FR-06's second sentence, "The existing label renders ... (`CharacterInformationView.cs:106`)", which describes a label that has never been placed in a scene; rewriting it would not change what the spec requires, and a normal implementation gap never edits the spec. **If the owner instead decides the roster should carry no information panel, that is Case 2**, and `/webkit-specify` must amend §2, §4, FR-06, AC-08, AC-20 and both Flow rows together.

---

## 8. Final Recommendation

### READY FOR MERGE

**Nothing required is open.** Findings #1–#5 are all closed, each by its own scenario rather than by its Resolution line. **SC-05 is met**: EditMode **489/489**, `test_dev_server` **26/26**, PlayMode **157/158 with 0 skipped** — the single failure being the pre-existing `InputAllocationTests` flake that belongs to R00001 / T00017 and is unrelated to anything on this branch.

**Two things to carry forward, neither blocking:**

- The `InputAllocationTests` flake — `/webkit-investigate`. It also weakens the evidence that kept `[ExecuteAlways]` on `SafeAreaAdapter` (§6).
- **A-02** is still unconfirmed: whether `UserMaxGrow.Country = 1` means Union of Fury or Alliance of Light. The owner recorded it as deliberately unchanged; if it proves inverted, it is one line at `PacketSerializer.cs:13`.

**The faction feature is done.** Findings #1, #2 and #3 are closed and were re-tested in this run rather than taken on their Resolution lines: the empty roster's Back is wired in the prefab with no scene override (`CharacterSelectionUI.prefab:344`), the dev server leaves a failed lookup unanswered (`dev_server.py:334-337`), and the roster names the faction in both states (`:345`, `CharacterSelectScreen.cs:336`, 21/21). **30 of 30 active ACs are met except AC-21**, which is now automated and only needs a run with port 30800 free.

Once Finding #4 is out of the tree and AC-21 has walked once, this ticket is ready for merge. Nothing in it needs more design work.

**Known noise in the PlayMode suite — not a T00018 defect.** `InputAllocationTests` fails intermittently at a random control and frame (observed five times on 2026-11-08: `Slot_7` f97, `Potion_5` f226, `AutoButton` f8, joystick fade f52, `Potion_7` f112). Three consecutive filtered runs of that fixture on one unchanged tree gave **pass, pass, fail**, which settles it as nondeterministic rather than a regression. The fixture measures `AllocatingGCMemory()` on roughly 1,200 single-delegate calls per run, so one stray main-thread allocation anywhere fails it. It belongs to R00001 / T00017 AC-15 and AC-17; nothing in this branch touches the input, joystick or HUD path. **Hand-off: `/webkit-investigate`.**

**That investigation should also re-test one conclusion this ticket drew from the same fixture.** Code-review #2 proposed removing `[ExecuteAlways]` from `SafeAreaAdapter`; it was kept because removing it failed `InputAllocationTests` AC-17 **twice** and passed **4/4** once restored, and a comment in `SafeAreaAdapter.cs:9` records that as the reason. At a flake rate of roughly one run in three, two failures and four passes are what chance alone produces, so that evidence no longer establishes the causal link it was read as. The attribute is kept for now — it is the status quo and nothing observed is broken — but the justification is weaker than it reads.

**`DemoServerFactionWalkTests` (MT-01 / MT-02) skipped, by design**, not failed: `ShaiyaDevServer.exe` was listening on 30800, and the fixture treats a live server as a valid reason to ignore. Close it and re-run to walk them.

**Also before merge, one question only the owner can answer (A-02):** both `UserMaxGrow` rows hold `Country = 1`. If the half tapped during that walk was **Union of Fury**, A-02 is confirmed and TASK-20 closes. If it was **Alliance of Light**, `AccountFaction`'s two values swap in `PacketSerializer.cs:13` — a data-only Minor change.

**Not blocking merge, but still open:** AC-21 is now automated as `DemoServerFactionWalkTests` (MT-01 / MT-02 against `EmbeddedDemoServer`) and needs one run with port 30800 free; MT-03 still needs a notched device build. These keep TASK-05 and TASK-11 unticked.

<!-- Run history -->
- v1 — 2026-11-08 — initial — ❌ FAILED
- v1.1 — 2026-11-08 — fix pass by /webkit-fix: Findings #1–#2 fixed, not re-reviewed — ✅ PASS (4 AC pending manual check)
- v2 — 2026-11-08 — scoped: FR-06, AC-08, AC-20; the roster never renders the faction, Finding #3 opened — ⚠ PASS WITH FIXES (scoped: FR-06, AC-08, AC-20)
- v2.1 — 2026-11-08 — fix pass by /webkit-fix: Finding #3 attempted, proven to contradict T00017 D-14, reverted; re-routed to Case 2 — ⚠ PASS WITH FIXES (scoped: FR-06, AC-08, AC-20) (after fix pass v2.1)
- v2.2 — 2026-11-08 — fix pass by /webkit-fix: Finding #3 fixed on `CharacterSelectionView.factionLabel`; v2.1's Case 2 withdrawn as Case 1 and applied — ✅ PASS (scoped: FR-06, AC-08, AC-20) (after fix pass v2.2)
- v3.1 — 2026-11-08 — fix pass by /webkit-fix: Findings #4 and #5 fixed; EditMode 489/489, dev server 26/26, walk 3/3 on the rendered label — ✅ PASS (after fix pass v3.1)
- v3 — 2026-11-08 — **full run**: AC-21 walked for the first time (PlayMode **158/158, 0 skipped**); 29/30 active ACs met; **Finding #4** (uncommitted scaffolding, half discharged — the branch is clean) and **Finding #5** (AC-21 asserts the model, not the label) opened — ❌ FAILED (working tree; branch merge-safe)
