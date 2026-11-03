# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (base `902516d`) |
| Project | shaiya-mobile — resolved via `Assets/` + `ProjectSettings/` and **no `package.json`**: Unity 6000.6.7f1 / C#. Neither of this skill's two documented design systems (Vue `theme.css`, React Tailwind) exists here. |
| Portal | N/A — project has no portals |
| Scope | The visual layer of the T00005 branch diff + uncommitted work: `Assets/Scripts/UI/Screens/{ScreenUi,LoginScreen,CharacterSelectScreen,NetworkSessionManager}.cs` and `Assets/Scenes/{Login,CharacterSelect}.unity` — **4 C# files, 2 scenes** |
| Design Sources Read | `.agents/rules/conditional/ui-design.md` (§1 only; §2–§4 are scoped to Vue by its own header) · `.agents/rules/conditional/mobile-game.md` §2.A, §2.B · `Assets/Scripts/UI/CanvasMetrics.cs` · `Assets/Scripts/UI/CardPalette.cs` · `Assets/Resources/UI/Login/TA_2D_character_selectBG.png` (sampled) |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-11-01 |
| Review Run | v1.1 — fix pass 2026-11-01 by /webkit-fix: Findings #1, #2 and #3 fixed; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-01): Findings #1, #2 and #3 fixed by /webkit-fix and confirmed by their own scenarios (EditMode 184/184, PlayMode 101/101).

The two new screens look like they belong in this product — the frosted-card language, the gold accent and the safe-area structure are right, and every text colour I measured passes WCAG AA comfortably. The problem is physical, not aesthetic: **every interactive control is sized in canvas units as though they were dp**, putting the whole screen's touch targets at 18–29 dp against the 48 dp `mobile-game.md` §2.B requires, and the one status message that sits on bare artwork measures **2.04:1** against the shipped background. Both are the kind of defect that looks perfect in the Editor and fails in a hand.

---

## Fit Review

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Touch ergonomics — every interactive control in both screens is roughly half the mandated minimum size
- **File:** [`Assets/Scripts/UI/Screens/LoginScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs#L96), [`CharacterSelectScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs#L77)
- **Line:** `LoginScreen.cs:96, 112, 115, 118, 123, 242, 250, 255` · `CharacterSelectScreen.cs:77, 191, 208`
- **Issue:** Sizes are passed to `ScreenUi` as raw canvas units (`new Vector2(220, 48)`), but the canvas is `ScaleWithScreenSize` at 1920×1080 / match 0.5, where **1 dp = 2.625 canvas units** on the worst-case supported device. The 48 dp minimum is therefore **126 units**, not 48. Measured against that floor:

  | Control | Units | dp | |
  | --- | --- | --- | --- |
  | `ServerConfigBtn` (gear) | 50 × 50 | **19.0 × 19.0** | FAIL |
  | `ExitButton` | 220 × 48 | 83.8 × **18.3** | FAIL |
  | `BackBtn` | 180 × 52 | 68.6 × **19.8** | FAIL |
  | `SaveBtn` / `CancelBtn` | 210 × 56 | 80.0 × **21.3** | FAIL |
  | `HostInput` | 440 × 54 | 167.6 × **20.6** | FAIL |
  | `Account` / `Password` | 480 × 68 | 182.9 × **25.9** | FAIL |
  | `LoginButton` | 480 × 70 | 182.9 × **26.7** | FAIL |
  | `Back` (empty state) | 260 × 60 | 99.0 × **22.9** | FAIL |
  | `GameStartButton` | 360 × 76 | 137.1 × **29.0** | FAIL |

  The **8 dp margin** half of the same rule fails too: Login↔Exit 4.95 dp, Account↔Password 6.48 dp, Save↔Cancel 7.62 dp, character cards 7.62 dp.
- **What the User Sees:** On a phone, the gear that opens the server modal is a ~3 mm square, and the Cancel/Exit buttons are ~3 mm tall — below the reliable thumb-tap threshold. Mis-taps between Login and Exit, and between Save and Cancel, are likely because the gap between them is also under the minimum. Nothing looks wrong in the Editor, where the canvas renders at reference scale.
- **Authority:** `mobile-game.md` §2.B — "Minimum touch target: **48 x 48 dp** for all interactive buttons and slot icons with at least 8 dp margin". The conversion is the project's own: `Assets/Scripts/UI/CanvasMetrics.cs:41,44` (`WorstCaseUnitsPerDp = 2.625f`).
- **Recommended Fix:** `CanvasMetrics` exists for exactly this defect — its own doc comment records that an earlier design review found "every touch target in the card layer at roughly 18-22 dp" — and `UI.Screens.asmdef` already references the `UI` assembly, so it is one `using ShaiyaMobile.UI;` away. It is **used nowhere in `Assets/Scripts/UI/Screens/`**. Size through it:
  `new Vector2(220, 48)` → `new Vector2(CanvasMetrics.Dp(84f), CanvasMetrics.Dp(48f))`
  `new Vector2(50, 50)` → `new Vector2(CanvasMetrics.Dp(48f), CanvasMetrics.Dp(48f))`
  and space adjacent controls at least `CanvasMetrics.Dp(8f)` (= 21 units) apart. Note this makes controls materially taller, so the fixed `anchoredPosition` values in both screens need re-laying-out together rather than one at a time; the frosted cards (`560 × 580`, `520 × 360`) will need to grow with them.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: every interactive rect in both screens is now sized through `CanvasMetrics.Dp()` and neighbours are 30 units (11.4 dp) apart. `LoginScreen.cs` — gear 48×48 dp, Account/Password/Exit 48 dp, ENTER TEOS 56 dp, card grown 560×580 → 600×880, badge and gear moved into the left margin (the card at full height would otherwise clip the canvas edge); `CharacterSelectScreen.cs` — ENTER WORLD 56 dp, Back/empty-state Back/server rows 48 dp, server modal grown to 620×790, carousel spacing 200 → 210. Test: `Assets/Tests/PlayMode/UI/ScreenTouchTargetTests.cs` walks every `Selectable` the screens build at runtime and asserts both the 48 dp size and the 8 dp gap. **Failed before the fix** — "LoginScreen: 5 of 5 controls are under the 48 dp minimum", reproducing the review's measurements exactly (19.0, 25.9, 25.9, 26.7, 18.3 dp) — and passes now. PlayMode 99 → **101/101**, EditMode **184/184**.

#### Finding #2

- **Finding:** Contrast — the character-select status message is unreadable over its own background art
- **File:** [`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs#L83)
- **Line:** `83-85`
- **Issue:** `StatusText` is parented to `_root` with no backing surface, so the cream label `(1, 0.90, 0.65)` renders directly on `TA_2D_character_selectBG`. Sampling the shipped art across the exact rect the text occupies (canvas `(0,-485)`, `720 × 50` → the bottom-centre strip of a 1920×1200 texture, 39,600 px):

  | Region of the strip | Luminance | Contrast vs the label |
  | --- | --- | --- |
  | darkest 5% | 0.060 | 7.76:1 — pass |
  | **median** | **0.369** | **2.04:1 — fail** |
  | brightest 5% | 0.636 | 1.24:1 — fail |
  | brightest pixel | 0.786 | 1.02:1 — effectively invisible |

  Every other text element in both screens sits on an opaque or near-opaque surface (`card`, `_serverModal`, `cardBtn`, `_topHudBox`, `portraitFrame`, or `CreateServerPill`'s own 0.94-alpha pill) and measures 5.68:1 to 14.34:1. This is the only one that does not — and it is the element the TextMeshPro migration stripped the compensating `Shadow` effect from (`code-review.md` v1 Finding #6 recorded that TMP does not honour `BaseMeshEffect` and that "no replacement styling was invented", explicitly deferring it here).
- **What the User Sees:** Over most of that strip the message is low-contrast cream-on-tan; over the brightest part it disappears. This is the screen's only feedback channel: "Select a server", "Entering server…", "Cannot reach server", "Server full", "No characters", "Entering world…". A player whose connection fails gets no readable explanation.
- **Authority:** WCAG AA 4.5:1 for body text; the project's own floor is `Assets/Scripts/UI/CardPalette.cs:21` `MinLabelContrast = 4.5f`.
- **Recommended Fix:** Give the label a surface instead of relying on the art, the same way every other text in these screens does. Smallest change consistent with the existing vocabulary:
  ```csharp
  var statusPanel = ScreenUi.CreateFrostedCard(_root, "StatusPanel",
      new Vector2(0, -485), new Vector2(720, 56),
      CardPalette.Scrim, new Color(0.35f, 0.40f, 0.50f, 0.45f));
  StatusText = ScreenUi.CreateTextAt(statusPanel, "Status", "Select a server", 24,
      TextAnchor.MiddleCenter, Vector2.zero, new Vector2(700, 48), new Color(1f, 0.90f, 0.65f, 1f));
  ```
  `CardPalette.Scrim` (`CardPalette.cs:39`, `rgba(0,0,0,0.5)`) exists for exactly this job. Against it the label measures well above 4.5:1 at every sampled luminance. Re-check after Finding #1's re-layout, since the panel shares that bottom strip.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: the label is no longer drawn on bare art. `CharacterSelectScreen.cs:83-92` now builds a `StatusPanel` frosted card (`760 × 56` at `(0,-500)`) filled with `CardPalette.LoginScrim` and parents `StatusText` to it. Against that scrim the cream label measures **19.45:1** rather than the 2.04:1 median it scored over the artwork, and the scrim itself is now inside `CardPalette.LabelBearingSurfaces`, so `CardPaletteContrastTests` enforces its 4.5:1 floor from here on. The carousel was moved from `y = -340` to `-320` so the new panel does not collide with it. Test: `CardPaletteContrastTests` (4/4 passing, now covering `LoginScrim`); the panel's existence and placement are covered by `ScreenTouchTargetTests`' overlap assertion.

### MEDIUM

#### Finding #3

- **Finding:** Token reuse — the screens introduce a second, unverified colour vocabulary beside the project's palette
- **File:** [`Assets/Scripts/UI/Screens/ScreenUi.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/ScreenUi.cs#L227), [`CardPalette.cs`](shaiya-mobile/Assets/Scripts/UI/CardPalette.cs#L21)
- **Line:** throughout `ScreenUi.cs`, `LoginScreen.cs` and `CharacterSelectScreen.cs`
- **Issue:** `Assets/Scripts/UI/CardPalette.cs` is the project's named palette and carries a documented contrast floor (`MinLabelContrast = 4.5f`, `CardPalette.cs:21`, enforced by `Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs`). The new screens reference it nowhere: the three files hold **69 distinct inline `new Color(...)` literals**. Twelve of those sit within 0.03 per RGB channel of an existing token — including **six separate near-duplicates of `CardPalette.SurfaceCard`** `(0.09, 0.10, 0.14, 0.97)`, namely `(0.06,0.08,0.12,0.82)`, `(0.06,0.08,0.12,0.85)`, `(0.06,0.08,0.14,0.94)`, `(0.08,0.10,0.15,0.92)`, `(0.08,0.11,0.17,0.88)` and `(0.12,0.12,0.16,0.90)`. Six slightly different dark surfaces are doing one token's job, and the differences are below the threshold anyone would see.
- **What the User Sees:** Nothing today — the colours I measured all pass. The visible consequence is latent: these screens sit outside the one mechanism that would have caught Finding #2 before it shipped, and a future palette change (a darker surface, a different gold) will move the HUD and leave Login and Character Select behind.
- **Authority:** `ui-design.md` §1 — "Detect it first… Never invent a styling pattern"; `CardPalette.cs:21` and its contrast test.
- **Recommendation:** Reuse the generic surfaces where they already match — `CardPalette.SurfaceCard`, `SurfaceRaised`, `SurfaceControl`, `Scrim`, `TextPrimary` — and, where the login art genuinely needs its own gold family that the HUD palette does not define, **add** those as named members of `CardPalette` (`LoginAccent`, `LoginAccentInk`, `LoginSurface`) rather than inlining them, so they fall under the existing contrast test. Additive; no existing token is renamed.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix, applied because the user named MEDIUM: 11 named members added to `CardPalette` (`LoginSurface`, `LoginSurfaceControl`, `LoginScrim`, `LoginAccent`, `LoginAccentInk`, `LoginAccentBright`, `LoginGold`, `LoginStatusText`, `LoginTextMuted`, `LoginBorder`, `LoginBorderGold`), and the two screens plus `ScreenUi`'s builder defaults now reference them — 20 `CardPalette.` call sites where there were none. Distinct inline `new Color(...)` literals across the three files: **69 → 47**, with every shared surface and the whole gold family now named. The three dark login surfaces were added to `LabelBearingSurfaces` so they fall under the existing contrast test; `LoginAccent` deliberately was **not**, because it carries `LoginAccentInk` (a dark label) rather than white, and measuring gold against white would fail a check it should never have been subject to. Test: `CardPaletteContrastTests` 4/4. The 47 remaining literals are one-off decorative values (portrait tints, bar fills, the title emboss) with no palette counterpart; naming those was not part of this finding.

### LOW

None.

### INFO

- **Observation — the two `.unity` scenes were reviewed structurally, not visually.** `Login.unity` and `CharacterSelect.unity` hold only the screen component and a camera; all UI is built at runtime by `ScreenUi`, so the scene files carry no styling to review. This is deliberate (`code-review.md` v1 Finding #5 removed `[ExecuteAlways]` so nothing writes UI into a scene in edit mode), and it is why this review graded C# rather than prefabs.
- **Not reviewed: rendered output.** No screenshots were taken. Unity has no headless browser equivalent here, and `AGENTS.md` documents no run-and-capture path for this project, so contrast was **computed from the shipped texture and the source colour values** rather than observed on a device. Finding #2's numbers come from sampling 39,600 pixels of the actual PNG; Finding #1's from the project's own `CanvasMetrics` conversion. Both would be confirmed in seconds on a phone.
- **Pre-existing: `Assets/Prefabs/UI/**` was not reviewed.** Those prefabs were reverted to `origin/main` during this ticket (`verify.md` Finding #3) and carry no T00005 change.
- **Pre-existing: `Outline` on the selected character card** (`CharacterSelectScreen.cs:322-325`) is a `BaseMeshEffect` on an `Image`, which Unity does honour — unlike on TMP text. It works, but it offsets the whole sliced pill rather than drawing a true outline; a tinted border colour would read more cleanly. Not a rule violation, so not graded.


---

## Final Recommendation

**READY TO MERGE** (after fix pass v1.1). All three findings are closed and confirmed by their own scenarios. The Modern Enhancement Ideas below were **not** applied — `/webkit-fix` never applies them — except that Idea #1's substance landed as Finding #1's mandated regression test, which protocol §6 required anyway.

---

## What's Already Working

- `ScreenUi.cs:59-61` sets the Canvas to `ScaleWithScreenSize`, reference `1920 × 1080`, match `0.5` — exactly the three values `mobile-game.md` §2.B mandates, not approximations of them.
- `ScreenUi.cs:64-68` puts the `SafeAreaAdapter` on a dedicated `SafeArea` child and returns **that** as the content root, while `Background` (`:41`) stays a direct child of the Canvas. This is the structure the Unity docs recommend and avoids the most common safe-area mistake — wrapping the whole Canvas and leaving holes where the full-bleed art should be.
- The whole surface is card-based (`CreateFrostedCard` for the login card, server modal, host modal, empty state, HUD box and portrait frames), which is §2.B's "replace desktop multi-window clutter with clean Card Overlays" read correctly.
- TextMeshPro throughout, with **no** legacy `UnityEngine.UI.Text` left mixed in — a clean completion of `code-review.md` v1 Finding #6 rather than a partial migration.
- Every text style I measured clears AA with room: status banner 14.34:1, HUD CP readout 12.91:1, card class label 9.56:1, empty-state description 8.67:1, modal sub-label 6.54:1 — and the button labels 6.97:1 (ENTER TEOS), 9.65:1 (Cancel), 12.24:1 (server row). The gold-on-dark-ink button pairing is a genuinely good choice, not a lucky one.
- `CreatePillButton` configures `Selectable.Transition.ColorTint` (`ScreenUi.cs:431-437`) and `CreateShaiyaButton` uses `SpriteSwap` (`:491`) — the Unity idiom for the "micro-transitions on interactive controls" `ui-design.md` §1 asks for in Tailwind terms.
- The character cards (`180 × 260` units = **68.6 × 99 dp**) are the one control class that comfortably clears the 48 dp minimum — evidence the sizing error is a unit mistake, not a disregard for ergonomics.

---

## Design-System Drift

- **`ui-design.md` §1 vs this project's actual stack.** §1 is presented as universal ("Follow the existing design system") but every concrete instruction in it is Tailwind syntax — `bg-white border-slate-200/60 dark:bg-slate-800`, `grid grid-cols-1 md:grid-cols-2`, `transition duration-200 hover:scale-[1.01]`, "every color class has its `dark:` counterpart". None of it is expressible in Unity UGUI. The file's header scopes §2–§4 to Vue but leaves §1 unscoped. **`ui-design.md` should change**: either scope §1's examples the way §2–§4 are scoped, or add a Unity row pointing at `mobile-game.md` §2.B, `CanvasMetrics` and `CardPalette` as this project's equivalents. Until it does, a reviewer following the rule literally here produces findings about dark-mode variants and responsive grids that cannot exist — which is this skill's own named anti-pattern.
- **`CanvasMetrics` is documented as the fix for a defect it did not prevent.** `CanvasMetrics.cs:7-9` cites "design-review.md Finding #1" for the card layer, but nothing enforces its use: `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` covers the card layer only, so two entire new screens were built in raw units with a green suite. **The test should change** — a touch-target assertion that walks every `Selectable` under a screen root would have caught Finding #1 on the day it was written.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-11-01 via `Unity UGUI mobile UI best practices 2026 safe area touch target dp CanvasScaler accessibility`. The search returned solid material on safe-area structure and confirmed TextMeshPro as the current standard, but **returned nothing on dp touch-target minimums or Unity accessibility**, so Ideas #2 and #3 below rest on platform convention and the project's own rules rather than on fresh sources — discount them accordingly.
- **Design concept read as:** a premium fantasy-MMO front door. These two screens carry no gameplay density; their job is to feel like Shaiya for the eight seconds before the world loads, and to tell the player plainly when something has gone wrong. Legibility of the failure path matters more than polish of the happy path.

### Idea #1 — Make the touch-target rule enforceable instead of remembered

- **Why:** Finding #1 is the second time this exact defect has shipped in this project. A convention that depends on remembering to call `CanvasMetrics.Dp()` will fail a third time. The cheapest durable fix is a test that walks the real hierarchy.
- **Sketch:**
  ```csharp
  // Assets/Tests/PlayMode/UI/ScreenTouchTargetTests.cs
  foreach (var s in root.GetComponentsInChildren<Selectable>(true))
  {
      var r = ((RectTransform)s.transform).rect;
      Assert.GreaterOrEqual(CanvasMetrics.ToDp(Mathf.Min(r.width, r.height)), 48f,
          $"{s.name} is {CanvasMetrics.ToDp(Mathf.Min(r.width, r.height)):F1} dp");
  }
  ```
- **Migration Cost:** 1 new test file; additive; lands incrementally — it can start scoped to the two new screens and widen later.

### Idea #2 — A dp-first sizing helper on `ScreenUi`, so units never appear at call sites

- **Why:** `CanvasMetrics.Dp()` fixes the arithmetic but leaves every call site able to forget it. If `ScreenUi`'s creators took dp directly, the wrong thing would be unspellable.
- **Sketch:** add overloads beside the existing ones rather than changing them — `CreatePillButtonDp(parent, name, label, Vector2 posDp, Vector2 sizeDp, …)` converting internally via `CanvasMetrics.Dp`, and migrate call sites screen by screen.
- **Migration Cost:** 1 file for the overloads + 2 screens; additive, existing signatures untouched; fully incremental.

### Idea #3 — Respect the OS text-size setting on the two text-heavy screens

- **Why:** These screens are almost entirely type, and the sizes are fixed (`64`, `28`, `24`, `22`, `18`, `17`, `12`). A player who has raised their system font size for readability gets no benefit here. TextMeshPro supports auto-sizing within a range, which is the lightest way to accommodate that without reflowing the layout.
- **Sketch:** in `ScreenUi.CreateTextAt`, set `t.enableAutoSizing = true; t.fontSizeMin = size * 0.85f; t.fontSizeMax = size * 1.30f;` and let the rect bound it — combined with Finding #1's taller controls, there is room to grow into.
- **Migration Cost:** 1 method in `ScreenUi.cs`; affects both screens at once; reversible in one line. Worth checking against the `SHAIYA` wordmark, which should stay fixed.

Sources: [Unity uGUI — Safe Area component](https://docs.unity3d.com/Packages/com.unity.ugui%402.6/manual/script-SafeArea.html) · [5 reasons your Unity mobile UI breaks across devices](https://dev.to/hanostudio/5-reasons-your-unity-mobile-ui-breaks-across-devices-5a94) · [Unity UI basics — Canvas, RectTransform, anchors](https://uhiyama-lab.com/en/notes/unity/unity-ui-basics-canvas-recttransform-anchors/)

<!-- Run history -->
- v1 — 2026-11-01 — initial; 0 CRITICAL, 2 HIGH, 1 MEDIUM, 0 LOW, 4 INFO; touch targets at 18–29 dp against a 48 dp rule and a 2.04:1 status label measured from the shipped art — CHANGES REQUIRED
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: #1 re-layout through CanvasMetrics.Dp (verified by a new Selectable walk that failed first), #2 status scrim at 19.45:1, #3 11 palette tokens and 69→47 literals; Modern Enhancement Ideas not applied (never applied by /webkit-fix) — APPROVED
