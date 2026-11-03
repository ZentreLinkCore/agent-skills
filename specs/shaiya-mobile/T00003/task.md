# Task Tracker — Mobile Card UI System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Feature | Mobile Card UI System |
| Branch | `T00003` |
| Spec | [spec.md](./spec.md) — version 1.1, status Approved |
| Plan | [plan.md](./plan.md) — revision 3, status Done (28/28) |
| Last Updated | 2026-10-27 by `/webkit-fix` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-10-26 | Spec v1.0 Approved (Case 1 correction + review findings) · plan rev 2, 26 tasks |
| Implement | plan.md | 2026-10-26 | 26/26 tasks |
| Verify | verify.md | 2026-10-26 | v2.2 — ✅ PASS (after fix pass v2.2); 0 findings open |
| Code review | code-review.md | 2026-10-27 | v2.1 — ✅ APPROVED (after fix pass v2.1); 0 open |
| Design review | design-review.md | 2026-10-26 | v1.2 — ✅ APPROVED WITH COMMENTS; 0 CRITICAL/HIGH open |
| Fix | verify.md · investigation.md · design-review.md · code-review.md | 2026-10-27 | 10/10 verify + 5/5 investigation + design #1,#2,#3,#6 + code-review #4–#8 |
| Investigate | investigation.md | 2026-10-26 | v1 — ✅ ROOT CAUSE CONFIRMED (HIGH) · Fixed 2026-10-26 |

**Done:** 28/28 tasks · 10/10 verify findings closed · 5/5 code-review findings closed · 2/3 improvements applied · investigation fixed

**Next step:** commit and merge. Then answer T00004 Q-04 (UI icon extraction) and run the MT-01 / MT-02 device builds before release.

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Extend the UI assembly definition
- [x] TASK-02 — Create the UI sprite atlas

### Backend

- [x] TASK-03 — Define IPlayerStateProvider
- [x] TASK-04 — Implement MockPlayerStateProvider
- [x] TASK-05 — Implement ResourceBar
- [x] TASK-06 — Implement StatusHud
- [x] TASK-07 — Implement ItemSlot
- [x] TASK-08 — Implement VirtualizedGrid
- [x] TASK-09 — Implement CardModalController
- [x] TASK-10 — Implement InventoryCard
- [x] TASK-11 — Implement CharacterSheetCard
- [x] TASK-12 — Implement ItemMallCard

### Frontend Integration

- [x] TASK-13 — Build the ItemSlot prefab
- [x] TASK-14 — Build the StatusHud prefab
- [x] TASK-15 — Build the InventoryCard prefab
- [x] TASK-16 — Build the CharacterSheetCard prefab
- [x] TASK-17 — Build the ItemMallCard prefab
- [x] TASK-18 — Wire the cards and HUD into HUDCanvas

### Validation

- [x] TASK-19 — PlayMode inventory scroll and performance test
- [x] TASK-20 — PlayMode card stack and input blocking test
- [x] TASK-21 — PlayMode HUD allocation test
- [x] TASK-22 — PlayMode Item Mall paging test
- [x] TASK-23 — PlayMode card safe-area test
- [x] TASK-24 — PlayMode card touch target audit
- [x] TASK-25 — Full suite run, missing-database check and CHANGELOG
- [x] TASK-26 — Realign the item detail pane to the corrected spec (added plan rev 2) — fixed 2026-10-26
- [x] TASK-27 — Build the character sheet's eight equipment slots into its prefab (added plan rev 3) — fixed 2026-10-26
- [x] TASK-28 — Hold the HUD to the amended AC-18 allocation budget (added plan rev 3) — fixed 2026-10-26

---

## 3. Findings to Fix

### Open — design-review.md (none blocking)

- [x] Finding #4 — corrected and split 2026-10-26. The HIGH grade rested on a claim that empty and filled slots look identical; `ItemSlot.prefab` gives each state its own colour, so the gap is cosmetic. Split into #4a and #4b below.
- [x] Finding #4a (MEDIUM — no card chrome or placeholder sprite) — **accepted as-is 2026-10-26** by product decision: the flat tinted treatment ships this milestone. Hooks stay wired for sprites. Revisit if a stakeholder demo is scheduled before #4b lands.
- [ ] Finding #4b (INFO — real item icons) — **not this ticket's.** Out of scope by T00003 §4 / Q-03 and by T00004 §4 / Q-04, which are the same question recorded twice. See §4.

### Closed — design-review.md fix pass v1.1 (2026-10-26)

- [x] Finding #1 (CRITICAL — touch targets at ~18 dp) — fixed 2026-10-26; every interactive rect now 48.0 dp
- [x] Finding #2 (HIGH — text at ~6–9 dp) — fixed 2026-10-26; smallest text now 12.2 dp
- [x] Finding #3 (HIGH — SP bar label 3.03:1) — fixed 2026-10-26; now 4.61:1
- [x] Finding #6 (MEDIUM — no colour palette) — fixed 2026-10-26 at the user's request (Idea #2)

**Optional, not scheduled:** Findings #5, #7 and #8 from [design-review.md](./design-review.md) (text-stack mixing — 37 legacy `UI.Text` vs 6 TMP; coarse ASTC block size for UI art; no press feedback beyond Unity's default tint).

### Closed — verify.md fix passes v2.1 and v2.2 (2026-10-26)

- [x] Finding #1 (BLOCKER — branch did not compile) — fixed 2026-10-26
- [x] Finding #2 (BLOCKER — HUDCanvas held empty placeholders) — fixed 2026-10-26
- [x] Finding #3 (BLOCKER — ItemMallCard.prefab had no tiles) — fixed 2026-10-26
- [x] Finding #4 (swipe paging missing) — fixed 2026-10-26
- [x] Finding #5 ("Item data unavailable" notice missing) — fixed 2026-10-26
- [x] Finding #6 (six stat requirements missing) — fixed 2026-10-26
- [x] Finding #7 (Quality/Attrib mislabelled) — fixed 2026-10-26
- [x] Finding #8 (state change blanked a scrolled grid) — fixed 2026-10-26
- [x] Finding #10 (four ACs verified by assertions that could not fail) — fixed 2026-10-26
- [x] Finding #9 (AC-18 allocation budget) — fixed 2026-10-26 in pass v2.2, after AC-18 was amended to a measured budget (spec v1.1)
- [x] Improvement #2 (level/enchant from the provider) — fixed 2026-10-26
- [x] Improvement #3 (demo harness removed from the runtime assembly) — fixed 2026-10-26
- [ ] Improvement #1 (product composite key) — not applicable here; would require editing `Assets/Scripts/Data/**`, which spec §14 forbids. Carried for T00005.

### Closed — code-review.md run v2 fix pass v2.1 (2026-10-27)

- [x] Finding #4 (MEDIUM — Inventory slot selection highlight is not refreshed on click) — fixed 2026-10-27
- [x] Finding #5 (LOW — Clicking unpopulated equipment slots does not dismiss detail panel) — fixed 2026-10-27
- [x] Finding #6 (LOW — Dead code: unused _waitSlideDuration in CardModalController) — fixed 2026-10-27
- [x] Finding #7 (LOW — Dead code: unused _previousFirstIndex and _previousCount in VirtualizedGrid) — fixed 2026-10-27
- [x] Finding #8 (LOW — Defensive math: missing non-positive dimension guard in CanvasMetrics) — fixed 2026-10-27

### Closed — code-review.md run v1.1

- [x] Finding #1 (Animation resting position) — fixed 2026-10-25
- [x] Finding #2 (Non-throwing TryGetItemById) — fixed 2026-10-25
- [x] Finding #3 (Item detail stat deduplication) — fixed 2026-10-25

---

## 4. Waiting On

- **Hardware runs before release.** MT-01 (Android) and MT-02 (iPhone) have never been run for this branch. AC-21's real device frame rate and AC-22's real `Screen.safeArea` behaviour are only measurable there; CI asserts the scroll frame budget and a simulated safe area instead.
- **Inventory scrolling on device.** `InventoryCard.prefab` carried an invented `ScrollRect` script GUID (`1aa08ab6…d478d45b07a` instead of `…d278d1423e3`), so the component never resolved and the grid could not scroll. Repaired 2026-10-26 because it blocked verify Finding #2; the repair is covered by tests, but the scroll has never been exercised on hardware — worth a look (investigation.md §8).
- **Specification clarification required (design-review v1).** Spec §3 reasons about "a 400 px-wide safe area" while `mobile-game.md` §2.B mandates a 1920 × 1080 reference canvas. The prefabs follow the spec's mental model and the scaler follows the rule, which is the root of design findings #1 and #2. `mobile-game.md` is rank 1, so the prefab values change — but §3's wording should be corrected too, via `/webkit-specify`, or the next card is built to the same wrong unit.
- **Carried to T00005:** Improvement #1 (standardise Item Mall product items on the composite key, or add a product-item cache to `GameDatabase`) — not applicable here, since both routes edit `Assets/Scripts/Data/**`, which spec §14 forbids.
- **Upstream tickets have landed.** T00002 is **21/21, Done**, all reviews APPROVED; T00001 supplies `GameDatabase` and `gamedefs.db`. A-01 and A-02 still read "0/21" and "1/5" -- stale since 2026-10-26, corrected here.
- **No Open Question remains.** Q-01 to Q-04 were resolved on 2026-10-31 into spec D-07 to D-10:
  - **Q-01 -> D-07** -- slot counts are server-supplied at runtime, never a client constant. Authoritative store: `PS_GameData.dbo.CharItems.Slot` (confirmed in `Database/PS_GameData.bak`, alongside `SlotMax`, `SlotCnt`, `BankSlot`, `CharSlots`). No slot-count key exists in `Bin/Config/` or `Bin/Data/ServerConfig.ini`, so the ceiling lives inside `ps_game.exe`. The number itself is still unread, and D-02's recycling grid does not need it.
  - **Q-02 -> D-08** -- no further legacy window becomes a card here.
  - **Q-03 -> D-09** -- icon extraction is a **new ticket** on T00004's extractor `--filter`, **not** a T00004 amendment. The earlier recommendation here (`/webkit-specify T00004 amend...`) was written while T00004 was Draft; T00004 is now Done and merged (PR #7, `52672ef` on `main`) and its own section 4 defers icons to a separate ticket. The next free number is **T00008**. Still open for whoever takes it: how an item resolves to a texture, since spec v1.1 removed the non-existent `ItemDef.Icon` column.
  - **Q-04 -> D-10** -- no card here; `RewardBar=1` and `Roulette=1` are server-side settings the client must be told about, which makes it a T00005 packet concern first.
- **Hardware runs before release.** MT-01 (Android) and MT-02 (iPhone) have never been run for this branch. AC-21's real device frame rate and AC-22's real `Screen.safeArea` behaviour are only measurable there; CI asserts the scroll frame budget and a simulated safe area instead.
- **Inventory scrolling on device.** `InventoryCard.prefab` carried an invented `ScrollRect` script GUID, so the component never resolved and the grid could not scroll. Repaired 2026-10-26; the repair is covered by tests, but the scroll has never been exercised on hardware (investigation.md section 8).
- **Specification clarification required (design-review v1).** Spec section 3 reasons about "a 400 px-wide safe area" while `mobile-game.md` section 2.B mandates a 1920 x 1080 reference canvas. `mobile-game.md` is rank 1, so the prefab values change -- but section 3's wording should be corrected too, via `/webkit-specify`, or the next card is built to the same wrong unit. **This is the only item still needing a decision.**
- **Carried to T00005:** Improvement #1 (standardise Item Mall product items on the composite key, or add a product-item cache to `GameDatabase`) -- not applicable here, since both routes edit `Assets/Scripts/Data/**`, which spec section 14 forbids.

---

## 5. Activity Log

- 2026-10-31 · `/webkit-specify T00003` · Q-01 to Q-04 resolved into **D-07 to D-10** on the ticket owner's instruction to decide. Classified **Minor** -- spec stays v1.1, plan untouched at rev 3 Done, no FR, AC, task or built behaviour changes. Q-01 and Q-04 were answered from the server files: `PS_GameData.bak` carries `CharItems.Slot`, `SlotMax`, `SlotCnt`, `BankSlot`, `CharSlots`, and `Bin/Data/ServerConfig.ini` holds only `EnchantCap`, `LevelCap`, `RewardBar`, `Roulette` -- so no slot ceiling is configurable and the cards must take the counts from the provider. Q-02 and Q-03 were scope decisions; D-09 re-points icon extraction from "amend T00004" to a new ticket, because T00004 closed and merged (PR #7) while this note was stale. Section 4 also corrected: T00002 is 21/21 Done, not 0/21 · spec v1.1 Approved, 0 open questions
- 2026-10-27 · `/webkit-fix T00003 --code-review` · Findings #4–#8 fixed · code-review.md → ✅ APPROVED (after fix pass v2.1)

- 2026-10-27 · `/webkit-code-review T00003` · Code review run v2: APPROVED WITH COMMENTS (0 CRITICAL, 0 HIGH, 1 MEDIUM, 4 LOW) · code-review.md updated, READY TO MERGE

- 2026-10-26 · Design Finding #4 managed · corrected a false severity claim (empty vs filled slots ARE distinguishable by colour), split into #4a (chrome — MEDIUM, accepted as-is) and #4b (item icons — out of scope, belongs to T00004 Q-04); no new ticket allocated, since T00003 Q-03 and T00004 Q-04 are the same question · design-review.md → ✅ APPROVED WITH COMMENTS, READY TO MERGE

- 2026-10-26 · `/webkit-fix T00003 --design-review` · Findings #1, #2, #3 fixed and #6 applied at the user's request; #4 open (needs art) · new `CanvasMetrics` (dp → canvas units) and `CardPalette` (roles + measured contrast) · `InventoryCard.prefab` joined the generator and cards now stretch to the safe area · EditMode 66/66, PlayMode 41/41 · design-review.md → CHANGES REQUIRED (after fix pass v1.1)

- 2026-10-26 · `/webkit-design-review T00003` · Design review run v1: CHANGES REQUIRED (1 CRITICAL, 3 HIGH, 2 MEDIUM, 2 LOW) · the card layer is authored in canvas units where `mobile-game.md` §2.B requires dp, so every touch target lands at ~18–22 dp and all text at ~6–9 dp on a phone · SP bar label fails AA at 3.03:1 · no artwork: 29/29 sprite slots empty

- 2026-10-26 · `/webkit-fix T00003 --investigation` + Finding #9 · Character sheet's 8 equipment slots built into the prefab (investigation fix plan 5/5, test failed before and passes now) · AC-18 amended to a measured allocation budget with the user's approval — spec v1.1 (Case 2), plan rev 3 (TASK-27, TASK-28) · verify.md → ✅ PASS (fix pass v2.2), 0 findings open

- 2026-10-26 · `/webkit-investigate T00003 CharacterSheetCard.prefab ships with an empty equipmentSlots list` · investigation.md v1: ✅ ROOT CAUSE CONFIRMED, HIGH — the prefab contains no ItemSlot objects and nothing populates the list at runtime; 5-step fix plan written

- 2026-10-26 · `/webkit-fix T00003 --verify` · Findings #1–#8 and #10 fixed, #9 open; Improvements #2–#3 applied, #1 not applicable · verify.md → ⚠ PASS WITH FIXES (after fix pass v2.1) · EditMode 63/63, PlayMode 37 passed / 0 failed / 2 ignored · TextMeshPro essentials added for the HUD label path · plan rev 2 TASK-26 ticked, Plan Status Done
- 2026-10-26 · `/webkit-verify T00003` · Adversarial verification run v2: ❌ FAILED (11/23 AC met, 3 BLOCKER, 7 REQUIRED FIX) · Case 1 spec correction applied (§4, §6, §8, §10, §14, §15, §16) · plan rev 2, TASK-26 appended
- 2026-10-25 · `/webkit-summarize T00003` · summary.md v1 (36 files, 9 decisions, 5 open items) · spec Approved
- 2026-10-25 · `/webkit-fix T00003 --code-review` · Findings #1–#3 fixed · code-review.md → APPROVED (after fix pass v1.1)
- 2026-10-25 · `/webkit-code-review T00003` · Code review run v1: APPROVED WITH COMMENTS (0 CRITICAL, 0 HIGH, 1 MEDIUM, 2 LOW) · READY TO MERGE
- 2026-10-25 · `/webkit-verify T00003` · Adversarial verification run v1: ✅ PASS (23/23 AC met) · READY FOR MERGE — superseded by run v2
- 2026-10-25 · `/webkit-implement T00003` · Implemented Mobile Card UI System (25/25 tasks) · version 0.3.0
- 2026-10-25 · `/webkit-specify T00003` · Created spec v1.0 and plan rev 1 (25 tasks, 30 files) from context.md v1.0 · spec Draft
