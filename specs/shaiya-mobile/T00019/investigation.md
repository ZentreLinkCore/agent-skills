# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00019 (shaiya-mobile) — raised against T00005's editor-first refactor; its own ticket because T00005 already holds an investigation (one issue per ticket) |
| Investigation Type | Regression |
| Severity | HIGH — login → server → roster, the only way into the game, is broken for every run of the working tree |
| Affected Area | Character Select · `Assets/Scenes/CharacterSelect.unity` and `CharacterSelectScreen` · frontend (scene authoring) |
| Branch Analyzed | `T00005`, working tree at `f761ae6` (the editor-first refactor and the T00016 fix uncommitted, plus a scene edit saved 2026-11-04 13:39:34) |
| Investigation Date | 2026-11-04 |
| Investigation Run | v1.1 — fix pass 2026-11-04 by /webkit-fix: §7 applied on branch `T00005`; not re-investigated |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

Fix pass v1.1 (2026-11-04): §7 applied on branch `T00005` and confirmed by its own regression tests (§9).

`Assets/Scenes/CharacterSelect.unity` deletes five GameObjects from its `CharacterSelectionUI` prefab instance, including `StatusPanel`. With `StatusPanel` gone, `CharacterSelectScreen.statusLabel` is null in the scene, so `ShowServers` throws at `CharacterSelectScreen.cs:113`. That happens before any server row is created or ENTER is wired: the server card appears empty and unusable. The fix restores the five objects in the scene (an empty `m_RemovedGameObjects`, proven in run D) and adds tests that stop a scene from deleting parts of its screen prefab again.

---

## 2. Issue Description

- **Reported Symptom:** "sa T00005 murag nawala ang server selection" — in T00005, server selection seems to have disappeared.
- **Expected Behavior:** after login, Character Select shows the server card with one row per server, the first one selected, the status "Select a server" and an interactable ENTER. Source: T00005 spec (server list flow) and the behaviour before the scene edit — `ScreenPrefabRuntimeTests` and the layout snapshots of the refactor (T00005 `refactor.md`).
- **Actual Behavior:**
  - The server card is active but has 0 rows.
  - The status text is empty and ENTER is not interactable.
  - A `NullReferenceException` is logged from `CharacterSelectScreen.ShowServers`.
  - The roster behind it is also incomplete: the information panel and Back are null.
- **Steps to Reproduce:**
  1. Open `Assets/Scenes/Login.unity` in the Editor and press Play (the Editor demo server starts on loopback).
  2. Log in as `admin1` / `admin1`.
  3. After the transition, Character Select shows an empty server card and the Console logs the exception below.
- **Reproduced:** YES — two batch-mode PlayMode runs with temporary probes, deleted afterwards (§3 Evidence).
  - **Run B:** the real path — `Login.unity` → login → transition → `CharacterSelect`.
  - **Runs C / D:** the same seeded login against the scene as saved, and against a copy whose only change is an empty removed-objects list.
- **Frequency and Reach:** always, for every account and server, in the Editor and in any build made from this working tree. Not shipped: the refactor is uncommitted.
- **First Seen:** 2026-11-04 13:39:34, when `Assets/Scenes/CharacterSelect.unity` was saved from an interactive Unity Editor session (`shaiya-mobile/Logs/Editor.log`, started 13:18 local, "Batch mode: NO"). Neither `HEAD` (`git show HEAD:Assets/Scenes/CharacterSelect.unity`) nor the pre-refactor backup contains the removals.

**Error / log excerpt** (run B, `Login.unity` → `admin1`):

```text
NullReferenceException: Object reference not set to an instance of an object
ShaiyaMobile.UI.Screens.CharacterSelectScreen.ShowServers (ShaiyaMobile.Network.ServerListEntry[] servers) (at Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:113)
ShaiyaMobile.UI.Screens.CharacterSelectScreen.Initialize (ShaiyaMobile.Network.GameClient game, ShaiyaMobile.Network.LoginOutcome login) (at Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:94)
ShaiyaMobile.UI.Screens.CharacterSelectScreen.Start () (at Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:82)
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | `serverModalRoot` points inside a parent that stays inactive | `CharacterSelectionUI.prefab:804` → stripped RectTransform `7329033408088000444` = `ServerSelection.prefab`'s root (`:721`, GameObject `4742114442534387675`); `ShowServers` activates that object itself (`CharacterSelectScreen.cs:105-107`); run C: `serverModalRoot: active` | Ruled out |
| H2 | The card is authored invisible (`CanvasGroup` alpha 0) and is not revealed during the transition | `ServerSelection.prefab:744-752` `m_Alpha: 1`; `ScreenTransition` only fades its own overlay (`ScreenTransition.cs:90-132`) | Ruled out |
| H3 | `CharacterSelect` cannot be loaded by name | `ProjectSettings/EditorBuildSettings.asset:11-13` `CharacterSelect.unity` enabled; run B reached the scene | Ruled out |
| H4 | The backdrop draws over the card | `ScreenCanvas.prefab` order `Background`, then `SafeArea`; the screen instance sits under `SafeArea` | Ruled out |
| H5 | Only the Edit-mode view changed: `ServerSelection` saved inactive, roster active | `HEAD`'s `CharacterSelectScreen.prefab` was saved the same way (`ServerModal [INACTIVE]`, chrome active), so this is not new | Ruled out |
| H6 | `login.Servers` is null and `servers.Length` throws at `:113` | `LoginOutcome` replaces null with `Array.Empty` (`Assets/Scripts/Network/LoginClient.cs:47`) | Ruled out |
| H7 | `statusLabel` is null in the scene, so `StatusText!.text` throws at `:113` | Prefab wires it (`CharacterSelectionUI.prefab:803` → TextMeshProUGUI `3528565716669715844` on `Status`, child of `StatusPanel`). The scene removes `StatusPanel` (`CharacterSelect.unity:756-757`). Run C: `statusLabel: NULL` + NRE at `:113`; run D (removals cleared): label present, no error | **Confirmed** |
| H8 | The deletions were made by the refactor or by a batch test run | Batch runs never save scenes (`OpenScene` additive / `LoadSceneInPlayMode` only). The file's mtime 13:39:34 falls inside the interactive Editor session 13:18–13:41 (`~/Library/Logs/Unity/Editor.log`: "Batch mode: NO", `Date: 2026-11-04T05:18:39Z`; project `Logs/Editor.log`: `CharacterSelect.unity` changed and re-imported, then the session ended 13:41:25) | Ruled out — an interactive Editor edit |

### Root Cause

The `CharacterSelectionUI` prefab instance in `Assets/Scenes/CharacterSelect.unity` carries five **removed GameObject** overrides (`CharacterSelect.unity:756-761`):

| fileID | Object removed | Used by |
| --- | --- | --- |
| `6568873144836765942` | `StatusPanel` (with its `Status` text) | `CharacterSelectScreen.statusPanel`, `statusLabel` (`CharacterSelectScreen.cs:39-40`) |
| `5038641035364900150` | `CharacterSelection/RosterSlots` | `CharacterSelectionView` slot container |
| `3062555834641898019` | `CharacterSelection/CharacterPreview` | The roster's preview image |
| `2231909505901036673` | `CharacterSelection/BackBtn` | `CharacterSelectionView.BackButton` (`CharacterSelectScreen.cs:306-311`) |
| `2801083179563559033` | `CharacterInformation` (nested prefab instance) | `CharacterSelectionView.Information` |

An object removed from a prefab instance does not exist in that scene, so every reference the prefab serializes to it resolves to null there. `CharacterSelectScreen.ShowServers` dereferences `StatusText` at `:113` without a guard (`StatusText!`), as the prefab-first design allows: the prefab guarantees the reference (T00005 D-16).

### Evidence

- **Run B — real login path** (temporary probe, `Login.unity` → `admin1` → transition): the NRE in §2, raised from `Start` → `Initialize` → `ShowServers:113`.
- **Run C — scene as saved**, seeded login with 2 servers:
  - `statusPanel: NULL`, `statusLabel: NULL`, `serverModalRoot: active`;
  - `server rows: 0`, `ENTER interactable: False`;
  - `Information: NULL`, `BackButton: NULL`;
  - NRE at `CharacterSelectScreen.cs:113`.
- **Run D — same scene, only `m_RemovedGameObjects: []`**, same seeded login:
  - status "Select a server", `server rows: 2`, `ENTER interactable: True`;
  - `Information` and `BackButton` present;
  - no errors.
- **Prefab wiring:** `CharacterSelectionUI.prefab:802-808`; `Status` / `StatusPanel` at `:209-244`, `:682-688`.
- **History:** `git show HEAD:Assets/Scenes/CharacterSelect.unity | grep -c 6568873144836765942` → 0. The scene mtime is 2026-11-04 13:39:34. The probes, their temporary scene and their `.meta` files were deleted after each run, and `ProjectSettings.asset` / `shaiya-mobile.slnx` were restored byte for byte (`cmp`).

### Cause Chain

1. An interactive Editor session deletes five children of the `CharacterSelectionUI` instance in `CharacterSelect.unity` and saves the scene (13:39:34).
2. In that scene, `CharacterSelectScreen.statusLabel` / `statusPanel` and `CharacterSelectionView`'s slot container, information panel and Back button resolve to null.
3. After login, `Start` → `Initialize` → `ShowServers` activates the server card (`:105-107`), then throws at `:113`.
4. The throw skips row creation (`:115-124`) and the first-row selection that wires and enables ENTER (`:133-140`).
5. **Symptom:** an empty, inert server card — "server selection is gone".

### Confidence

High — reproduced on the real path (run B), and isolated by a controlled comparison in which the only difference was the removed-objects list (runs C and D).

### Specification Check

The code follows T00005 spec §14 **UI architecture** (D-16): prefabs are the source of truth and scripts bind `[SerializeField]`s. The scene broke that contract by deleting prefab content at scene level. No specification change is needed. T00005 D-16 implies "a scene places the screen prefab and does not edit its structure", but no test enforced it; §7 adds the test.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scenes/CharacterSelect.unity` | 755-761 (`m_RemovedGameObjects`) | Root cause |
| `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | 39-40, 105-140, 306-311 | Symptom surface (`ShowServers` throws at `:113`; Back at `:306-311`) |
| `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectionView.cs` | `Information`, `BackButton`, slot container | Caller left with null references |
| `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | 682-688, 802-808 | Correct; the references the scene breaks |
| `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | — | Gap: no test that a scene keeps its screen prefab whole |
| `shaiya-mobile/Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` | 212-232 | Gap: loads this scene but asserts no server row; run C reproduces its set-up, so the NRE it logs would now fail it |

### Affected Data

None — client-side scene authoring. No server, database or saved player data is involved.

### Affected Endpoints and Views

- Character Select: the server list (empty, ENTER disabled) and the roster (no slots, no information panel, no Back).
- Every account and server, in the Editor and in any build from this working tree.

### Dependencies

- **Tickets that build on this scene and prefab:** T00015 (toasts), T00017 (redesign), T00018 (faction panel nested in `CharacterSelectionUI`). All of them assume the prefab is placed whole.
- **Uncommitted work:** the refactor on branch `T00005` must not be committed with this scene as it is.

---

## 5. Recommended Solution

### Approach

Restore the five objects in the scene, keep the scene's other overrides, and add tests that fail whenever a scene removes anything from its screen prefab or leaves the server list empty after login.

### Changes

| File | Change |
| --- | --- |
| `shaiya-mobile/Assets/Scenes/CharacterSelect.unity` | Revert the five **Removed GameObject** overrides on the `CharacterSelectionUI` instance. In the Editor: select `CharacterSelectionUI` → Inspector **Overrides** → revert each removed GameObject. In YAML: `m_RemovedGameObjects: []` (run D). Leave the property overrides as they are |
| `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | New `TheScene_RemovesNothingFromItsScreenPrefab(scenePath, screenPath)` for `Login.unity` and `CharacterSelect.unity`. It opens the scene and asserts that `PrefabUtility.GetRemovedGameObjects` and `GetRemovedComponents` on the screen instance are empty, naming each removed object in the failure message |
| `shaiya-mobile/Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` | Extend `TheCharacterSelectScene_SwitchesItsAuthoredBackdrop`: after load, `screen.Rows.Count == 1`, `screen.StatusText.text == "Select a server"` and ENTER interactable |

### Why This Approach

- **It removes the cause.** The scene goes back to placing the prefab whole, which is the editor-first contract (T00005 D-16). Run D proves the change.
- **It closes the gap.** The two tests make a repeat visible in the next suite run instead of in the hands of a tester.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Null-guard `StatusText` in `ShowServers` | Hides the symptom only. The roster would still have no slots, information panel or Back, and the prefab contract would stay unenforced |
| Revert every override on the instance | Also discards the scene's other overrides: TMP's automatic `m_TextStyleHashCode` / `m_fontColor32` values, the moves of `Logo` and `CharacterActions/Label`. Some may be deliberate |
| Rebuild the scene from the prefab | More churn than one block, and loses the scene-only wiring (`background`, `atmosphere`, the backdrop overrides) |

### Data Correction

None.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | The change restores the prefab's own content. The EditMode and PlayMode suites, plus the two new tests, run before and after |
| Data / migration | Low | No data |
| Deployment | Low | **Whoever edited the scene at 13:39 should confirm the deletions were not intentional**, for example a start on the Figma redesign. The redesign is T00017's work in the prefabs, not in scene deletions |
| Rollback | Low | Uncommitted; re-applying the removals is one block of YAML |

---

## 7. Fix Plan

- [x] Confirm with the person who edited `CharacterSelect.unity` at 13:39 that the five deletions are not wanted (§6) — ticket owner: the owner asked for the fix on 2026-11-04 ("largo nalang siya fix sa T00005")
- [x] Write the regression tests first and watch them fail on the current scene — `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (`TheScene_RemovesNothingFromItsScreenPrefab`), `Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs` (rows / status / ENTER asserts)
- [x] Revert the five removed-GameObject overrides on the `CharacterSelectionUI` instance; keep the other overrides — `Assets/Scenes/CharacterSelect.unity`
- [x] Run the two tests to green, then both suites; restore `ProjectSettings.asset` / `shaiya-mobile.slnx` after the batch runs — no file

**Effort:** small (one scene block plus two tests)

### Verification Checklist

- [ ] EditMode: `-testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` green, including the new case for both scenes
- [ ] PlayMode: `-testFilter ShaiyaMobile.Tests.PlayMode.UI.ScreenPrefabRuntimeTests` green, with the new asserts
- [ ] Both suites: no failure beyond the known `HudAllocationTests.AC18_*` and `ScreenTouchTargetTests.LoginScreen_*`
- [ ] Editor Play from `Login.unity` as `admin1`: the server card lists the servers, the first is selected, ENTER enters the server, and the roster shows slots, the information panel and Back (§2 steps)
- [ ] `LoginFlowTests` and `SessionManagerWiringTests` still green

---

## 8. Other Findings

- **Pre-existing, already recorded:** pressing Play on `CharacterSelect.unity` directly logs "Scene 'Login' couldn't be loaded because it has not been added to the active build profile". `NetworkSessionManager.HandleReturnToLogin` (`NetworkSessionManager.cs:139-143`) loads `Login`, which is disabled (`EditorBuildSettings.asset:8-10`). Recorded in T00005's refactor record; separate ticket recommended if not already planned.
- **Same Editor session, not examined:** it also saved `Assets/Prefabs/UI/Login/LoginScreen.prefab` (13:19:56) and `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` (13:21:15). Whoever made those edits should confirm they are intended before T00005 is committed; this investigation did not diff them.

---

## 9. Resolution

**Fixed 2026-11-04 by `/webkit-fix T00019 --investigation`, on branch `T00005`'s working tree** (uncommitted; the owner chose T00005 over a separate branch). Recorded in T00005 spec §14 and T00005 `task.md`.

- **Change:**
  - `Assets/Scenes/CharacterSelect.unity`: the `CharacterSelectionUI` instance's `m_RemovedGameObjects` is now `[]`. `StatusPanel`, `CharacterSelection/RosterSlots`, `CharacterSelection/CharacterPreview`, `CharacterSelection/BackBtn` and `CharacterInformation` are restored.
  - Every other override is kept: the TMP style / colour values, the `Logo` and `CharacterActions/Label` moves, and the active-state toggles.
- **Regression tests**, each failing first on the unfixed scene and passing after:
  - `ScreenPrefabTests.TheScene_RemovesNothingFromItsScreenPrefab` (EditMode, `Login.unity` and `CharacterSelect.unity`). Before the fix, the Character Select case failed with "deletes parts of … CharacterSelectionUI.prefab: StatusPanel, CharacterPreview, CharacterInformation, RosterSlots, BackBtn"; the Login case passed.
  - `ScreenPrefabRuntimeTests.TheCharacterSelectScene_SwitchesItsAuthoredBackdrop` (PlayMode), now asserting the status label, "Select a server", 1 row and an interactable `EnterServerButton`. Before the fix it failed on the unhandled `NullReferenceException`.
- **Checks:**
  - Fixtures: EditMode `ScreenPrefabTests` 43/43, PlayMode `ScreenPrefabRuntimeTests` 7/7.
  - Full suites: EditMode **258/258**, PlayMode **105/108**. The three failures are identical to the pre-fix baseline: `HudAllocationTests.AC18_*`, `ScreenTouchTargetTests.CharacterSelectScreen_*`, `ScreenTouchTargetTests.LoginScreen_*`.
  - `ProjectSettings.asset` and `shaiya-mobile.slnx` were restored after each batch run.
- **Not run:** the §7 manual Editor Play from `Login.unity`. Its runtime path is what the probe and the PlayMode assertion exercise, but it was not tapped through by hand.
- **Version:** none. The defect was never shipped: the scene edit is uncommitted branch work.

<!-- Run history -->
- v1 — 2026-11-04 — scene-level removal of five `CharacterSelectionUI` children (incl. `StatusPanel`) → NRE in `ShowServers` → empty server card — ✅ ROOT CAUSE CONFIRMED
- v1.1 — 2026-11-04 — fix pass on branch `T00005`: the five removed GameObjects restored; two regression tests added — ✅ FIXED
