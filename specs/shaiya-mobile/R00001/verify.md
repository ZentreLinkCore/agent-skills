# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Branch | R00001 (base `origin/main`, 4 commits up to `4c5c2c2`; working tree has editor re-serialization of 6 prefabs, values identical to `HEAD`) |
| Specification File | [spec.md](./spec.md) — version 1.2, status Approved |
| Verification Date | 2026-10-31 |
| Verification Run | v4 — full re-grade against spec 1.2 (Q-02 answered: moving cancels Auto-Attack), covering the design-review fixes and investigation v2 (`25b4ba2`) and TASK-19/20 (`4c5c2c2`) since v3 |

**Implementation Scope**

- **Frontend:**
  - `Assets/Scripts/Input/CombatActionWheel.cs`, `MobileInputManager.cs`, `UtilityAction.cs` (new).
  - `Assets/Scripts/UI/Hud/SideUtilityBar.cs` (new), `QuickPotionBar.cs` (new), `StatusHud.cs`; `Assets/Scripts/UI/CardPalette.cs`.
  - 12 prefabs (2 new) and `Bootstrap.unity`.
- **Backend:** None — the Shaiya server is not touched.
- **Database:** None — nothing persisted.
- **Other:**
  - Editor builders `ScaffoldBuilder.cs`, `HudStyleBuilder.cs`, `CardUIPrefabBuilder.cs`.
  - `Input.asmdef` (+TMP), `UI.asmdef` (+Input).
  - `ProjectSettings.asset` (0.4.0, build 4) and `CHANGELOG.md`.
  - Tests: 3 EditMode Input files, 4 EditMode UI files new (`HudDesignTests`, `HudShortcutTests`, `StatusHudPortraitTests`, `StatusHudTopLayoutTests`); `TouchFlowTests`, `TouchTargetTests`, `InputAllocationTests`, `HudAllocationTests` extended.
  - Config and packages are identical to `origin/main`; `VirtualJoystick.cs` is unchanged (spec §14 do-not-change).

---

## 1. Verification Summary

### Overall Status

✅ PASS

### Summary

The implementation meets spec 1.2 in full:
- **Moving cancels Auto-Attack:** `MobileInputManager.SetMoveInput` clears Auto on the first non-zero move and raises the event once, a zero move keeps it, and the AUTO button follows the state.
- **The v3 baseline still holds,** together with the design-review and investigation-v2 fixes.
- **21/21 acceptance criteria are met** by automated tests or prefab-loading tests.
- **No findings.**

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Every Included item exists, including the v1.2 cancel-on-move (`MobileInputManager.cs:116-128`). Nothing from Not Included was built (live target/map data, Skill/Quest/Settings cards, clock, chat, EXP). `VirtualJoystick.cs` untouched; config and packages equal `origin/main`. |
| User Flow | PASS | Flow 1 slots `0`–`8`; Flow 2 page cycle from the manager's page; Flow 3 steps 1–2 toggle (`MobileInputManager.cs:166-171`) and **step 3** the joystick cancel (`:116-128`) with the AUTO repaint (`CombatActionWheel.cs:508, 532-535`); Flow 4 potion `0`–`7`, utilities by caption. |
| Functional Requirements | PASS | FR-01–FR-03 as in v3. **FR-04 (v1.2):** cancel only when `m_AutoAttackEnabled && input != Vector2.zero` (`MobileInputManager.cs:123`), state cleared before the single `AutoAttackToggled(false)` (`:125-126`); highlight follows the event. FR-05–FR-09 as in v3, with the top HUD now orientation-aware (`StatusHud.cs:56, 242`). |
| Non-functional Requirements | PASS | NFR-02: the cancel is a bool test on the existing per-frame call, with no allocation (the `InputAllocationTests` held-joystick test passes); per-tap 0 B for every control (`InputAllocationTests.cs:147, 204`). NFR-01, NFR-03, NFR-04 and NFR-05 hold as in v3. |
| Technical Design | PASS | §8 event contract: `AutoAttackToggled` is raised by the wheel's tap and by `SetMoveInput` (`MobileInputManager.cs:126, 170`). D-08: the cancel lives in the manager, the joystick stays unaware, and the wheel subscribes and unsubscribes on the manager it captured (`CombatActionWheel.cs:508, 524`). Layout defaults equal the prefab (`ComponentDefaults_MatchThePrefab`). |
| Acceptance Criteria | PASS | 21/21 met (see below). |
| Edge Cases | PASS | EC-01–EC-08 as in v3. EC-09 (v1.2): Auto turned on while the joystick is held is cancelled on the next non-zero move (`SetMoveInput_AutoTurnedOnWhileMoving_IsCancelledOnTheNextMovingFrame`), as A-06 states. |
| Security Requirements | PASS | §13 ranges enforced and logged as in v3; no data stored or sent. |

**AC evidence (EditMode 112/112, PlayMode 58/58, run by this verification on `4c5c2c2`; see §6):**
- AC-01–AC-09, AC-11–AC-20: unchanged from v3 and still passing. The top-HUD layout is now also covered by `HudDesignTests`.
- **AC-10 (v1.2):**
  - `CombatActionWheelTests.SetMoveInput_NonZero_CancelsAutoAttackOnce`: 3 moving frames → off, exactly one `false` event.
  - `TouchFlowTests.Spec12_AC10_JoystickCancel_ResetsTheAutoHighlight`: AUTO back to the idle fill and white caption in the scene.
  - Both failed on the pre-change code and pass now.
- **AC-21 (v1.2):** `SetMoveInput_Zero_KeepsAutoAttack`, plus `SetMoveInput_WithAutoOff_RaisesNothing` for the off case.

**Re-tested since v3:**
- **Design-review v1.1 #1–#7:** `HudDesignTests` (8 tests) and `CardPaletteContrastTests` pass.
- **Investigation v2:** `TargetAccent` registered and at 5.01:1; `CardPaletteContrastTests` passes.
- **Superseded behaviour:** the old `SetMoveInput_DoesNotClearAutoAttack` (retired A-02) is removed, as plan TASK-19 states.

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

None.

### IMPROVEMENT

None.

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Bind the target frame and minimap to live data; add the Skill, Quest and Settings cards; act on Auto-Attack (target search, the attack loop).
- **Reason Not Included:** Spec 1.2 §4 Not Included; the data and execution arrive with T00005 / T00006.
- **Future Consideration:** Their own tickets after T00006.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | N/A — no accounts or sessions in the client (§13) |
| Authorization | N/A — no roles; intents only, the server stays authoritative (§13) |
| Input Validation | PASS — slot, page, quick slot and fill bounds-checked and logged; `SetMoveInput` reads only the vector it is given |
| Data Exposure | PASS — logs carry indexes only; no PII |
| API Security | N/A — no network calls in the diff |

**Issues:** No security issues found.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — no database access |
| API Performance | N/A — no API calls |
| Frontend Performance | PASS — the cancel check adds one bool compare to `SetMoveInput` and raises at most one event per Auto activation; held-joystick and per-tap allocation tests pass at 0 B; `StatusHud` and `QuickPotionBar` re-lay out only on an orientation change |
| Resource Usage | PASS — render scale and packages unchanged from `origin/main`; HUD allocation within 192 B in batch |

**Issues:** No performance concerns found.

---

## 6. Testing Review

### Existing Tests

- **Status:** passing — EditMode 112/112, PlayMode 58/58, 0 skipped. Command: `Unity.exe -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode|PlayMode` (Unity 6000.6.7f1), run by this verification on 2026-10-31 at `4c5c2c2`, once the user closed the editor. The working tree's prefab changes are editor re-serialization: names, rects, colours, font sizes and layout values match `HEAD`.
- **Implemented:** YES
- **Coverage:** Every FR, NFR, AC and EC has an automated or prefab-loading test, including the v1.2 AC-10, AC-21 and EC-09.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| MT-01: cycle pages, toggle AUTO, tap each utility and potion button, read the console; then turn AUTO on and drag the joystick | Matching events; AUTO turns off and greys on the first drag | — | Not run — needs Play Mode; automated equivalents pass |
| MT-02: repeat with `MirrorForLeftHand` on | Wheel and utility bar on the left | — | Not run — automated equivalent passes |
| MT-03: repeat in portrait; check right-thumb reach to the Auto / Page / utility block | No overlaps; block reachable one-handed | — | Not run — reach needs a person on a device (not an AC) |
| Device Simulator: top HUD at 1080 × 1920 portrait and 1920 × 1080 landscape | No overlaps | — | Not run — layout is test-computed (`HudDesignTests`) |

---

## 7. Specification Impact Decision

### NO SPEC CHANGE REQUIRED

**Reason:** The implementation matches spec 1.2 as approved, and no spec error was found. A-06 (moving always wins, even when Auto was just enabled mid-drag) is an unconfirmed assumption the code follows; changing it would be a requirement change for `/webkit-specify`.

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes
- Ticket closed by this run (§7 Step 3). Before release: MT-03 thumb reach and the Device Simulator check (§6).

<!-- Run history -->
- v1 — 2026-10-31 — 1 BLOCKER (utility buttons wired to the wrong actions), 7 REQUIRED FIX (slot/potion counts, out-of-scope top HUD, 36 dp menu buttons, edge clearance, portrait overlaps, mirror, config) — ❌ FAILED
- v1.1 — 2026-10-31 — fix pass by /webkit-fix: Findings #1, #4–#8 fixed; #2, #3 left for a Case 2 amendment — ⚠ PASS WITH FIXES (after fix pass v1.1)
- v2 — 2026-10-31 — against spec 1.1: no BLOCKER or REQUIRED FIX; 5 improvements; AC-17 manual — ✅ PASS (1 AC pending manual check)
- v3 — 2026-10-31 — against spec 1.1 on `3e09a89`: 20/20 AC, v2 improvements resolved — ✅ PASS
