# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (base `c8182c3` on `origin/main` → the working tree: 12 commits `84a4bdb`…`997e30f` plus the uncommitted 2026-11-06 work; 327 files changed excluding `.meta`, of which 84 are code, config or tests) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-11-06 |
| Review Run | v2.2 — fix pass 2026-11-06 by /webkit-fix: Finding #16 already resolved by the §14 exception; not re-reviewed. (v2.1: #11–#15 and #17–#22 fixed.) Originally v2 — full re-review of everything since v1. That covers the editor-first screens (D-16), the T00017 redesign and dais, the T00004 pipeline changes carried under spec §14's exception, FR-10/FR-11, the dev server and the 2026-11-06 sessions. The working tree is reviewed rather than `origin/T00005` alone, because it already reverts what fix pass v5.1 restored. Past ~40 files, the review went risk-first: see INFO "Not reviewed" |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v2.2)

### Summary

Fix pass v2.2 (2026-11-06): Finding #16 was found already resolved by /webkit-fix. Spec §14 now names `CathedralAtmosphereEffect` as the one exception to its prefab-only rule, and the code stays within that exception's limits. No finding of any severity remains open.

Fix pass v2.1 (2026-11-06): Findings #11–#15 and #17–#22 were fixed by /webkit-fix and confirmed by their own scenarios. Ten have tests that failed before and pass now; #17's guard test passes on today's equal values; #19 is a comment and needs no test. #16 stays open by the owner's decision, pending a `/webkit-specify` exception. Suites after: EditMode 410/410, PlayMode 119/119.

Mergeable: no CRITICAL or HIGH finding. The network and protocol changes are sound, and the earlier review's fixes still hold.

The most consequential problem is in the new edit popups (Finding #11). CANCEL stays live while a request is in flight, and reopening a popup resets its busy flag. A player who taps OK then CANCEL still gets the edit applied, and a late answer can close or overwrite the next popup they open.

Three more MEDIUM findings:

- **#12:** the screen's request lock does not cover the page bar.
- **#13:** most of the cathedral dust is drawn off-screen.
- **#14:** a failed scene load leaves an untouchable Login form.

---

## Changed Areas

- **Frontend:**
  - The Login and Character Select screens are rewritten as Editor-authored prefabs: `LoginScreen`, `CharacterSelectScreen`, `ServerConfigPopup`, `TextEntryPopup`, `NameColorPopup`, `ScreenTransition`, `PopupController`, `PlateButton`, `GlassBackdrop`.
  - The roster column, the 10-slot roster with 5 slots a page, and the side panel: `CharacterSelectionView`, `CharacterSlotView`, `CharacterSidePanelView`, `KillRankTable`, `MapNameTable`, `RosterFields`, `CharacterProfile`.
  - The dais: `CharacterDaisPreview`, `WeaponMount`, `WeaponModelTable`.
  - `CathedralAtmosphereEffect` and `FitHeightToParent`, plus 15 new prefabs.
- **Backend:**
  - `PacketSerializer`: the roster entry's FR-10 fields; four new packet types.
  - `GameClient`: `RenameCharacterAsync`, `SetTitleAsync`, `SetNameColorAsync`.
  - `OpcodeTable`, and `opcodes.json` with provisional values 775–780.
  - `NetworkSessionManager`'s Editor-only `EmbeddedDemoServer`.
- **Database:** none in the client. `tools/DevServer/dev_server.py` reads the local `shaiya-mssql` database read-only, and `dev_characters.sql` holds hand-run queries against it.
- **Other:**
  - The Editor asset pipeline: `CharacterPrefabBuilder`, `ShaiyaRaceSourceLoader`, `CharacterAnimationImporter`, and the new `ShaiyaSeed`, `WeaponArtBuilder` and `DaisBodyWiring`.
  - The format readers: `Shaiya3doReader` (new), `ShaiyaAniReader`, `TextureConverter`.
  - 30 test files.
  - `Packages/manifest.json` with three Editor packages, `ProjectSettings` (0.7.0), `CHANGELOG.md`, `.vscode/`.

**Earlier findings re-checked against the changed code:**

| Finding | Re-check | Result |
| --- | --- | --- |
| v1 #1 | `MainThreadDispatcher.cs` | Unchanged since the base; holds |
| v1 #2 | `SendAndWait` still refuses a second exchange (`GameClient.cs:203`) | Holds, but see the new #12 for the screen-side lock |
| v1 #3 | `PlatformSecureStorage.cs` | Unchanged; holds |
| v1 #4 | A rejected token at server select still ends the session (`CharacterSelectScreen.cs:214-220`) | Holds |
| v1 #5 | Both screens return early outside Play mode (`LoginScreen.cs:59,65`; `CharacterSelectScreen.cs:88`) | Holds |
| v1 #6 | All new UI text is `TMP_Text` / `TMP_InputField` | Holds |
| v1 #7 | `LoginClient.Validate` is unchanged; the new edit validators refuse non-ASCII (`CharacterSelectScreen.cs:526-545`) | Holds |
| v1 #8 | `ScreenUi.cs` was deleted along with its sprite cache | Moot |
| v1 #9, #10 | The `internal` seams remain (`LoginScreen.cs:208-222`); the Android prefs handle is unchanged | Holds |

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #11

- **Finding:** Bug prevention — an edit popup's CANCEL stays live during the request, and reopening resets the busy flag
- **File:** [`Assets/Scripts/UI/Screens/TextEntryPopup.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/TextEntryPopup.cs#L47) (also [`NameColorPopup.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/NameColorPopup.cs#L74))
- **Line:** 47, 60, 64, 102 (`NameColorPopup.cs`: 74, 101–118)
- **Issue:**
  - While a request is in flight, `ConfirmAsync` disables only OK and the input field (`SetInteractable`, `:102-106`; `NameColorPopup` only OK, `:105`). CANCEL stays wired to `Close` (`:60`).
  - `Open()` sets `_busy = false` unconditionally (`:47`; `NameColorPopup.cs:74`).
  - When the awaited answer arrives, `ConfirmAsync` calls `Close()` or `SetError()` on whatever the popup is showing by then (`:91-92`).
  - **(a)** Change Name → OK → CANCEL before the answer. The popup closes, but the request was already sent. On `Ok`, the screen's callback still runs `profile.Rename(name)` and `RebindSelected()` (`CharacterSelectScreen.cs:487-488`), so the name the player "cancelled" is applied.
  - **(b)** After cancelling, the player opens Title. `Open` clears `_busy`, so its OK can be pressed; `SendAndWait` refuses the second exchange, so it shows "Cannot reach server". The first request then completes: its `finally` re-enables OK on the Title session, and its `Close()` closes the Title popup and drops what was typed. On a refusal, its error appears in the wrong popup.
  - No test covers CANCEL during a request.
- **Recommendation:**
  - Include `CancelButton` in `TextEntryPopup.SetInteractable`, and disable `Popup.SecondaryButton` in `NameColorPopup.ConfirmAsync`.
  - In both `Open()` methods, return early while `_busy` is true instead of resetting it.
  - Add a PlayMode test beside `CharacterEditTests.ARefusedEdit_…` with `FakeShaiyaServer.AnswerEdits = false`: confirm, assert CANCEL is non-interactable, then let the answer arrive and assert the popup state.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `TextEntryPopup.SetInteractable` now locks CANCEL too (`TextEntryPopup.cs:108`). Both `Open()` methods return while a request is in flight instead of resetting `_busy` (`TextEntryPopup.cs:47`, `NameColorPopup.cs:74`). `NameColorPopup.ConfirmAsync` locks its CANCEL for the request (`:108`). Test: `Assets/Tests/PlayMode/Network/CharacterEditTests.cs` `AnEditInFlight_CannotBeCancelledOrReplaced` failed before ("CANCEL is locked while the rename is in flight — Expected: False, But was: True") and passes now.

#### Finding #12

- **Finding:** Bug prevention — the screen's request lock does not cover the page bar, and a page turn recreates enabled cards
- **File:** [`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs#L188)
- **Line:** 188–203, 364–371, 385–390, 446
- **Issue:**
  - `SetRowsInteractable(false)` locks only the buttons in `_rows`. `WirePageBar` wires Prev/Next through `Wire()`, which sets them interactable (`:470-475`) and never adds them to `_rows` (`:385-390`).
  - During "Entering world..." (`EnterAsync`, `:568-584`), a page turn runs `ShowRosterPage`. That re-instantiates the cards from `CharacterSlot.prefab` (`m_Interactable: 1`) and adds them to `_rows` already enabled (`:364-371`).
  - Clicking one runs `SelectCharacter`, which sets READY interactable without checking `_busy` (`:446`), and moves the highlight and the dais to the new character.
  - The world then loads with the character READY was first pressed for, while the roster shows a different one selected. The Change Name / Title / Name Color buttons are unlocked during the request too; an edit sent then is refused and shows "Cannot reach server".
  - This breaks the rule in spec §14 (code-review v1 #2): "the screen locks its buttons while one is in flight".
- **Recommendation:**
  - Have `SetRowsInteractable` also set `PrevPageButton`, `NextPageButton` and the three header buttons.
  - Have `ShowRosterPage` bind new cards with `interactable = !_busy`.
  - Guard `SelectCharacter` (and READY at `:446`) with `if (_busy) return;`.
  - Test: start `EnterAsync` against a server scripted not to answer, turn the page, and assert every card and READY stay non-interactable.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `SetRowsInteractable` also locks Prev/Next and the three header buttons, and on unlock restores the page bar's page bounds through `ShowPage` (`CharacterSelectScreen.cs:203-215`). New cards are created with `interactable = !_busy` (`:385`). `SelectCharacter` returns while `_busy` (`:449`), so READY and the selection stay put. Test: `CharacterEditTests.ARequestInFlight_LocksThePageBarCardsAndReady` failed before ("the page bar is locked while entering — Expected: False, But was: True") and passes now.

#### Finding #13

- **Finding:** Correctness — dust motes are positioned from the wrong origin, so most are off-screen
- **File:** [`Assets/Scripts/UI/CathedralAtmosphereEffect.cs`](shaiya-mobile/Assets/Scripts/UI/CathedralAtmosphereEffect.cs#L307)
- **Line:** 296, 307–308 (anchor set at 197)
- **Issue:**
  - Each mote is anchored at the layer's bottom-left (`rect.anchorMin = rect.anchorMax = Vector2.zero`, `:197`), so its `anchoredPosition` is measured from that corner.
  - `Step` then adds `area.xMin` / `area.yMin`, taken from `_self.rect` (`:296, 307-308`). The `CathedralAtmosphere` layer stretches with pivot (0.5, 0.5) (`CharacterSelect.unity:5929`), so those are −W/2 and −H/2.
  - Every mote is therefore drawn half a screen left and down. Only motes with x ≥ 0.5 and y ≥ 0.5 are visible, crowded into the lower-left quadrant. The "over the dais" motes (x 0.36–0.70) never appear over the dais.
  - `CathedralAtmosphereEffectTests` only asserts that a mote moves, so this passes the suite.
- **Recommendation:**
  - Change it to `rect.anchoredPosition = new Vector2(x * area.width, _moteY[i] * area.height);`.
  - Add a test that every mote's position lies inside `[0, W] × [0, H]` of the layer.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: a mote's position is measured from the layer's bottom-left, `new Vector2(x * area.width, _moteY[i] * area.height)` (`CathedralAtmosphereEffect.cs:308`). Test: `Assets/Tests/EditMode/UI/CathedralAtmosphereEffectTests.cs` `Step_KeepsEveryMoteInsideTheLayer` failed before ("Mote0 y at step 0 — Expected: in range (-32.4, 1112.4), But was: -114.35") and passes now.

#### Finding #14

- **Finding:** Error handling — a failed scene load leaves the outgoing screen visible but untouchable
- **File:** [`Assets/Scripts/UI/Screens/ScreenTransition.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/ScreenTransition.cs#L112)
- **Line:** 98–99, 112–118
- **Issue:**
  - Before loading, `Sequence` turns off the outgoing canvas's `interactable` and `blocksRaycasts` (`:98-99`). The `catch` around `loadScene()` puts back only `alpha` (`:115`).
  - **(a)** If the load throws, the Login form reappears but ignores every tap, and the player is stuck.
  - **(b)** The only caller (`LoginScreen.cs:95`) uses `SceneManager.LoadScene`. For a scene missing from the build list, that logs an error rather than throwing, so the `catch` never runs. The overlay fades out and destroys itself over a Login canvas at `alpha = 0` with input off: a blank, dead screen.
  - `CharacterSelect` is registered in `EditorBuildSettings` today, so this needs a broken build list or a throwing load to trigger. But the `catch` exists to handle exactly that, and it does not.
- **Recommendation:**
  - In the `catch`, restore `interactable = true` and `blocksRaycasts = true` along with `alpha`.
  - Before fading the overlay out, confirm the active scene changed (`SceneManager.GetActiveScene().name`). If it did not, restore the outgoing group the same way.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: a new `GiveBack` restores `alpha`, `interactable` and `blocksRaycasts` (`ScreenTransition.cs:168`). It runs in the `catch` (`:118`) and when the active scene did not change after the load frames (`:129-131`). Tests, in the new `Assets/Tests/PlayMode/UI/ScreenTransitionTests.cs`: `AThrowingLoad_GivesTheScreenBackItsInput` (failed before: "the screen takes input again — But was: False") and `ALoadThatChangesNoScene_GivesTheScreenBack` (failed before: "the screen is visible again — Expected: 1.0, But was: 0.0"). Both pass now.

### LOW

#### Finding #15

- **Finding:** Performance (unprofiled) — the animated atmosphere rebuilds the whole screen canvas every frame
- **File:** [`Assets/Scripts/UI/CathedralAtmosphereEffect.cs`](shaiya-mobile/Assets/Scripts/UI/CathedralAtmosphereEffect.cs#L283)
- **Line:** 283–334 (`Step`)
- **Suggestion:**
  - `Step` changes `uvRect`, colour or position on 3 fog layers, 18 motes and 2 dais layers every frame. Its graphics share the one Canvas from `ScreenCanvas.prefab`: `CharacterSelect.unity` contains no other `Canvas`, and the `CathedralAtmosphere` object has only its RectTransform and the effect.
  - So the roster's cards, TMP labels and buttons are re-batched every frame on an idle screen. `Step` itself allocates nothing.
  - Give the `CathedralAtmosphere` object its own nested `Canvas` (no `GraphicRaycaster`) in the scene, so only that layer re-batches.
  - Confirm with the Profiler's UI module on a device.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `CharacterSelect.unity`'s `CathedralAtmosphere` object now has its own nested `Canvas`: no `GraphicRaycaster`, `overrideSorting` off. It was added through Unity's API by a one-off batch step, which was deleted. Against a snapshot, the scene diff is that component alone (25 lines). Test: `ScreenPrefabTests.TheAtmosphere_RebatchesOnItsOwnCanvas` failed before ("Expected: not null, But was: null") and passes now.
  - **Knock-on, fixed:** `ScreenPrefabTests.TheScene_RunsThePrefabs_OnOneCanvasWithOneEventSystem` counted root canvases with `Canvas.isRootCanvas`, which reports true for an inactive, unregistered canvas, and the layer is authored inactive. It now detects a root structurally (no canvas above it). That is equally strict: it still counts an inactive root.
  - **Not done:** the per-frame cost was not profiled on a device.

#### Finding #16

- **Finding:** Architecture — the atmosphere builds 23 GameObjects at runtime, outside spec §14's prefab-only rule
- **File:** [`Assets/Scripts/UI/CathedralAtmosphereEffect.cs`](shaiya-mobile/Assets/Scripts/UI/CathedralAtmosphereEffect.cs#L220)
- **Line:** 220 (`NewLayer`, called from `Awake`)
- **Suggestion:**
  - Spec §14 UI architecture (D-16): "The only things instantiated at runtime are authored prefabs: a server row per server, a `CharacterSlot` per character, and `LoadingOverlay` per scene change… Nothing generates or re-bakes these prefabs from code."
  - The effect creates its fog, mote and dais layers with `new GameObject(...)` (`:220`) under a scene object authored with `m_Children: []`. It escapes `ScreenPrefabTests`' source scan only because it sits in `Assets/Scripts/UI/`, not `UI/Screens/`.
  - Author the layers as children in the scene or a prefab and bind them with `[SerializeField]`. If procedural layers stay, record that as an exception to the rule with `/webkit-specify`.
- **Resolution:** ✅ ALREADY RESOLVED — 2026-11-06 (fix pass v2.2). The rule this finding cited now names the effect as its one exception (`spec.md:661`, added by `/webkit-specify` on the owner's decision). The code stays inside the exception's limits:
  - It has no edit-mode or scene-writing hook: no `ExecuteAlways`, `EditorSceneManager`, `PrefabUtility`, `SetDirty` or `AssetDatabase` in `CathedralAtmosphereEffect.cs`.
  - It builds once: `Build()` returns early once `_built` is set (`:140`).
  - It animates on its own nested canvas (`CharacterSelect.unity`, component `1970699775`, from #15).
  - No code changed.

#### Finding #17

- **Finding:** Bug prevention — two settings must stay equal and nothing checks them
- **File:** [`Assets/Scripts/UI/Screens/CharacterSidePanelView.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSidePanelView.cs#L37)
- **Line:** 37 (`slotCount`), with `CharacterSelectionView.cs:32` (`slotsPerPage`)
- **Suggestion:**
  - The side panel clones `slotCount` empty plates (5, in `CharacterSidePanel.prefab`), while the roster places `slotsPerPage` cards per page (5, in `CharacterSelectionUI.prefab`). Nothing ties the two together.
  - If either changes, `ShowOccupied` silently leaves plates empty or drops cards.
  - Read one from the other (the panel takes `SlotsPerPage` from the selection view), or add an EditMode assertion that they match.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the report's assertion option. `ScreenPrefabTests.TheSidePanel_ShowsOnePlatePerRosterSlot` asserts `CharacterSidePanel.slotCount == CharacterSelectionView.slotsPerPage` in `CharacterSelectionUI.prefab`. It passes on the current prefabs, because both are 5 and the defect is latent, so it could not fail first. It fails on any future mismatch.

#### Finding #18

- **Finding:** Robustness — two parser paths take a length from the file without a bound
- **File:** [`Assets/Scripts/Formats/Shaiya3doReader.cs`](shaiya-mobile/Assets/Scripts/Formats/Shaiya3doReader.cs#L183)
- **Line:** 183–184 (`ShaiyaItmReader.ReadNames`); 256–258 and 271–273 (`ShaiyaItemTableReader.Need` / `Str`)
- **Suggestion:**
  - `ReadNames` passes an unchecked `ReadInt32()` to `ReadBytes`. A negative value throws `ArgumentOutOfRangeException`, which escapes the end-of-stream-only `catch` at `:160`; a huge value allocates up to 2 GB.
  - `Need` checks `at + bytes > data.Length`, which overflows for large values, and `Str` casts a `uint` length to `int` (negative from 2^31 up). Both throw the wrong exception rather than `ShaiyaParseException`.
  - These run on local game files in the Editor, so the impact is a confusing import error, not a security issue.
  - Bound the name length as the 3DO reader does at `:44`, write `if (bytes < 0 || bytes > data.Length - at)`, and reject `length > int.MaxValue` before the cast.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the ITM name length is bounded by `Shaiya3doReader.MaxNameBytes`, now `internal` so there is one limit (`Shaiya3doReader.cs:186`). `Need` is written so it cannot overflow (`:263`). `Str` rejects a length above `int.MaxValue` before the cast (`:277`). Test: new `Assets/Tests/EditMode/Art/ShaiyaReaderBoundsTests.cs`. Before the fix it failed for ITM length −5 and item-table lengths 0x80000000 and 0x7FFFFFFF, each with `ArgumentOutOfRangeException`; all pass now. The ITM 0x7FFFFFF0 case already ended as a parse error under Mono (no 2 GB allocation) and stays as a guard.

#### Finding #19

- **Finding:** Maintainability — wrong comment in the cipher port
- **File:** [`Assets/Editor/AssetPipeline/ShaiyaSeed.cs`](shaiya-mobile/Assets/Editor/AssetPipeline/ShaiyaSeed.cs#L119)
- **Line:** 119
- **Suggestion:** The comment says `Swap` "swaps the bytes within each 16-bit half". The expression reverses all four bytes: b3b2b1b0 → b0b1b2b3, so a big-endian read followed by `Swap` is a little-endian read. The code matches Parsec; correct the comment, which is the first thing a maintainer would trust in crypto code.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the comment now says `Swap` reverses all four bytes (`ShaiyaSeed.cs:119`). Test: none — a comment-only change (testing.md exemption).

#### Finding #20

- **Finding:** Security (dev tool) — the account allow-list accepts a trailing newline
- **File:** [`tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L46)
- **Line:** 46 (used at 70–72)
- **Suggestion:**
  - `re.compile(r"^[A-Za-z0-9_]{1,12}$")` with `.match` accepts `"admin\n"`, because Python's `$` also matches before a final newline. Checked: it returns a match. `read_fixed` keeps the `\n`, so it reaches the f-string SQL at `:72`.
  - Not exploitable today: one LF, then the closing quote, gives no break-out. But the allow-list is the only barrier in front of interpolated SQL.
  - Use `re.fullmatch(r"[A-Za-z0-9_]{1,12}", account)`. This sits alongside verify v5 Improvement #9 (bind parameters via `sqlcmd -v`).
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the pattern has no anchors, and `find_account` uses `ACCOUNT_RE.fullmatch` (`dev_server.py:72`). Test: new `tools/DevServer/test_dev_server.py` `AccountAllowList`. It failed before (`query` was called for `"admin\n"`) and passes now.

#### Finding #21

- **Finding:** Robustness (dev tool) — a socket error silently stops a port, and a failed request gets no reply
- **File:** [`tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L210)
- **Line:** 210–218, 200–203, 221–224
- **Suggestion:**
  - `listen()` runs `accept()` and `setsockopt` with no `try`. Any `OSError`, such as an abortive client close on macOS or `EMFILE`, ends that port's thread while the process keeps running and the banner still says it is listening.
  - The bind also happens inside the thread, after the banner is printed (`:221-224`). A second instance on 30800 fails silently.
  - When `handle()` raises (`:200-203`), the client gets no answer and waits out its 10 s timeout.
  - Bind and listen both sockets on the main thread before printing the banner, wrap the accept-loop body in `except OSError: continue`, and send the refusal reply (`LOGIN_INVALID`, an empty list, `NotAllowed`) when a handler fails.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix. The running instance (PID 24539) still has the old code until it is restarted.
  - `open_listener` binds and listens on the main thread before the banner (`dev_server.py:238`).
  - `accept_loop` survives an `OSError` (`:251`).
  - `dispatch` answers a failed request through the new `Connection.refuse`: a login refusal, an invalid token, an empty list, enter refused, or `NotAllowed` (`:226`, `:131`).
  - Test: `test_dev_server.py` `Listener` and `HandlerFailure`. Before the fix, five errors (the functions did not exist); after, 7/7.

#### Finding #22

- **Finding:** Data safety (local dev DB) — the character script does more than its comments say
- **File:** [`tools/DevServer/dev_characters.sql`](shaiya-mobile/tools/DevServer/dev_characters.sql#L150)
- **Line:** 150; 5, 131, 164–167
- **Suggestion:**
  - Section 5 says "Run only the UPDATE lines you need (remove the -- in front)", but its gender line is already active (`:150`). Running the section to change a level or class also turns the character male.
  - The file is protected against a whole-file run only by the header comment (`:5`). A full run creates `Archer`, deletes its weapon row (`:131`), sets it male and soft-deletes it (`:164-167`).
  - Sections 4–6 match by `CharName` alone, so they act on any account's character of that name.
  - Comment out `:150` like its siblings, and give sections 4–6 a `DECLARE @Confirm bit = 0; -- Edit here` / `IF @Confirm = 0 BEGIN RAISERROR(…); RETURN; END` guard. Scope their lookups to `@UserID`.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the section 5 gender line is commented out like its siblings. Sections 4–6 each have an `@Confirm bit = 0` guard, and their character lookups are scoped to `@UserID` through `Users_Master`.
  - **Check:** each section was run as written against the local `shaiya-mssql`. Each stopped with "Section N not confirmed" before any write.
  - Section 5, confirmed, is now read-only and returned `Archer` (CharID 7) on `admin1` through the scoped lookup, unchanged.
  - No SQL test runner exists; these runs are the scenario check.

### INFO

- **Observation — Pre-existing:** `CharacterSelectScreen.cs:260` builds the status line's realm from `servers[0]`, not the server the player entered. It is the same at the base (`realmName = servers[0].Name`).
- **Observation — Pre-existing:** a failed or timed-out character-list request returns an empty array (`GameClient.cs:139`), so the screen shows "No characters" and the empty-roster popup instead of "Cannot reach server". Unchanged since the base.
- **Observation — Pre-existing:** the Login badge always prints `● Online` (`LoginScreen.cs:202`), whatever the connection state. Same string at the base.
- **Observation — Pre-existing:** `LoginScreen.Refresh` has a no-op branch (`:167`), so a validation message stays on screen after the input becomes valid. Same at the base.
- **Observation — Specification clarification required:** the Remember Me toggle (`LoginScreen.cs:25, 51`, added in `bfd5445`) can be ticked but nothing reads it. Spec §4 leaves Remember Me persistence to its own specification. Either specify it, or disable the toggle like the screens' other unimplemented controls (`CharacterSelectScreen.cs:320-324`). The account pre-fill is unaffected: `SessionStore.LastAccountId` is memory-only (`SessionStore.cs:40`).
- **Observation — Unconfirmed, device-dependent:** `GlassBackdrop` (`:56, 82`) rebuilds its blurred RenderTexture only when a pane starts. After a graphics-context loss, such as some Android pause/resume cycles, panes on screen may show an empty texture until the scene reloads. Traced, not reproduced; check on a device before acting.
- **Observation — Do not commit:** `mono_crash.0.0.json` (5,427 lines, an untracked Mono crash dump at the project root) and `Assets/InitTestScene373207a1-….unity` (a Test Runner leftover). `tools/unity-mcp-server.sh` stays untracked per spec §14 (verify v5 #6).
- **Observation — Expected, not a finding:** `ProjectSettings.asset` 0.7.0 / versionCode 7 and the `CHANGELOG.md` `[0.7.0]` section are the versioning phase's output.
- **Observation — Not reviewed in depth** (risk-first, past the 40-file guideline):
  - The Editor-only asset pipeline (`CharacterPrefabBuilder.cs` +392/−29, `ShaiyaRaceSourceLoader.cs` +188, `CharacterAnimationImporter.cs` +43, `WeaponArtBuilder.cs`, `DaisBodyWiring.cs`). It is T00004's work carried under spec §14's exception, runs only in the Editor, and is exercised by the green Art suites.
  - `CharacterInformationView`, `CharacterActionsView`, `ServerRowView` and `CharacterProfile`, which were skimmed.
  - The 30 test files, beyond those cited.
  - Prefabs, scenes, art and `ProjectSettings`. Those are `/webkit-design-review`'s, and `design-review.md` v1.1 predates this diff.

---

## Positive Feedback

- **The FR-11 exchanges run through the existing single-slot `SendAndWait`** (`GameClient.cs:169-178`) instead of a new request path. A concurrent edit, a suspended session or a dead socket all collapse into one client-only `CharacterEditResult.Unreachable` that never comes off the wire.
- **Unknown roster values stop at the boundary.** `RosterFields.Fill` turns every sentinel into `null` (`RosterFields.cs:24-27`), `ClassName` returns null for an unknown job or family, and the dais hides for an unknown race (`CharacterDaisPreview.cs:82-88`). A 255 is never drawn as a value.
- **`ShaiyaSeed` checks out against the reference:**
  - Compared by script against Parsec's source, its tables, key schedule, round function and output order are byte-identical.
  - The MIT notice is kept verbatim.
  - It is stricter than the original: files under 64 bytes, and a `realSize` past the payload, are rejected.
- **The parsers validate the counts that matter.** `Shaiya3doReader` checks the name length, the vertex count (1–65,535), the face count and every triangle index against the vertex count. `TextureConverter` caps dimensions at 16,384 and checks payload length before allocating.
- **`CathedralAtmosphereEffect.Step` is allocation-free** (value-type writes, no LINQ, closures or strings), and **`ShowRosterPage` clamps both the page and the per-page count** before indexing. `Wire()` clears listeners first, so paging back and forth does not stack handlers.
- **`OwnerTouchExceptions` expires itself.** A listed control that leaves the screen fails `ScreenTouchTargetTests` (`:118`), so an owner exception cannot quietly outlive its control.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

**After fix pass v2.2:** every finding is closed. #11–#15 and #17–#22 were fixed in v2.1, and #16 was resolved by the §14 exception in v2.2.

As originally recommended, now fixed:

1. **Finding #11:** lock CANCEL during an edit request, and stop `Open()` from clearing an in-flight request's busy flag.
2. **Finding #12:** extend the request lock to the page bar, new cards and the header buttons.
3. **Finding #13:** drop `area.xMin` / `area.yMin` from the mote position.
4. **Finding #14:** restore input on the outgoing screen when a scene load fails.

Findings #15–#22 are LOW. #18–#22 sit in Editor-only or development-only code. All are closed.

<!-- Run history -->
- v1 — 2026-11-01 — initial review of the 50-file branch after verify v1 and fix passes v1.1/v1.2; 0 CRITICAL, 3 HIGH, 4 MEDIUM, 3 LOW — CHANGES REQUIRED
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: all 10 findings fixed (HIGH, MEDIUM and LOW, the latter two named by the user); EditMode 174/174, PlayMode 94/94 — APPROVED
- v2 — 2026-11-06 — full re-review of base `c8182c3` → working tree (84 code files, risk-first; two parallel reviewers for the visual scripts and for the parsers / dev tool, every finding re-checked at its line); v1's fixes hold; 0 CRITICAL, 0 HIGH, 4 MEDIUM (#11–#14), 8 LOW (#15–#22) — APPROVED WITH COMMENTS
- v2.1 — 2026-11-06 — fix pass by /webkit-fix (MEDIUM and LOW, named by the user): #11–#15 and #17–#22 fixed, #16 not fixed (owner decision: keep procedural, spec exception via /webkit-specify); one knock-on test (`TheScene_RunsThePrefabs_OnOneCanvasWithOneEventSystem`) moved to structural root-canvas detection; EditMode 410/410, PlayMode 119/119, dev server 7/7 — APPROVED WITH COMMENTS
- v2.2 — 2026-11-06 — fix pass by /webkit-fix (Finding #16, named by the user): already resolved by `/webkit-specify`'s §14 exception for `CathedralAtmosphereEffect`; the code checked against the exception's limits; no code changed — APPROVED
