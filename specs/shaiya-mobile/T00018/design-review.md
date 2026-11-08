# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Branch | `T00018` (base `origin/main`) |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-11-08 |
| Review Run | v1.1 — fix pass 2026-11-08 by /webkit-fix: Findings #1 and #2 fixed (#2 as an equivalent change); Modern Enhancement Ideas not applied, by contract; not re-reviewed |

**Scope — 12 visual files.** Prefabs: `FactionSelectionUI.prefab` (new), `ChangeFactionPopup.prefab` (new), `CharacterSelectionUI.prefab` (modified). Scene: `CharacterSelect.unity`. Visual-layer scripts: `FactionSelectionView.cs` (new), `CharacterSelectScreen.cs`, `SafeAreaAdapter.cs`, `CharacterActionsView.cs`. Art: `TA_2D_FactionSelect_Backdrop.png` (new), `_Bleed.jpg` (new), `_Header.png` (new), `_2DVisual.jpg`, the two `TA_2D_Btn_*` plates; the superseded `_Backdrop.jpg` was deleted.

> **The design-system yardstick for this project is not the one `/webkit-design-review` assumes.** `shaiya-mobile` is Unity 3D / C#: there is no `theme.css`, no Tailwind, no `tailwind.config.js`, no portals, and no `.vue` / `.tsx` / `.css` file in the diff. `ui-design.md` §3 and §4 are marked **(Vue)** and §2's handler syntax is Vue's, so only §1's *principle* — detect the existing system, never invent a pattern, keep style diffs minimal — carries over. The rule with actual teeth here is **`mobile-game.md` §2.B** (prefab-first, Canvas 1920 × 1080 match 0.5, `SafeAreaAdapter`, 48 × 48 dp targets with 8 dp margins) and **§2.D** (sprite atlases, ASTC/ETC2). Everything below is graded against those. Grading this screen against portal accents or `dark:` variants would have produced a report made entirely of invented findings.

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-08): Findings #1 and #2 fixed by /webkit-fix and confirmed by their own scenarios; #2 landed as an equivalent change (ASTC_6x6, the project's own standard, not the atlas's ASTC_12x12). Nothing graded remains open. Suites after the pass: EditMode **489/489**, PlayMode **158/158**, dev server **26/26**.

The panel fits the game's visual language well, and the parts `mobile-game.md` actually mandates are in place and *test-enforced*: every control clears 48 dp with 8 dp gaps across five device shapes, the canvas scales correctly, and the root carries a `SafeAreaAdapter`. The prefab-first rule — which this ticket broke and then fixed — now holds.

Two things to fix, neither blocking. The **Back button's label does not dim with its plate when it is disabled**, on both screens, so a locked control reads as bright gold text floating on a washed-out plate. And the new backdrop is a **3.1 MB texture in `Resources/`**, three times the largest asset beside it, with no Android override — which lands it in a project-wide gap rather than creating one.

---

## Fit Review

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Disabled state — the Back button's label stays bright while its plate dims, on both screens
- **File:** [`Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab`](shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/FactionSelectionUI.prefab#L80)
- **Line:** `FactionSelectionUI.prefab:80-125` (BackButton's `Button`); the same cloned block at `CharacterSelectionUI.prefab:1546-1790`
- **Issue:** `BackButton` uses Unity's `ColorTint` transition (`m_Transition: 1`) with `m_DisabledColor: (0.45, 0.45, 0.45, 0.6)` and `m_TargetGraphic` pointing at its plate `Image`. ColorTint tints **only the target graphic**, and the "Back" label is a separate child `TextMeshProUGUI` with a static colour of `(1, 0.9, 0.6)`. So when `SetBusy(true)` locks Back during "Joining faction..." (`FactionSelectionView.cs:152`), and when `SetRowsInteractable(false)` locks the roster's Back (`CharacterSelectScreen.cs:200-206`), the plate drops to 45 % grey at 60 % alpha while the label stays at full brightness. The user sees bright gold text floating over a washed-out plate — it reads as a rendering fault rather than a disabled control.
- **Why It Matters:** Confirm sits on the same panel and does this correctly: it carries `PlateButton` with `idleLabelColor (0.78, 0.69, 0.5)` and `activeLabelColor (1, 0.9, 0.6)` (`FactionSelectionUI.prefab:810-815`), which is exactly the mechanism D-21 added after the owner reported an unreadable disabled Confirm. Back was never given it — `grep -c PlateButton` returns **1** for the faction prefab (Confirm's) and **0** for the roster prefab.
- **Recommended Fix:** Add a `PlateButton` to each `BackButton` and wire its `label` to the child `Label`, with `idleLabelColor: {r: 0.78, g: 0.69, b: 0.5, a: 1}` and `activeLabelColor: {r: 1, g: 0.9, b: 0.6, a: 1}` — the same pair Confirm already uses, so the two controls dim together. `idlePlate` / `activePlate` can both stay `eb5ebd6c7dd340f695034c891dc0b365` (the bronze plate) since Back does not change art between states. Then call `PlateButton.Sync(backButton)` beside the existing `backButton.interactable = !_busy` in `FactionSelectionView.Refresh()`.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix: added a `PlateButton` to **both** `BackButton`s carrying Confirm's own colour pair — `idleLabelColor (0.78, 0.69, 0.5)`, `activeLabelColor (1, 0.9, 0.6)`, with `idlePlate` and `activePlate` both the bronze `eb5ebd6c…` since Back does not change art between states (`FactionSelectionUI.prefab`, `CharacterSelectionUI.prefab`). Wired `PlateButton.Sync()` after every `interactable` change: `FactionSelectionView.Refresh():176` for the panel, and inside `CharacterSelectScreen.SetRowsInteractable():207` for the roster's Back — the static `Sync(Button?)` no-ops for non-plate buttons, so every other row in that loop is untouched. Test: `FactionSelectionLayoutTests.TheBackLabel_DimsWithItsPlate` (a `[TestCase]` per prefab; both failed before with "a disabled Back must not keep its enabled label colour", both pass now, and the test also holds the disabled label above AC-31's 0.45 grayscale floor).

*Not escalated to HIGH:* the brief busy window is a state the developer rarely sees, which is the escalation trigger, but the consequence is cosmetic inconsistency rather than unreadable content — the bright label is, if anything, easier to read. It is a broken affordance, not an accessibility failure.

#### Finding #2

- **Finding:** Asset weight — a 3.1 MB backdrop sits in `Resources/` with no mobile texture override
- **File:** [`Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.png`](shaiya-mobile/Assets/Resources/UI/CharacterSelect/TA_2D_FactionSelect_Backdrop.png)
- **Line:** `TA_2D_FactionSelect_Backdrop.png.meta:76-108`
- **Issue:** The new backdrop is **3,139,667 bytes** — the largest asset in `Resources/UI/CharacterSelect/` by roughly 3× (next is `TA_2D_CharacterStats_Panel_Full.png` at 1.1 MB). Its importer declares platform overrides for `DefaultTexturePlatform`, `Standalone` and `WebGL` and **none for Android or iPhone**, so it inherits the project default. Unity's own guidance is that a device without ASTC decompresses to uncompressed RGBA 32-bit, which raises memory use and costs CPU decode time; at 1672 × 941 that is roughly 6.3 MB of texture memory for one screen's background. `Resources/` compounds it — everything under it ships in the build and is loaded through the Resources bundle rather than on demand.
- **Why It Matters:** This is a faction screen shown once per server entry on a phone. It is the single heaviest thing this ticket adds, and `mobile-game.md` §2.D names texture compression (ASTC, ETC2 fallback) as a core rule.
- **Recommended Fix:** Add an Android override to the importer with ASTC, matching the settings the project's own atlas already uses — `m_BuildTarget: Android`, `m_TextureFormat: 53`, `m_TextureCompression: 1`, `m_MaxTextureSize: 2048` (copy the block from `Assets/UI/Atlases/UI-Cards.spriteatlas:37-45`). Do it in the Inspector rather than by hand in the `.meta`. If the art allows, also consider exporting at 1280 × 720 — the panel is aspect-fitted, so the extra pixels are only visible on a tablet.
- **Resolution:** ✅ FIXED — 2026-11-08, /webkit-fix, **as an equivalent change rather than as written.** Added an Android override to `TA_2D_FactionSelect_Backdrop.png.meta:114-126` — `overridden: 1`, `textureCompression: 1`, `maxTextureSize: 2048`, `androidETC2FallbackOverride: 1` — but with **`textureFormat: 50` (ASTC_6x6), not the `53` this finding named.** 53 is ASTC_12x12, the most aggressive block size; on a 1672 × 941 painted backdrop it blocks visibly. 50 is what this project already standardises on — `grep` across `Assets/Art/` returns **509** textures at `textureFormat: 50` against one file at 53 (the atlas) — and it is the block size Unity's own guidance names as a sensible starting point. Same substance (ASTC on Android), the project's established value. Test: `FactionSelectionLayoutTests.TheBackdrop_IsAstcCompressedOnAndroid` (failed before with "the backdrop needs an Android texture override", passes now; it asserts the format *starts with* ASTC rather than pinning a block size, so a later quality decision does not break it). **Needs a clean APK/AAB rebuild to take effect** — importer changes are invisible in the Editor (`shaiya-mobile.yml` warnings).

### LOW

None that are more than taste.

### INFO

- **Observation:** *Dark mode is not applicable.* `ui-design.md` §1's "every color class has its `dark:` counterpart" is a Tailwind rule. This client has one visual mode — the painted artwork — and no theme switch exists anywhere in the project. Nothing was graded against it.
- **Observation:** *Pre-existing, project-wide:* **no UI texture in this project has an Android texture override.** I checked 60 `.meta` files under `Assets/Resources/UI/` — **0** declare `buildTarget: Android`. Finding #2 is this ticket's share of that gap, not its cause; the gap itself deserves its own ticket.
- **Observation:** *Pre-existing:* **the sprite atlas is empty.** `Assets/UI/Atlases/UI-Cards.spriteatlas` is correctly configured — it even carries the Android/ASTC override the loose textures lack (`:37-45`) — but `m_PackedSprites: []` and it declares no `packables`, so it packs nothing and no UI sprite is atlased. It came from commit `a79c218`, untouched by this ticket. See Design-System Drift.
- **Observation:** *Not reviewed:* `CharacterSelect.unity` was read only for the specific overrides this ticket touches (`backButton`, `m_RemovedGameObjects`), not as a whole scene. Binary art was inspected for dimensions, file size and importer settings, not critiqued as artwork — the owner authors and approves the art (`ui-design.md` preamble).

---

## What's Already Working

- **The mandated mobile rules are in place and enforced by tests, not by assertion.** `FactionSelectionLayoutTests` measures every control across five device shapes — 16:9, 20:9, iOS notch 1284 × 2778, Xiaomi Mi A3 left notch, 4:3 tablet — asserting ≥ 126 units (48 dp) and ≥ 21 units (8 dp) gaps inside the safe area. That is `mobile-game.md` §2.B's touch rule turned into a regression test, which is better than most projects manage.
- **Canvas and safe area follow §2.B exactly:** `ScreenCanvas.prefab:131` is `1920 × 1080` with `m_MatchWidthOrHeight: 0.5`, and the root frame carries `SafeAreaAdapter`.
- **Prefab-first is honoured again.** The panel's geometry lives in the prefab; the only values left in `FitBackdropToScreen` / `ResetBackdropToArt` are `0.5f` (the painted split, named `AuthoredSplit`) and a `0.9999f` span epsilon. §2.B's ban on "manual pixel coordinates in C#" holds.
- **The change reuses the game's own art instead of inventing shapes.** Confirm and both Back buttons now draw `TA_2D_Btn_Gold_Ready` / `TA_2D_Btn_Bronze_Pressed` — the same painted plates the roster uses — after D-24 retired a generated vector pill. Back sits top-right at 21 units on both screens, so the two screens agree.
- **`Bleed` is the one asset in this change sized deliberately for mobile:** 688 × 387 at **16 KB**, because detail behind a heavy blur is wasted memory (D-20). That is the instinct Finding #2 asks for on the backdrop.
- **The disabled Confirm was already caught and fixed once** (D-21, AC-31 asserts its label grayscale > 0.45). Finding #1 is the same class of defect on the control next to it — worth noting that the mechanism to fix it already exists in this prefab.

---

## Design-System Drift

**The sprite-atlas convention exists but is empty, and the loose textures do not carry the settings it does.**

- `Assets/UI/Atlases/UI-Cards.spriteatlas` is set up correctly: `m_Tag: UI-Cards`, padding 4, max size 2048, and an **Android override with `m_TextureFormat: 53` (ASTC)** at `:37-45`.
- But `m_PackedSprites: []` with no `packables` list — it packs nothing.
- Meanwhile 0 of 60 UI textures under `Resources/UI/` declare an Android override of their own.

So the project has the right answer written down in one file and applied in none. Unity's guidance is explicit that a Sprite Atlas is preferred over individual sprites and that packing into one texture lets Unity issue fewer draw calls. **The atlas should change, not the component files** — adding `Assets/Resources/UI/CharacterSelect` and `Assets/Resources/UI/Login` as folder packables would atlas the whole pre-game UI and give every sprite the ASTC settings in one move. That is a separate ticket; no finding above is graded against any file for it.

---

## Modern Enhancement Ideas

*Optional, never fixes. Grounded with one web search on 2026-11-08: "Unity mobile UI sprite atlas ASTC texture compression best practice 2026 memory". The results were solid Unity guidance but **nothing dated 2026** — treat the section as current practice rather than this year's news, and discount accordingly.*

### Idea #1 — Fill the atlas and let it carry compression for the whole pre-game UI

Rather than adding an Android override per texture (Finding #2's tactical fix, ~60 files), add folder packables to the atlas that already exists:

```yaml
# Assets/UI/Atlases/UI-Cards.spriteatlas
    packables:
    - {fileID: 102900000, guid: <Resources/UI/CharacterSelect folder guid>, type: 3}
    - {fileID: 102900000, guid: <Resources/UI/Login folder guid>, type: 3}
```

Every sprite in those folders then inherits the atlas's ASTC Android settings and packs into shared 2048 pages, cutting draw calls on screens that currently issue one per plate, pill and icon. **Migration cost:** one file, incremental — the atlas can take one folder at a time, and sprite references in prefabs do not change, because Unity resolves them through the atlas automatically. Verify afterwards that nothing samples a sprite's `texture` directly, which atlasing would break.

### Idea #2 — Give `PlateButton` the disabled-state contract instead of each prefab

Finding #1 exists because the disabled-label rule lives in a component that has to be remembered per button. Making `PlateButton` a `[RequireComponent(typeof(Button))]` that *defaults* its two label colours to the house pair would mean a new plate button is correct by construction rather than by inspection, which is the same argument D-21 made about checking a plate in its disabled state. **Migration cost:** one script plus the prefabs that already carry it; additive, since the serialized colours stay and simply gain defaults.

### Idea #3 — Reduced-motion and haptics on the two faction halves

The panel currently communicates selection purely by lifting a shade. A short scale or glow on the chosen half, paired with a light haptic (`Handheld.Vibrate` is too blunt; Unity 6's `Haptics` or a thin platform wrapper), would make the choice feel committed on a phone where there is no hover state to telegraph it. Any such motion should check `prefers-reduced-motion` equivalents — on mobile that means respecting the OS "Reduce Motion" setting via a project toggle, since Unity does not surface it directly. **Migration cost:** one component on the panel; purely additive and skippable.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings, and after fix pass v1.1 **no graded finding is open at all** — both MEDIUMs are closed, each by a regression test that failed first.

Still outstanding, neither of them a finding against this ticket:

- **The empty sprite atlas** (Design-System Drift) — a separate ticket. Filling it would also give the other 59 UI textures the Android/ASTC settings the backdrop now has.
- **MT-03**, the notched-device walk, recorded in spec §12 as not gating this ticket.

The backdrop's new ASTC setting is invisible in the Editor: it **needs a clean APK/AAB rebuild** to take effect (`shaiya-mobile.yml` warnings).

<!-- Run history -->
- v1 — 2026-11-08 — initial — APPROVED WITH COMMENTS
- v1.1 — 2026-11-08 — fix pass by /webkit-fix: #1 and #2 fixed, #2 as an equivalent change; enhancement ideas not applied — APPROVED (after fix pass v1.1)
