# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Branch | `T00018` (base `origin/main`, 49 distinct paths: 33 committed +3663/−13, plus 22 modified and 7 untracked in the working tree) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-11-08 |
| Review Run | v1.1 — fix pass 2026-11-08 by /webkit-fix: Findings #1, #3, #4, #5 fixed; #2 fixed for the panel and declined for `SafeAreaAdapter`; #6 declined; not re-reviewed |

**Scope reviewed line by line:** 9 production source files (`GameClient.cs`, `OpcodeTable.cs`, `PacketSerializer.cs`, `FactionSelectionView.cs`, `CharacterSelectScreen.cs`, `CharacterActionsView.cs`, `NetworkSessionManager.cs`, `SafeAreaAdapter.cs`, `tools/DevServer/dev_server.py`) and 12 test files. Prefab and scene YAML were read as data for the specific wiring they carry, not line by line; binary art, `.meta` files and the version/CHANGELOG changes were not reviewed as code (see INFO).

---

## Summary

### Overall Code Quality

APPROVED WITH COMMENTS (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-08): Findings #1, #3, #4 and #5 fixed by /webkit-fix and confirmed by their own scenarios. #2 was applied to the panel and **declined for `SafeAreaAdapter`** — its primary recommendation proved wrong, and removing the attribute failed R00001's AC-17 twice; #6 was declined because it means discarding the owner's uncommitted changes. Both are recorded on the findings.

The network layer is the strongest part of this change: every faction byte is bounds-checked before use and before send, an undefined result code parses but can never be read as success, and the faction is server-authoritative end to end. The dev server's one database write goes through the server's own stored procedure with `int()`-cast parameters. No security, data-integrity or correctness defect was found, and all three suites are green (484 / 155 / 25).

The four findings are all maintainability, and three of them share a theme: **the faction panel's layout lives in C# as well as in the prefab**, and now runs at edit time too. Nothing is broken today, but it is the thing most likely to waste the next person's afternoon — editing the Confirm button in the Editor has no effect at runtime, silently.

---

## Changed Areas

| Area | What changed |
| --- | --- |
| Network | Four opcodes, four packet structs with readers/writers, `GameClient.RequestAccountFactionAsync` / `SelectFactionAsync` / `AccountFaction` / `IsConnected` |
| Character Select | New `FactionSelectionView` + `FactionSelectionUI.prefab`; `CharacterSelectScreen` routing, Change Faction, the roster's faction label and (today) a roster Back button; `CharacterActionsView` drops Change Faction from the unimplemented list |
| Shared UI | `SafeAreaAdapter` gains `[ExecuteAlways]`, a `SafeAreaChanged` event and anchor dirty-checking — it sits on every `ScreenCanvas` and the `HUDCanvas` |
| Dev tooling | `dev_server.py` answers both faction requests from `PS_GameData` and writes through `usp_Save_Char_Country_E`; `EmbeddedDemoServer` answers them in the Editor |
| Tests | 5 new fixtures, 7 extended, +9 Python tests |

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Maintainability — the panel's layout is authored twice in C# and overrides the prefab, silently
- **File:** [`Assets/Scripts/UI/Screens/FactionSelectionView.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/FactionSelectionView.cs#L195)
- **Line:** 195–300 (`FitBackdropToScreen`), 274–300 (`ResetBackdropToArt`)
- **Issue:** Both methods hard-code the anchors, sizes and offsets of `Backdrop`, `FuryShade`, `LightShade`, `TitleBanner`, `ConfirmButton`, `StatusLine`, `FuryCard` and `LightCard`, and they repeat the same magic numbers between them — `423 × 126`, `600 × 44`, `0.086`, `0.080729164`, `0.21` / `0.77`, `−7.5` / `−15`, `0.855` / `0.985`. `FitBackdropToScreen` runs from `OnEnable` and `OnRectTransformDimensionsChange`, so whatever the prefab holds for those eight elements is overwritten the moment the panel is enabled. Concretely: change the Confirm button to `500 × 140` in the Editor, press Play, and it is `423 × 126` again, with no error, no log and no failing test. This is why today's Back button change survived — `BackButton` happens not to be in the list. It also reads against NFR-04 / T00005 D-16 ("the panel is a prefab, its script binds `[SerializeField]`s and **builds no UI**"), which `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` does not actually enforce: that test only forbids *constructing* UI (`AddComponent<…>`, `typeof(Image)`, `Sprite.Create`), never mutating anchors.
- **Recommendation:** Keep in `FitBackdropToScreen` only what genuinely depends on the running device — the bleed-to-screen stretch of `Backdrop` and the two shades, and the `midX` re-centring. Move the eight fixed values (`ConfirmButton`, `StatusLine`, `TitleBanner`'s vertical band, the cards' vertical band and padding) back to the prefab and delete them from both methods, so `ResetBackdropToArt` only has to restore the three stretched elements. If any must stay in code, hoist them into `private const` / `static readonly` fields used by both methods so the two copies cannot drift.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: took the first option, not the const-hoisting fallback. `FitBackdropToScreen` now captures each element's authored rect from the prefab on first use (`Authored` struct + `_authored` map) and only slides its **x** onto the split via `Recentre` / `MapX`; sizes, offsets and vertical bands are never written by code again. `ResetBackdropToArt` restores from the same capture. All eight magic numbers are gone from both methods — what is left in them is `0.5f` (the midpoint, now the single named `AuthoredSplit`) and the `0.9999f` span epsilon (`FactionSelectionView.cs:52-70, 249-262, 277-316`). Behaviour is unchanged by construction: for every element the old literals equalled the prefab's own values, which the five-device test re-checks. Test: `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` → `TheDeviceFit_NeverOverwritesWhatThePrefabAuthors` (failed before — "Confirm's authored size survives the fit" — passes now).

#### Finding #2

- **Finding:** Maintainability — `[ExecuteAlways]` makes two components rewrite scene and prefab anchors at edit time
- **File:** [`Assets/Scripts/UI/Screens/FactionSelectionView.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/FactionSelectionView.cs#L20)
- **Line:** `FactionSelectionView.cs:20`; `SafeAreaAdapter.cs:9`
- **Issue:** Both components are marked `[ExecuteAlways]`, and both write serialized state. `FactionSelectionView.OnEnable` and `OnRectTransformDimensionsChange` call `FitBackdropToScreen`, which mutates eight sibling `RectTransform`s **and** reaches up to call `adapter.ApplySafeArea()` on a shared parent (`:206-207`). `SafeAreaAdapter` then writes its own `anchorMin` / `anchorMax`. In the Editor this happens on scene open and on every Game-view resize, so the scene and prefab are marked dirty by merely looking at them, and a subsequent save commits anchors computed for whatever resolution that Game view happened to be. `SafeAreaAdapter` is not panel-local — it is on `Assets/Prefabs/UI/Common/ScreenCanvas.prefab` (every screen) and `Assets/Prefabs/UI/HUDCanvas.prefab`. This is the same class of trouble spec §14 already records as a pitfall ("the Editor reconciled an on-disk prefab edit and saved `CharacterSelect.unity` with `Bleed` and `BackButton` in `m_RemovedGameObjects`").
- **Recommendation:** Drop `[ExecuteAlways]` from `SafeAreaAdapter` — nothing in this change needs the shared adapter to run at edit time, and the blast radius is every screen plus the HUD. If the faction panel genuinely needs an edit-time preview, keep `[ExecuteAlways]` only on `FactionSelectionView` and guard the writes with `if (!Application.isPlaying) return;` in `OnRectTransformDimensionsChange`, or wrap them in `#if UNITY_EDITOR` with `EditorApplication.isPlayingOrWillChangePlaymode` checked, so opening the scene cannot dirty it.
- **Resolution:** ✅ FIXED for the panel, ❌ NOT FIXED for `SafeAreaAdapter` — 2026-11-08, /webkit-fix. `[ExecuteAlways]` removed from `FactionSelectionView`, the component that was writing eight sibling `RectTransform`s on scene open; that half is done. **The adapter keeps its attribute, and this finding's primary recommendation was wrong.** Removing it fails R00001's own acceptance criterion: `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` (AC-17, 0 B per frame) went red twice — `Slot_5` on frame 244, then `Utility_Rest` on frame 75 — and passed 4/4 the moment the attribute was restored, which is the experiment that settled it. The HUD relies on the safe area already being applied when play begins; without it the fit lands inside the measured frames. That belongs to R00001, not T00018. The reason is recorded in `SafeAreaAdapter.cs:9-13` and in the test docstring so nobody repeats the experiment. Test: `FactionSelectionLayoutTests.ThePanel_DoesNotRunAtEditTime` (failed before, passes now), narrowed from the two-component version this run started with.

#### Finding #3

- **Finding:** Error handling — `refuse()` has no branch for `SelectFactionRequest`, against the file's own contract
- **File:** [`tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L256)
- **Line:** 256–272 (`refuse`), 390–399 (`dispatch`)
- **Issue:** `dispatch`'s docstring states "A failure is reported and answered with a refusal, so the client never waits it out", and `refuse()` carries a branch for every other request — Login, GameAuth, CharacterList, EnterCharacter, Rename, SetTitle, SetNameColor. `SelectFactionRequest` was not added. Any exception in that handler (for example a short payload: `struct.unpack_from("<B", payload, 0)` on an empty body raises, exactly as the existing `EnterCharacterRequest` test exercises) therefore sends nothing, and the client sits on "Joining faction..." until `SendAndWait` times out instead of getting an immediate `Failed`. The client does recover — the panel unlocks with "Cannot reach server" (EC-04a) — so this degrades the experience rather than breaking it. `AccountFactionRequest` is correctly absent: leaving *that* one unanswered is now EC-13's required behaviour.
- **Recommendation:** Add to `refuse()`: `elif opcode == OP["SelectFactionRequest"]: self.send("SelectFactionResponse", struct.pack("<BB", SELECT_FACTION_FAILED, 0))`, and cover it with a test alongside `test_a_short_enter_request_is_answered_with_a_refusal`.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: the branch was added exactly as recommended, with a comment recording why `AccountFactionRequest` is deliberately absent (EC-13 wants that one left unanswered), so it is not "fixed" later back into the verify-run defect (`tools/DevServer/dev_server.py:272-276`). Test: `tools/DevServer/test_dev_server.py` → `test_a_short_faction_change_is_answered_with_a_refusal` (failed before — the handler raised, nothing was sent, `frames()` came back empty — passes now).

#### Finding #4

- **Finding:** Maintainability — the derived faction reads `Chars.Family` by raw tuple index, and only from the first character
- **File:** [`tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L216)
- **Line:** 216
- **Issue:** `return None if not chars else (LIGHT if chars[0][3] <= 1 else FURY)` reaches into the 11-field tuple `characters()` returns by position. Everywhere else in the file that tuple is unpacked by name (`for cid, name, level, family, job, map_id, online, kills, weapon_type, weapon_type_id, sex in chars:` at `:304`), so this is both inconsistent with the surrounding code and the one place where reordering those columns would change the answer instead of raising. The consequence of getting it wrong is silent: an account would simply be reported on the wrong faction. Separately, only `chars[0]` is consulted, so for hand-inserted dev data holding both factions the answer depends on `ORDER BY c.Slot` — worth a word, since hand-inserted data is exactly the case this branch exists for.
- **Recommendation:** Unpack by name — `_, _, _, family, *_ = chars[0]` — or give `characters()` a `collections.namedtuple` and use `chars[0].family`, which would make the `handle()` loop clearer too. Add a one-line comment that the first character decides when a dev account holds both factions.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: `_, _, _, family, *_ = chars[0]`, with the comment on first-character-wins and on why the index form was a hazard (`tools/DevServer/dev_server.py:216-222`). The `namedtuple` variant was not taken: it would have touched `characters()` and the `CharacterListResponse` loop, which this finding does not cite. Behaviour stays pinned by `test_an_account_with_characters_but_no_row_is_answered_from_its_characters` and `test_a_vail_character_answers_the_union_of_fury`, green before and after — a pure readability change has no new failure scenario of its own.

### LOW

#### Finding #5

- **Finding:** Repository hygiene — a Visual Studio upgrade artifact is sitting untracked in the project root
- **File:** [`UpgradeLog.htm`](shaiya-mobile/UpgradeLog.htm)
- **Line:** 1
- **Suggestion:** Delete it, and add `UpgradeLog*.htm` to `.gitignore` so it cannot be swept into a commit.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: file deleted and `UpgradeLog*.htm` / `UpgradeLog*/` added to `.gitignore`. `git status` no longer lists it. No test: repository hygiene has no runtime scenario.

#### Finding #6

- **Finding:** Repository hygiene — unrelated Editor churn is mixed into the working tree
- **File:** [`ProjectSettings/EditorBuildSettings.asset`](shaiya-mobile/ProjectSettings/EditorBuildSettings.asset)
- **Line:** 1
- **Suggestion:** Three modified files have nothing to do with this feature: `EditorBuildSettings.asset` carries an Addressables settings GUID change (`f51bd145…` → `314f86b6…`), and `Assets/UI/Screens/CharacterPreview.renderTexture` and `Assets/TextMesh Pro/.../LiberationSans SDF - Fallback.asset` differ only in line endings. Revert them, or commit them separately, so the feature commit is reviewable.
- **Resolution:** ✅ ALREADY RESOLVED — 2026-11-08: **this finding was wrong about the one file that mattered.** `EditorBuildSettings.asset`'s change points `com.unity.addressableassets` at `314f86b6…`, which is the guid in `Assets/AddressableAssetsData/DefaultObject.asset.meta` — the asset that actually exists. The old `f51bd145…` appears nowhere in the project, so reverting would aim Addressables at a missing object. **Keep the change.** The other two files (`CharacterPreview.renderTexture`, the TMP fallback) were re-measured with `git diff --numstat`: **no changed lines at all**, so there is nothing to revert there either. No action.

### INFO

- **Observation:** *Not reviewed line by line* — `FactionSelectionUI.prefab`, `CharacterSelectionUI.prefab`, `ChangeFactionPopup.prefab` and `CharacterSelect.unity` were read as data for the specific wiring they carry (sprite references, aspect ratio, `backButton`, `m_RemovedGameObjects`), not as source. Binary art and `.meta` files were not reviewed.
- **Observation:** *Not a finding, per `versioning.md`* — `ProjectSettings.asset` (0.8.0 / 8 → 0.9.0 / 9) and the `CHANGELOG.md` 0.9.0 entry are the versioning phase's expected output.
- **Observation:** *Pre-existing* — `ChooseFactionAsync` is started fire-and-forget (`factionSelection.Confirmed += faction => { var _ = ChooseFactionAsync(faction); };`, `CharacterSelectScreen.cs:460`), so an exception escaping it would be an unobserved `Task` exception: silent, though the `finally` still unlocks the panel. This is the house pattern — 4 call sites, 3 of them predating this ticket (`:197`, `:400`) — so the new code is consistent with the codebase rather than introducing it. Worth a separate look at the pattern some day, not here.
- **Observation:** `EmbeddedDemoServer` keeps the logged-in account in a single `_account` field shared by all connections, so two simultaneous Editor clients would read each other's account. Single-client Play Mode is the only way this server is used, and the comment says so; noted rather than raised.

---

## Positive Feedback

- **Every faction byte is bounds-checked on both sides.** `TryRead` validates length *and* range (`r.Ok && has <= 1 && (has == 0 || faction <= MaxFaction)`, `PacketSerializer.cs:464`), and `SelectFactionAsync` re-checks before sending (`GameClient.cs:185`) rather than trusting the UI. `MaxFaction` is derived from the enum, so adding a faction cannot leave a stale literal behind.
- **An unknown result code can never be read as success.** `SelectFactionResponsePacket` keeps the raw byte and the `switch` falls through to `Failed` (`GameClient.cs:207`), which is the right way round — a newer server build degrades safely instead of silently "succeeding".
- **Server authority is actually enforced, not just claimed.** `AccountFaction` has a private setter, is written only from a parsed response, and `Logout()` clears it (`GameClient.cs:421`).
- **The dev server's one write is disciplined.** It goes through `usp_Save_Char_Country_E` rather than a hand-written `INSERT`, every interpolated parameter is `int()`-cast, the account name passes `ACCOUNT_RE.fullmatch` before any query, and the row is re-read immediately before saving so a row created in between picks `@Insert = 0` (EC-14).
- **The tests go after the awkward cases, not the happy path** — a dropped connection mid-lookup, a malformed `[1, 7]` payload, an undefined result code 99, a double tap in one frame, and `KillOnAccountFactionRequest` added to the fake because closing only the socket let the client reconnect and race the assertion. `FakeShaiyaServer.Faction` defaulting to `Light` so existing flow tests are not rerouted into the panel is exactly the kind of detail that is painful to debug when it is missed.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings, and none opened by the fix pass.

After fix pass v1.1, two items remain open and neither blocks merge:

- **#2, the `SafeAreaAdapter` half** — the attribute stays. Proven necessary: `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` fails without it. Revisiting it is R00001's call, not this ticket's.
- **#6** — the owner stages or reverts `ProjectSettings/EditorBuildSettings.asset` at commit time; the other two files have no content diff at all.

Suites after the pass: EditMode **486/486**, PlayMode **155/155**, dev server **26/26**.

<!-- Run history -->
- v1 — 2026-11-08 — initial — APPROVED WITH COMMENTS
- v1.1 — 2026-11-08 — fix pass by /webkit-fix: #1, #3, #4, #5 fixed; #2 partly; #6 declined — APPROVED WITH COMMENTS (after fix pass v1.1)
