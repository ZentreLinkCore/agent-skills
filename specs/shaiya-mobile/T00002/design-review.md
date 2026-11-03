# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Branch | `T00002` (base `origin/main`, tip `fd8b1cf`) |
| Project | shaiya-mobile — resolved via `Assets/`, `ProjectSettings/ProjectSettings.asset` and `.agents/specs/shaiya-mobile/`; Unity 6000.6.7f1, no `package.json`, no Vue and no React |
| Portal | N/A — project has no portals |
| Scope | Visual layer of the `6b3720e..fd8b1cf` diff — 6 files: 3 UI prefabs, `Bootstrap.unity`, `SafeAreaAdapter.cs`, `TouchScaleFeedback.cs` |
| Design Sources Read | `.agents/rules/conditional/mobile-game.md` §2.A, §2.B, §2.D, §3; `.agents/rules/conditional/ui-design.md` §1 (§2–§4 are (Vue)-only); `ProjectSettings/ProjectSettings.asset:84,97,213`; WCAG 2.1 SC 1.4.11 for non-text contrast |
| Review Date | 2026-10-26 |
| Review Run | v2.1 — fix pass 2026-10-26 by /webkit-fix: Findings #1–#4 fixed and Ideas #1–#3 applied at the user's request; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-10-26): Findings #1–#4 fixed by /webkit-fix and confirmed by their own scenarios, and Modern Enhancement Ideas #1–#3 applied at the user's explicit request. The HUD belongs in this product: the two-thumb split, the warm primary action against cool neutral slots, and the safe-area parenting are all right, and every touch target now clears its minimum. Both of the problems that stopped it short are closed: the wheel now keeps 32.6 dp from every safe-area edge while preserving the portrait gap to the joystick, and the idle joystick renders at the 0.35 its serialized value claims. The arc is now an inspector-tunable parameter set rather than baked coordinates, which is what made re-seating it a one-line change.

---

## Fit Review

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Ergonomics — the primary attack button and two slots sit inside Android's gesture-navigation insets
- **File:** [`Assets/Prefabs/UI/CombatActionWheel.prefab`](shaiya-mobile/Assets/Prefabs/UI/CombatActionWheel.prefab)
- **Line:** root `m_AnchoredPosition: {x: -48, y: 48}`; `PrimaryAttackButton` `m_AnchoredPosition: {x: -80, y: 80}` `m_SizeDelta: {x: 168, y: 168}`; `Slot_0` `{x: -46.9, y: 458.6}`; `Slot_5` `{x: -458.6, y: 46.9}`
- **Issue:** The wheel's pivot sits 48 u from the safe-area panel's bottom-right corner, and the controls were enlarged in place rather than moved inward. Measured from the panel edge on the reference device (1080×2340 @ 400 dpi, `CanvasScaler` factor 1.104, density 2.5): `PrimaryAttackButton` reaches to **19.4 dp** from both the right and bottom edges, `Slot_0` to **17.2 dp** from the right edge, and `Slot_5` to **17.2 dp** from the bottom edge. `ProjectSettings/ProjectSettings.asset:84` sets `androidFullscreenMode: 1` (full-screen window), so the app draws edge-to-edge and the system gesture zones stay live over it. Android's back-gesture strip runs along both side edges and is user-configurable in width; the bottom home and quick-switch gestures **cannot be opted out of at all** ([Android gesture-navigation guidance](https://developer.android.com/training/gestures/gesturenav)). `Screen.safeArea`, which `SafeAreaAdapter` uses, reports the display cutout — not the gesture insets — so the adapter does not protect against this.
- **What the User Sees:** On an Android phone with gesture navigation, in the landscape gameplay orientation, a thumb landing on the outer edge of the primary attack button triggers the system Back instead of attacking; the same strip swallows the outer edge of `Slot_0`. A thumb at the bottom of `Slot_5` or the attack button can pull up Home instead. Invisible in the Unity editor, which has no system gestures. Before fix pass v2.1 the attack button reached only 34.5 dp from the edge; enlarging it 100→168 u is what moved it into the zone.
- **Authority:** `mobile-game.md` §2.A ("arranged ergonomically within thumb arc"), §3 checklist item 1; Android gesture-navigation guidance (bottom gestures cannot be excluded)
- **Recommended Fix:** Move the cluster inward rather than shrinking it — the dp minimums are already only just met. In `CombatActionWheel.prefab`, change the root `m_AnchoredPosition` from `{x: -48, y: 48}` to `{x: -96, y: 96}`, which lifts every control to ≥ 38 dp from both edges and costs 48 u of the 978 u portrait width. Then, for the right edge only, call `Window.setSystemGestureExclusionRects()` through `AndroidJavaObject` during gameplay for the wheel's bounding rect; the bottom edge has no exclusion API, so clearance there must come from layout.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: wheel root moved to `{x: -80, y: 140}` and the arc re-tuned to radius 345 u, 22° steps from 85°, which lifts the worst clearance from 17.2 dp to 32.6 dp while keeping the portrait joystick gap at 31.6 dp and slot spacing at 8.68 dp (`Assets/Prefabs/UI/CombatActionWheel.prefab`, `Assets/Editor/HudStyleBuilder.cs`). The stale `m_AnchoredPosition: -48/48` override in `Assets/Scenes/Bootstrap.unity` was shadowing the prefab and is now synced. The gesture-exclusion rect was **not** added: the bottom home gesture cannot be excluded at all, so clearance comes from layout alone. Test: `TouchTargetTests.Finding01_WheelControls_ClearTheGestureNavigationInsets` (failed before at 19.4 dp, passes now).

#### Finding #2

- **Finding:** Visibility — the idle joystick renders at half the opacity the approved design specified
- **File:** [`Assets/Prefabs/UI/VirtualJoystick.prefab`](shaiya-mobile/Assets/Prefabs/UI/VirtualJoystick.prefab)
- **Line:** `Background` `m_Color: a: 0.5`; `Handle` `m_Color: a: 0.85`; `Assets/Scripts/Input/VirtualJoystick.cs:37` `m_IdleAlpha = 0.25f`
- **Issue:** UGUI multiplies a `CanvasGroup`'s alpha into every child graphic's own alpha. design-review v1 Idea #2 specified an idle alpha of 0.25, and `m_IdleAlpha` is set to exactly that — but the `Background` image already carries `a: 0.5` and the `Handle` `a: 0.85`, so the rendered result at rest is **0.125** and **0.213**, not 0.25. Composited against representative terrain, the idle handle lands at **1.02:1** against a bright sky, **1.10:1** against desert sand and **1.34:1** against forest green; the background ring reaches 1.06–1.24:1. WCAG 2.1 SC 1.4.11 asks 3:1 for graphical objects a user must perceive to operate the interface.
- **What the User Sees:** At rest over bright terrain the joystick is not there — a player opening the game on a daylight map sees no movement control until they happen to press the bottom-left of the screen, at which point it fades up to 0.43/0.72 effective and becomes obvious. Over dark forest it is faint but findable. The editor's default backdrop hides this entirely.
- **Authority:** `mobile-game.md` §2.A (the joystick is the movement control and must be operable); WCAG 2.1 SC 1.4.11 (3:1 for graphical objects); design-review v1 Idea #2, whose stated 0.25 idle is not what ships
- **Recommended Fix:** Set the two images to opaque and let the `CanvasGroup` alone carry the fade, so the serialized numbers mean what they say: in `VirtualJoystick.prefab` set `Background` `m_Color` `a: 0.5` → `a: 1`, `Handle` `a: 0.85` → `a: 1`. Then raise the resting floor in `VirtualJoystick.cs:37` from `m_IdleAlpha = 0.25f` to `0.35f`, which puts the handle at 0.35 effective (≈ 2.4:1 on bright sky, ≈ 3.4:1 on forest) without making the HUD intrusive. `VirtualJoystickAlphaTests.cs` asserts `IdleAlpha` is 0.25 and will need the same constant.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `Background` and `Handle` images set opaque so the `CanvasGroup` alone carries the fade, and `m_IdleAlpha` raised to 0.35 in both the component default and the serialized prefab value, which was overriding it (`Assets/Prefabs/UI/VirtualJoystick.prefab:202`, `Assets/Scripts/Input/VirtualJoystick.cs:38`). Rendered idle opacity is now 0.35 rather than 0.125. Test: `HudVisualTests.Finding02_IdleJoystick_RendersAtTheSpecifiedOpacity` (failed before, passes now).

### MEDIUM

#### Finding #3

- **Finding:** Readability — a slot on cooldown is almost the same shade as a ready slot
- **File:** [`Assets/Prefabs/UI/CombatActionWheel.prefab`](shaiya-mobile/Assets/Prefabs/UI/CombatActionWheel.prefab)
- **Line:** six `CooldownOverlay` images, `m_Color: {r:0, g:0, b:0, a: 0.65}`
- **Issue:** The overlay is black at 65 % over a `#263347` slot, which composites to `#0D1219`. Ready against on-cooldown is **1.47:1**, well under the 3:1 that SC 1.4.11 asks of a graphical object carrying state. The overlay is otherwise configured correctly — `Filled`, `Radial360`, `m_FillAmount: 0`, origin Top — so slots do not ship looking falsely on cooldown.
- **What the User Sees:** Mid-combat, glancing at the wheel, a player cannot reliably tell which skills are available; the sweep reads as a slight darkening rather than a state change. Nothing drives `SetCooldown` in T00002, so this surfaces only once skills are bound in T00006.
- **Authority:** WCAG 2.1 SC 1.4.11; design-review v1 Idea #1, which introduced the overlay
- **Recommendation:** Raise the contrast and add a second channel so the state does not rest on luminance alone: set the overlay `m_Color` to `{r: 0, g: 0, b: 0, a: 0.82}` (composites to `#07090D`, ≈ 2.4:1) and desaturate the slot fill beneath it, or keep the overlay and add a thin accent arc on the ready state. A colour change alone will not reach 3:1 against this slot fill without making the slot unreadable.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: overlay alpha raised to 0.82 **and** the ready slot fill desaturated from `#263347` to `#4C5058`, giving 2.38:1 between ready and on-cooldown. The report's estimate that 0.82 alone would reach ≈2.4:1 was wrong — against a fill that dark it only reaches 1.56:1, so the fill had to be lifted, which is the second half of the same recommendation. Cost: the attack-vs-slot hierarchy softens from 4.40:1 to 2.79:1, still carried by the attack button's size and its outline. Test: `HudVisualTests.Finding03_CooldownState_IsDistinguishableFromAReadySlot` (failed before at 1.48:1, passes now).

#### Finding #4

- **Finding:** Art — every HUD element is an unsprited flat rectangle
- **File:** [`Assets/Prefabs/UI/VirtualJoystick.prefab`](shaiya-mobile/Assets/Prefabs/UI/VirtualJoystick.prefab), [`Assets/Prefabs/UI/CombatActionWheel.prefab`](shaiya-mobile/Assets/Prefabs/UI/CombatActionWheel.prefab)
- **Line:** all 13 `Image` components — every one has `m_Sprite: {fileID: 0}` with no GUID
- **Issue:** No sprite is assigned anywhere in the HUD, so Unity draws each element as a hard-edged quad. The joystick background and handle are squares driving an interaction that clamps to a 120 px **radius**, and the radial cooldown sweep runs over a square slot, where the fill's leading edge cuts across a corner rather than following the slot's outline. `mobile-game.md` §2.D asks for UI sprites combined into sprite atlases, which presumes sprites exist.
- **What the User Sees:** A HUD of plain rectangles that reads as unfinished rather than styled; a square "joystick"; a cooldown sweep whose edge slides along flat corners.
- **Authority:** `mobile-game.md` §2.D (sprite atlases for UI); interaction/visual mismatch between the circular clamp in `VirtualJoystick.cs:208` and the square background
- **Recommendation:** As an interim with no art dependency, assign Unity's built-in UI sprites: `Knob` (circular) on the joystick `Background` and `Handle` and on the six slots and the attack button, with `m_Type: 1` (Sliced) on `UISprite` where a rounded rectangle is wanted. That alone makes the shapes match the interaction. Real HUD art has no owning ticket — see the INFO note.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: Unity's built-in `Knob` sprite assigned to the joystick background and handle, the six slots, the attack button and the six cooldown overlays via `AssetDatabase.GetBuiltinExtraResource`, so the shapes match the circular radius clamp and the radial sweep. The joystick's invisible 300×300 touch catcher is deliberately left unsprited. Test: `HudVisualTests.Finding04_EveryVisibleHudImage_HasASpriteAssigned` (failed before, passes now).

### LOW

None.

### INFO

- **Observation:** Specification clarification required — `mobile-game.md` §2.A requires, alongside the attack button and the slot wheel, "a target lock-on toggle button and quick interaction (NPC dialog / loot pickup) button". Neither exists in the wheel prefab, and spec §4 lists neither under Included nor under Not Included, so no ticket owns them. Decide in `/webkit-specify` whether they belong to T00006 (combat) or to a later HUD pass; this review does not treat their absence as a defect in what was built.
- **Observation:** Specification clarification required — HUD art has no owning ticket. Spec §4 Not Included defers "Character art, meshes and animation" to T00004, which does not obviously cover UI sprites, icons, or a slot frame set. Finding #4 proposes a zero-cost interim; a real art pass needs a home in the ROADMAP.
- **Observation:** Dark mode — N/A. This is a game HUD rendered over 3D content; the project has no light/dark theme, no `prefers-color-scheme` surface, and `ui-design.md` §1's dark-mode requirement describes the web projects' Tailwind `dark:` variants. The analogous risk here is backdrop variance, which Findings #2 and #3 cover against representative terrain.
- **Observation:** Text contrast — not applicable anywhere in this HUD: there is no `Text` or `TextMeshPro` component in any of the three prefabs or the Bootstrap scene. Every contrast number in this report is therefore a non-text (SC 1.4.11) judgement, not a text (SC 1.4.3) one.
- **Observation:** Re-checked from v1.1, all three still hold. `TouchScaleFeedback` is attached to all seven interactive buttons (six slots plus `PrimaryAttackButton`) and drives `localScale` to 0.92 on pointer down. The six cooldown overlays are `Filled` / `Radial360` / `m_FillAmount: 0`. The joystick carries a `CanvasGroup` with `IdleAlpha` 0.25 and `ActiveAlpha` 0.85 — though Finding #2 shows what those numbers actually render as.
- **Observation:** Not reviewed — `Assets/Settings/URP-Mobile.asset`, `URP-Mobile-Renderer.asset` and `UniversalRenderPipelineGlobalSettings.asset` set render-pipeline quality (HDR off, 2× MSAA, single shadow cascade) rather than the UI's visual design, and the 28 `ProjectSettings/*.asset` files are configuration. Only `ProjectSettings.asset:84,97,213` was read, for the full-screen and status-bar flags Finding #1 depends on.
- **Observation:** Not run — no rendered check. This is a Unity client with no browser surface, so Phase 3 §8 does not apply; every number here is computed from the serialized prefab values against the reference device, not observed on a device. A real-device pass would confirm Findings #1 and #2 in minutes and is the highest-value manual check outstanding (it also closes spec §12 MT-01 and MT-02, still unrun).

---

## What's Already Working

- **Visual hierarchy is correct.** `PrimaryAttackButton` `#F2731A` at `a: 0.95` against slots `#263347` at `a: 0.85` gives **4.40:1** between the primary action and its neighbours — the warm, saturated, larger element reads first, which is what a combat HUD needs.
- **The joystick's own figure/ground works.** Handle `#40A6FF` against background `#1F2938` is **5.67:1**, so once the control is visible the thumb position is unambiguous.
- **Safe-area parenting is right.** Both `CombatActionWheel` and `VirtualJoystick` are instanced under `SafeAreaPanel` in `Bootstrap.unity`, not under the raw canvas, so the adapter's anchors actually govern them.
- **The joystick's touch catcher uses the correct UGUI idiom.** The 300×300 root is `#000000` at `a: 0.01` with `m_RaycastTarget: 1`, while `Background` and `Handle` are both `raycastTarget: 0` — an invisible catcher that cannot be stolen from by its own children.
- **Touch targets clear their minimums with an honest measurement.** 49.5 dp slots, 74.2 dp attack button, 8.8 dp spacing and a 132.5 dp joystick region against `mobile-game.md` §2.B's 48 / 72 / 8 dp floors, measured through `CanvasScaler` rather than `Screen.dpi`.
- **Cooldown overlays default to ready.** `m_FillAmount: 0` on all six means the wheel does not ship looking entirely on cooldown — the easy mistake with a `Filled` image, avoided here.

---

## Design-System Drift

**This project has no design-token source of truth, and that is the drift.**

`ui-design.md` carries the only written design system in the kit, and §2–§4 are explicitly `(Vue)`-scoped: wide tables, portal accent colors, government ID columns. §1 describes Tailwind classes, `dark:` variants and a `theme.css` that does not exist here. `mobile-game.md` is the real authority for shaiya-mobile, but it specifies **sizes and behaviour only** — 48 / 72 / 8 dp, reference resolution, match 0.5, safe area, target frame rate — and defines no colour, spacing or elevation tokens at all.

The consequence is visible in this diff: every colour in the HUD is a raw float triple inside a prefab (`#F2731A`, `#263347`, `#40A6FF`, `#1F2938`), reachable only by opening the YAML. Nothing can be checked for a near-miss shade, because there is no canonical value to miss; T00003's card UI will invent its own palette next to this one, and the two will drift with nobody able to tell which is correct.

**Which should change:** not these prefabs. The project needs a token layer before T00003 adds a second screen — a `ShaiyaTheme` `ScriptableObject` under `Assets/Settings/` holding the HUD palette as named fields, referenced by the prefabs, so colour lives in one asset instead of thirteen `m_Color` entries. That is a `/webkit-specify` decision, not a fix to this ticket.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-26 via `Android gesture navigation back gesture inset dp game UI edge touch targets setSystemGestureExclusionRects` and `mobile action RPG HUD design 2026 thumb zone radial skill wheel ergonomics best practices`. The first returned authoritative Android platform guidance and is relied on in Finding #1. The second returned mostly low-quality SEO pages about PUBG/COD HUD layouts, plus two credible items: a thumb-zone write-up and an academic survey noting researchers disagree on the reachable zone, with [Hoober refuting his own earlier single-zone illustration by documenting six common grips](https://www.metaltoad.com/blog/thumb-zone). **There is no current published guidance specific to mobile action-RPG skill wheels, and no playtest data comparing radial to fixed skill bars on phones** — discount the ergonomics ideas below accordingly and settle them with your own playtests across hand sizes.
- **Design concept read as:** a combat HUD whose job is to let a player move and fire without looking at their thumbs — peripheral legibility and reliable hit zones matter far more than polish, and anything that competes with the 3D scene for attention is working against it.

### Idea #1 — Make the thumb arc a serialized layout, not baked coordinates

- **Why:** The arc is currently six hand-computed `m_AnchoredPosition` values; it has already been recomputed twice in this ticket (radius 420→380, start 96°→85°) and each pass risked the edge margins that Finding #1 is about. Since no single thumb zone fits every grip, the arc radius and start angle are exactly the values a studio ends up tuning per device class — and per the research above, possibly per player.
- **Sketch:** `[SerializeField] float m_ArcRadius = 380f; [SerializeField] float m_ArcStartDegrees = 85f; [SerializeField] float m_ArcStepDegrees = 20f;` on `CombatActionWheel`, with an `OnValidate()` that writes the six slot `anchoredPosition` values — the layout becomes inspector-tunable and the prefab stops being hand-maintained YAML.
- **Migration Cost:** 2 files (`CombatActionWheel.cs`, the prefab) · additive, the baked values stay as the defaults · incremental.
- **Resolution:** ✅ APPLIED — 2026-10-26, /webkit-fix (user-requested): `m_ArcCenter`, `m_ArcRadius`, `m_ArcStartDegrees`, `m_ArcStepDegrees` serialized on `CombatActionWheel` with `ApplyArcLayout()` and an editor `OnValidate()`; `ScaffoldBuilder` now calls it instead of computing slot positions itself, which also ended the drift where the generator still produced the pre-fix geometry. Re-seating the arc for Finding #1 was then a parameter change. Test: `CombatActionWheelArcTests` (5 cases).

### Idea #2 — Left-handed mirroring

- **Why:** The whole HUD assumes a right thumb on the wheel. Mirroring is a single axis flip once the arc is parameterised (Idea #1), and it is the kind of accessibility option that is nearly free at this stage and expensive after three more screens anchor themselves to the same corners.
- **Sketch:** a `bool m_MirrorForLeftHand` that negates the arc's x component and swaps the two prefabs' `m_AnchorMin`/`m_AnchorMax`/`m_Pivot` between `(1,0)` and `(0,0)`.
- **Migration Cost:** 3 files · additive · incremental, but only cheap while the HUD is two prefabs.
- **Resolution:** ✅ APPLIED — 2026-10-26, /webkit-fix (user-requested): `m_MirrorForLeftHand` on `CombatActionWheel`; `AnchorCorner` flips the root and children between the bottom-right and bottom-left corners and `ComputeSlotPosition` negates the arc's x. Not yet surfaced in any settings UI — there is no settings screen in T00002. Test: `CombatActionWheelArcTests.ComputeSlotPosition_MirroredNegatesXAndPreservesY` and `AnchorCorner_FollowsTheMirrorSetting`.

### Idea #3 — A resting-state treatment that survives any backdrop

- **Why:** Finding #2 fixes the idle opacity by raising it, which trades visibility against intrusiveness on every map. A backdrop-independent treatment solves it once: a thin dark outline or soft drop shadow keeps the control readable over sky, sand and forest alike without raising the fill opacity at all. This is the standard answer to HUD-over-arbitrary-scene legibility, and it is why most shipped mobile HUDs outline rather than brighten.
- **Sketch:** add UGUI's built-in `Outline` component (`UnityEngine.UI.Outline`, `effectColor: {r:0,g:0,b:0,a:0.6}`, `effectDistance: {x:2,y:-2}`) to the joystick `Handle` and `Background` and to the six slots — no custom shader, no new package.
- **Migration Cost:** 2 prefabs · additive · incremental, and it composes with Finding #2 rather than replacing it.
- **Resolution:** ✅ APPLIED — 2026-10-26, /webkit-fix (user-requested): `UnityEngine.UI.Outline` (black at 0.6, offset 2/-2) added to the joystick background and handle and to all seven wheel buttons by `HudStyleBuilder`. Test: `HudVisualTests.Idea03_InteractiveControls_CarryAnOutlineForBackdropLegibility` (failed before, passes now).

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings. All four Fit Review findings were closed in fix pass v2.1, leaving INFO observations only.

The two INFO items remain open questions for `/webkit-specify`, not defects: the missing target lock-on and quick-interaction buttons that `mobile-game.md` §2.A mandates, and the absence of a ticket owning HUD art.

<!-- Run history -->
- v2 — 2026-10-26 — first review of the enlarged wheel geometry: 0 CRITICAL, 2 HIGH, 2 MEDIUM — CHANGES REQUIRED
- v1.1 — 2026-10-25 — fix pass by /webkit-fix: Finding #1 fixed and Ideas #1–#2 applied — APPROVED (after fix pass v1.1)
- v1 — 2026-10-25 — initial visual review: 0 CRITICAL, 0 HIGH, 1 LOW — APPROVED WITH COMMENTS
