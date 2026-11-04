# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00016 (shaiya-mobile) — the defect lives in T00005's code. It gets its own ticket because T00005's `investigation.md` holds a different, still-open investigation (prefab and TMP churn, v1.1) |
| Investigation Type | Bug — present since the toggle was introduced in `84a4bdb`; it never rendered correctly in the prefab (production) path |
| Severity | LOW — cosmetic, on the first screen every player sees; the toggle stores nothing, and the defect exists only on the unmerged `T00005` branch |
| Affected Area | Login screen · `UI.Screens` (Remember Me toggle in `LoginScreen.prefab`) · frontend (Unity uGUI prefab asset) |
| Branch Analyzed | `T00005` at `f761ae6` (in sync with `origin/T00005`), committed state and working tree (the uncommitted T00005 editor-first refactor) |
| Investigation Date | 2026-11-04 |
| Investigation Run | v1.1 — fix pass 2026-11-04 by /webkit-fix: §7 steps 1–5 applied on branch `T00005` (working tree); not re-investigated |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

Fix pass v1.1 (2026-11-04): §7 steps 1–5 applied by /webkit-fix and confirmed by their own regression tests (failed before, pass after); see §9.

The Remember Me box and its check have **no sprite** in the Login prefab, so uGUI draws each as a solid white quad. The prefab bake that introduced the toggle (`84a4bdb`) could carry a runtime-drawn sprite only through a `ScreenImageSkin` record. The toggle's two rounded sprites were drawn by `ScreenUi.CreatePillSprite` and assigned through the one `CreatePanelImage` overload that records none, so both serialized as `{fileID: 0}`.

**Fix:** bake those two sprites as assets with the same algorithm and import settings as the 17 existing screen sprites, assign them in `LoginScreen.prefab`, and add a guard test against sliced Images without a sprite. No code change.

---

## 2. Issue Description

- **Reported Symptom:** "Remember Me box renders as white squares" (found by the T00005 editor-first refactor, `T00005/refactor.md` §7).
- **Expected Behavior:** "a gold-bordered rounded box that fills with a gold square when on". That is the component's documented design (`git show 84a4bdb:Assets/Scripts/UI/Screens/LoginScreen.cs`, lines 357–360), drawn as:
  - **Box:** `CreatePillSprite(64, 64, 14, CardPalette.LoginSurfaceControl, CardPalette.LoginBorderGold, 3)`, sliced (lines 373–376);
  - **Check:** `CreatePillSprite(32, 32, 6, CardPalette.LoginGold)`, sliced (lines 378–381).
  
  The T00005 spec is silent on the toggle's appearance (§3 Specification Check).
- **Actual Behavior:**
  - **Off:** a solid white 30 × 30 square sits left of "Remember Me".
  - **On:** a 15 × 15 white square appears inside the white 30 × 30 square, which is indistinguishable from it. The toggle shows **no visible change** when tapped.
- **Steps to Reproduce:**
  1. Open `Assets/Scenes/Login.unity` and enter Play Mode, or load it in a PlayMode test.
  2. Look at the "Remember Me" row under the password field.
  3. Tap the row: nothing visibly changes.
- **Reproduced:** YES. Both layout snapshots of the real Login scene in Play Mode, taken before and after the T00005 refactor, show the same values:

  | Image | sprite | color | rect (canvas units) | type |
  | --- | --- | --- | --- | --- |
  | `Box` | `null` | `1,1,1,1` | `-267.11, -224, 30, 30` | Sliced |
  | `Check` | `null` | `1,1,1,1` | `-259.61, -216.5, 15, 15` | Sliced |

  The asset itself confirms it (§3 H1).
- **Frequency and Reach:** Always, for every player on the Login screen, in every build made from branch `T00005` since `84a4bdb`. `git branch -a --contains 84a4bdb` lists only `T00005` and `origin/T00005`, so no build from `main` is affected.
- **First Seen:** `84a4bdb` ("temp fixed", 2026-11-03). `git log -S "CreateRememberMeToggle"` shows that commit both added the toggle and introduced the prefab bake.

**Error / log excerpt:**

```text
None — no error or warning is logged; the Image renders a flat quad by design when it has no sprite.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | The prefab's Box and Check Images have no sprite | `Assets/Prefabs/UI/Login/LoginScreen.prefab:121` and `:1880`: `m_Sprite: {fileID: 0}`, `m_Color` white, `m_Type: 1` (Sliced). The committed prefab (`git show HEAD:Assets/Prefabs/UI/Screens/LoginScreen.prefab`) has the same values, with no `ScreenImageSkin` on either object. Play-mode snapshots: `sprite=null` (§2) | Confirmed |
| H2 | A runtime script overwrites the sprite or the colour | No script references `Box` or `Check`. `rememberMeToggle` is only declared and exposed (`Assets/Scripts/UI/Screens/LoginScreen.cs:25`, `:51`). `Toggle` only cross-fades its `graphic` alpha (`Library/PackageCache/com.unity.ugui@eb824e41fbc7/Runtime/UGUI/UI/Core/Toggle.cs:297-307`) and colour-tints its target | Ruled out |
| H3 | A sprite asset is referenced but missing (deleted asset, broken GUID) | A broken reference serializes a non-zero `fileID` with a `guid`; here the value is `{fileID: 0}`, never assigned | Ruled out |
| H4 | The uncommitted T00005 editor-first refactor introduced it | The committed prefab (H1) and the pre-refactor Play-mode snapshot show the same missing sprites; the refactor preserved them deliberately (`T00005/refactor.md` §7) | Ruled out |
| H5 | The prefab bake dropped runtime-made sprites that had no `ScreenImageSkin` record | `84a4bdb` `Assets/Editor/ScreenPrefabBuilder.cs:25-28` documents that every screen sprite is made at runtime, "so neither serializes", and `ScreenImageSkin` "records which sprite each authored Image wants". `SaveAsPrefabAsset` (`:253`) wrote the rest as empty references. Across all 12 screen prefabs, `Box` and `Check` are the only sliced Images without a sprite, and no override nulls one (scan of `Assets/Prefabs/UI/{Common,Login,CharacterSelect}/*.prefab`) | Confirmed |
| H6 | `CreateRememberMeToggle` assigned its sprites through a path that records no skin | `84a4bdb` `LoginScreen.cs:373-381` passes `ScreenUi.CreatePillSprite(...)` to `CreatePanelImage(Transform, string, Sprite?, …)` (`ScreenUi.cs:331-353`), which sets `img.sprite` and attaches nothing. The `string` overload (`ScreenUi.cs:321-329`) calls `ScreenImageSkin.AttachResource` (`:327`), and every other pill factory calls `ScreenImageSkin.AttachPill` (`:305`, `:429`, `:492`, `:550`, `:661`) | Confirmed |

### Root Cause

In `84a4bdb`, the Login screen was baked into a prefab from its C# builder. A runtime-drawn sprite survived the bake only if its Image carried a `ScreenImageSkin` record, which `ScreenImageSkin` used on `Awake` to redraw it.

`LoginScreen.CreateRememberMeToggle` drew the box and check sprites with `ScreenUi.CreatePillSprite` and assigned them through `ScreenUi.CreatePanelImage(…, Sprite?, …)`, the only image factory that attaches no record. `PrefabUtility.SaveAsPrefabAsset` therefore saved both `m_Sprite` references as `{fileID: 0}`, and at runtime nothing restored them.

Nothing in the tests noticed:

- **At HEAD:**
  - `ScreenPrefabRuntimeTests.AssertSpritesRestored` checked only Images that carried a skin (`git show HEAD:Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs:194`).
  - The flow and touch tests built the screen through the code fallback, where the sprites existed.
- **Today:**
  - `ScreenPrefabTests.TheScreensArt_IsHeldAsSpriteAssets` counts only Images that have a sprite.
  - `TheLoginPrefab_ShowsTheAuthoredArtAndLayout_Unchanged` compares against the (empty) authored value.

### Evidence

- `git show 84a4bdb:Assets/Scripts/UI/Screens/LoginScreen.cs`, lines 373–381: box and check drawn with `CreatePillSprite` and handed to the `Sprite` overload.
- `git show 84a4bdb:Assets/Scripts/UI/Screens/ScreenUi.cs`, lines 331–353: the `Sprite` overload sets `img.sprite = sprite` and attaches no `ScreenImageSkin`. Lines 321–329 (the `string` overload) do attach one (`:327`).
- `git show 84a4bdb:Assets/Editor/ScreenPrefabBuilder.cs`, lines 25–28 and 253: runtime sprites "never serialize"; only skin-recorded Images are restored; the prefab is written with `SaveAsPrefabAsset`.
- [`Assets/Prefabs/UI/Login/LoginScreen.prefab:121`](../../../../shaiya-mobile/Assets/Prefabs/UI/Login/LoginScreen.prefab#L121) — `Box` Image `m_Sprite: {fileID: 0}`, white, Sliced.
- [`Assets/Prefabs/UI/Login/LoginScreen.prefab:1880`](../../../../shaiya-mobile/Assets/Prefabs/UI/Login/LoginScreen.prefab#L1880) — `Check` Image `m_Sprite: {fileID: 0}`, white, Sliced.
- `Library/PackageCache/com.unity.ugui@eb824e41fbc7/Runtime/UGUI/UI/Core/Image.cs:903-908` — `OnPopulateMesh`: when `activeSprite == null` it falls back to `Graphic.OnPopulateMesh`, a plain quad in the Image's colour (white).
- `Library/PackageCache/com.unity.ugui@eb824e41fbc7/Runtime/UGUI/UI/Core/Toggle.cs:297-307` — the toggle shows `Check` by fading its alpha (`CrossFadeAlpha(m_IsOn ? 1f : 0f, …)`), so "on" adds a white square on a white square.

### Cause Chain

`84a4bdb` builds the toggle's sprites at runtime and assigns them through the record-less `CreatePanelImage(Sprite)` overload → `ScreenPrefabBuilder` saves the prefab, and the two runtime sprites serialize as `{fileID: 0}` → nothing restores them at runtime, and the T00005 refactor preserved them as authored → uGUI draws each sprite-less Image as a white quad, and the white check is invisible on the white box.

### Confidence

High — reproduced in Play Mode in the real Login scene (two independent snapshots), and every link is traced to source in git history and the uGUI package.

### Specification Check

N/A for the defect. T00005's spec does not describe the toggle's appearance; its §13 covers only that the account name "may be remembered at the player's choice". The expected look is the one the component itself documents (`84a4bdb` `LoginScreen.cs:357-360`). Restoring it changes no requirement, so no specification clarification is required. The toggle's missing *function* is a separate matter (§8).

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Prefabs/UI/Login/LoginScreen.prefab` | 101–121 (`Box` Image), 1860–1880 (`Check` Image) | Root cause as it stands today: the two empty sprite references; also the symptom surface |
| `shaiya-mobile/Assets/Scenes/Login.unity` | prefab instance of `LoginScreen.prefab` | Symptom surface (inherits the prefab; no override on these Images) |
| `shaiya-mobile/Assets/UI/Screens/` | — | Where the two missing sprite assets belong, beside the 17 baked screen sprites |
| `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | — | Has no guard for sprite-less sliced Images; gains the regression test |
| `84a4bdb` `Assets/Scripts/UI/Screens/LoginScreen.cs` / `ScreenUi.cs` / `Assets/Editor/ScreenPrefabBuilder.cs` | 373–381 / 331–353 / 25–28, 253 | Historical origin; all three were deleted by the T00005 refactor, so there is nothing to change there |

### Affected Data

- **Tables / models:** None — client UI asset only.
- **Already-affected records:** None.
- **Read-only query to find them:**

```sql
N/A — no persisted data affected
```

### Affected Endpoints and Views

- Login screen (`Assets/Scenes/Login.unity` → `Assets/Prefabs/UI/Login/LoginScreen.prefab`), the "Remember Me" row. No endpoint.

### Dependencies

- `RememberMe` `Toggle` in `LoginScreen.prefab`: `targetGraphic` = `Box`, `graphic` = `Check`. Its size (222 × 48 units) is unchanged by the fix, so `ScreenTouchTargetTests` and the layout are unaffected.
- `ScreenPrefabTests.TheScreensArt_IsHeldAsSpriteAssets` (Login floor 18) — the count rises to 20, still above the floor.
- `ScreenPrefabRuntimeTests.TheLoginPrefab_ShowsTheAuthoredArtAndLayout_Unchanged` — compares the live sprites with the authored ones, so it then also proves nothing overwrites the new sprites at runtime.
- No script references `Box` or `Check` (H2).

---

## 5. Recommended Solution

### Approach

Author the two sprites the toggle was designed with, as assets, and reference them from the prefab: the same fix the T00005 refactor applied to the 78 skin-recorded Images, extended to the two that had no record. The pixels are generated by the exact algorithm the runtime used, so the result is the documented design rather than a reinterpretation.

### Changes

| File | Change |
| --- | --- |
| `Assets/UI/Screens/Screen_Pill_64x64_r14_w3_1F293DE6_D9B259E6_<hash>.png` **(new)** | The box: pixels from `CreatePillSprite(64, 64, 14, CardPalette.LoginSurfaceControl, CardPalette.LoginBorderGold, 3)`, using the algorithm at `git show 84a4bdb:Assets/Scripts/UI/Screens/ScreenUi.cs` lines 202–266. Imported with the settings of `Assets/UI/Screens/Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f.png.meta` (Sprite, Single, 100 PPU, FullRect, no mipmaps, bilinear, clamp, uncompressed, sRGB, `alphaIsTransparency` off), with `spriteBorder` 14 on every side. `<hash>` follows the existing naming scheme |
| `Assets/UI/Screens/Screen_Pill_32x32_r6_w0_F5D685FF_00000000_<hash>.png` **(new)** | The check: `CreatePillSprite(32, 32, 6, CardPalette.LoginGold)`, with border `Color.clear` and width 0, the fill-only branch. Same import settings, `spriteBorder` 6 |
| `Assets/Prefabs/UI/Login/LoginScreen.prefab` | `RememberMe/Box` Image `m_Sprite` (line 121) → the box sprite; `RememberMe/Box/Check` Image `m_Sprite` (line 1880) → the check sprite. Type (Sliced), colour (white), size and the toggle are unchanged |
| `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | + `NoSlicedImage_IsMissingItsSprite`: every Image of type Sliced or Tiled in the screen prefabs has a sprite asset. It fails today on exactly `Box` and `Check`. + `TheRememberMeToggle_WearsItsRoundedArt`: `Box` sprite 64 × 64 with border 14; `Check` sprite 32 × 32 with border 6; both `AssetDatabase.Contains` |

The PNGs are generated with a one-shot batch-mode editor script that is deleted after it runs. T00005 D-16 forbids keeping a generator in the tree, and screen scripts may not draw sprites, which `TheScreenScripts_BuildNoUiInCode` enforces.

### Why This Approach

- **It fixes the cause at the asset that is wrong**, with no code change.
- **It reproduces the designed art exactly:** same algorithm, same parameters, same import pipeline as the 17 screen sprites already baked.
- **It follows the project's Editor-first rule** (T00005 D-16).
- **The guard test closes the gap** that let this ship: a sliced Image without a sprite is always a defect, because slicing needs a sprite.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Draw the sprites at runtime again (`Sprite.Create` in `LoginScreen`) | Violates T00005 D-16, and `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` forbids `Sprite.Create` / `new Texture2D` in screen scripts |
| Reuse an existing baked plate (e.g. `Screen_Pill_128x64_r30_w2_1F293DE6_D9B259E6_*`) for the box | Different radius (30 vs 14), rim (2 vs 3) and aspect (2:1 vs 1:1). Its 30-pixel slice borders do not fit a 30 × 30 box, so it would render a distorted pill, not the designed box |
| Tint the two Images gold and keep them sprite-less | Still square with no rim, and a gold check on a gold box is as invisible as white on white |
| Unity's built-in `UISprite` / `Checkmark` | A different look from the login palette, when the designed art is documented and reproducible |

### Data Correction

Not needed — no persisted data.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Two serialized references and two new assets; no script, size or layout changes. The EditMode and PlayMode suites must show no failure beyond the three pre-existing ones (`HudAllocationTests.AC18`, both `ScreenTouchTargetTests`) |
| Data / migration | Low | None — no data, no migration |
| Deployment | Medium | **Ordering:** the prefab to fix (`Assets/Prefabs/UI/Login/LoginScreen.prefab`) exists only in T00005's uncommitted working tree; the committed `Assets/Prefabs/UI/Screens/LoginScreen.prefab` is deleted by that refactor. Commit T00005's refactor first (as `T00015/plan.md` §9 step 1 already requires), then apply this fix on top. Close the Unity Editor first (batch mode needs the project lock) |
| Rollback | Low | `git revert` of the fix commit restores the empty references and removes the two PNGs |

---

## 7. Fix Plan

**Before you start:** T00005's editor-first refactor is committed on branch `T00005` (Risk → Deployment), and the Unity Editor is closed. `/webkit-fix T00016 --investigation` then creates branch `T00016` from that commit.

- [x] Generate the box sprite from the `84a4bdb` `CreatePillSprite` algorithm, `(64, 64, 14, LoginSurfaceControl, LoginBorderGold, 3)`, and import it with the reference `.meta` settings and `spriteBorder` 14 — `Assets/UI/Screens/Screen_Pill_64x64_r14_w3_1F293DE6_D9B259E6_50c42b8f.png`
- [x] Generate the check sprite, `(32, 32, 6, LoginGold)` with no rim, and import it with `spriteBorder` 6 — `Assets/UI/Screens/Screen_Pill_32x32_r6_w0_F5D685FF_00000000_e87c6a67.png`
- [x] Assign them to `RememberMe/Box` (line 121) and `RememberMe/Box/Check` (line 1880) — `Assets/Prefabs/UI/Login/LoginScreen.prefab`
- [x] Add `NoSlicedImage_IsMissingItsSprite` and `TheRememberMeToggle_WearsItsRoundedArt`; run them before the assignment (they fail) and after it (they pass) — `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs`
- [x] Delete the one-shot generator script and its `.meta`; run `graphify update .` from the repository root — `Assets/Editor/`

**Effort:** small (one prefab, two new assets, one test file)

### Verification Checklist

- [x] `Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode` — the two new tests pass, and nothing else fails — **256/256**
- [x] `… -testPlatform PlayMode` — no failure beyond the three pre-existing ones; `TheLoginPrefab_ShowsTheAuthoredArtAndLayout_Unchanged` green (nothing overwrites the new sprites) — **105/108**, the same three, identical messages
- [ ] Editor Play Mode, Login scene (§2 steps): the box is a dark rounded square with a gold rim, and tapping the row shows and hides a gold rounded square inside it — **not run interactively** (no Editor session). Traced instead: a layout snapshot of the real Login scene in Play mode shows `Box` and `Check` wearing the 64 × 64 / border 14 and 32 × 32 / border 6 sprites, and the two PNGs show a dark navy box with a gold rim and a gold rounded square. The tap uses `Toggle`'s own alpha fade (`Toggle.cs:297-307`), unchanged
- [x] The Remember Me row keeps its rect (222 × 48 units at the same position) — same `ScreenTouchTargetTests` message as before the fix; the snapshot shows every rect unchanged

---

## 8. Other Findings

- The Remember Me toggle's state is read by nothing: `rememberMeToggle` is only declared and exposed — `shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs:25`, `:51`. Persisting the account at the player's choice (T00005 spec §13) is new behavior. It is already listed under T00005 spec §4 and T00015 spec §4 *Not Included* → separate ticket via `/webkit-specify`.
- The Remember Me row is 222 × 48 canvas units (18.3 dp tall), under `mobile-game.md` §2.B's 48 dp minimum. This is one of the six pre-existing failures in `ScreenTouchTargetTests.LoginScreen_EveryControlMeetsTheTouchMinimum` — `Assets/Prefabs/UI/Login/LoginScreen.prefab` (`RememberMe`) → separate ticket via a design review and `/webkit-fix`.

---

## 9. Resolution

**Fixed 2026-11-04 by `/webkit-fix T00016 --investigation`**, applied as §5 and §7 describe, with no equivalent substitutions.

**Branch:** `T00005`, in its uncommitted working tree beside the T00005 editor-first refactor, at the owner's instruction (no `T00016` branch was created; the fix and the refactor share one uncommitted change set). Not committed.

**Changes:**

- `Assets/UI/Screens/Screen_Pill_64x64_r14_w3_1F293DE6_D9B259E6_50c42b8f.png` + `.meta` (new) and `Assets/UI/Screens/Screen_Pill_32x32_r6_w0_F5D685FF_00000000_e87c6a67.png` + `.meta` (new):
  - pixels from the `84a4bdb` `CreatePillSprite` algorithm, verbatim;
  - import settings identical to `Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f.png.meta` apart from the name, the IDs, the size and `spriteBorder` (14 / 6).
- `Assets/Prefabs/UI/Login/LoginScreen.prefab`: line 121 (`RememberMe/Box`) and line 1880 (`RememberMe/Box/Check`) now reference those sprites. The diff against the pre-fix file is exactly those two lines.
- `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs`: + `NoSlicedImage_IsMissingItsSprite` and `TheRememberMeToggle_WearsItsRoundedArt`.
- The one-shot generator (`Assets/Editor/TempRememberMeArt.cs`) ran once in batch mode and was deleted.

**Checks:**

- **Regression tests:** both new tests **failed before** the assignment (`RememberMe/Box` and `Box/Check` named, box sprite `null`) and **pass after**.
- **EditMode:** 256/256.
- **PlayMode:** 105/108. The three failures are the pre-existing ones (`HudAllocationTests.AC18`, both `ScreenTouchTargetTests`), with unchanged messages; `TheLoginPrefab_ShowsTheAuthoredArtAndLayout_Unchanged` green.
- **Play-mode snapshot of all 12 Login and Character Select states:** only `Box` and `Check` differ from before the fix (sprite `null` → the new sprites); every other graphic, rect, colour and draw order is identical.
- **Manual tap check in the Editor:** pending (§7 Verification Checklist).

**Unity side effects:** the batch runs again rewrote `ProjectSettings/ProjectSettings.asset` (dropping `SENTIS_ANALYTICS_ENABLED`) and `shaiya-mobile.slnx` (project order); both were restored to their committed bytes. No version change, because the defect never shipped (`main` has no Remember Me; `versioning.md` §2 Step 4).

<!-- Run history -->
- v1 — 2026-11-04 — Remember Me box and check have no sprite in `LoginScreen.prefab` (lost in the `84a4bdb` prefab bake) — ✅ ROOT CAUSE CONFIRMED
