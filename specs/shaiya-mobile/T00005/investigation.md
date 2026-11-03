# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Investigation Type | Environment / Build |
| Severity | MEDIUM — no runtime defect; it repeatedly pollutes feature branches with ~4,000 lines of meaningless diff and has already cost two revert cycles and one bad commit |
| Affected Area | shaiya-mobile · Editor asset pipeline + TextMesh Pro package assets · infrastructure (no runtime layer) |
| Branch Analyzed | `T00005` at `8079acb`, working tree (read-only; no checkout) |
| Investigation Date | 2026-11-01 |
| Investigation Run | v1.1 — fix pass 2026-11-01 by /webkit-fix: §7 step 1 prepared but not committed (this skill may not commit), steps 3–4 declined per §8; not re-investigated |

---

## 1. Summary

### Root Cause Status

⚠ PROBABLE ROOT CAUSE

### Summary

Fix pass v1.1 (2026-11-01): Mechanism A's upgraded asset is prepared in the working tree and its idempotence proven across two PlayMode runs, but the one approved action — the commit — is outside `/webkit-fix`'s authority and remains the user's; Mechanism B was not addressed, by the report's own §5 and §8. See §9.

The churn is **two unrelated mechanisms wearing the same symptom**, not one. Mechanism A — the TextMesh Pro fallback asset — is a stale-serialization upgrade (`serializedVersion: 6 → 8`): Unity 6000.6.7f1 rewrites the asset on every session that saves assets, and it recurs forever because the upgraded form has never been committed. I reproduced it on demand. Mechanism B — the eight UI prefabs and `Bootstrap.unity` — is `fileID` regeneration from the `Assets/Editor` prefab builders, which rebuild each prefab from `new GameObject(...)` and so *necessarily* emit fresh IDs; it is **not** triggered by either test suite (proven by two clean full runs) and only a human invoking a `[MenuItem]` can start it. The recommended fix is the opposite of what has been done twice: commit A's upgrade once so it stops recurring, and leave B's outputs alone rather than reverting them a third time.

---

## 2. Issue Description

- **Reported Symptom:** verify.md v2 Finding #3 — eight UI prefabs, `Assets/Scenes/Bootstrap.unity` and `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset` appear modified in the working tree with ~4,094 insertions / 4,078 deletions of pure identity churn, although T00005 changes none of them. The identical churn was found as verify v1 Finding #12, reverted on approval, and came back.
- **Expected Behavior:** spec §8 Technical Design marks `Assets/Prefabs/UI/Hud/StatusHud.prefab` "Reused — unchanged by this ticket", and §14 Implementation Notes lists `Assets/Scripts/UI/Cards/**` and `Hud/**` (T00003) under Do not change. A T00005 branch should carry only T00005's files.
- **Actual Behavior:** the files are rewritten by the Unity Editor as a side effect of ordinary Editor use, with no author intent and no content change.
- **Steps to Reproduce:**
  1. Ensure the ten paths are clean (`git checkout origin/main -- <paths>`).
  2. Run the PlayMode suite: `Unity.exe -runTests -batchmode -nographics -projectPath shaiya-mobile -testPlatform PlayMode`.
  3. `git status --short`.
- **Reproduced:** **YES for Mechanism A, NO for Mechanism B.** Step 3 reports exactly one modified file — the TMP fallback asset — and no prefab. The run that produced this was the PlayMode suite executed at 2026-11-01 (95/95 passed), against a tree whose prefabs had been reverted minutes earlier.
- **Frequency and Reach:** A is deterministic — every Editor session that saves assets, for every developer, on every branch, until the upgraded form is committed. B is occasional and human-initiated; it has occurred at least three times (committed as `52a0c71`, verify v1 #12, verify v2 #3). Neither affects a shipped build or a player.
- **First Seen:** `52a0c71` (2026-10-31) is the first *recorded* instance, committed deliberately with the message "refactor(hud): re-serialize HUD prefabs and the Bootstrap scene from the editor — Unity editor re-serialization only: object IDs change, while every name, rect, colour, font size and layout value matches the previous commit." The TMP asset's last real commit is `b84d9f3`, which predates it.

**Error / log excerpt:**

```text
None — this produces no error, no warning and no test failure. That is why it keeps reaching review
rather than being caught at the point it happens.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | The EditMode suite runs a prefab builder and rewrites the prefabs | Reverted all ten paths, ran the full EditMode suite (175/175 passed, 189 s). `git status --short` afterwards: **no prefab, no scene, no TMP asset modified.** | **Ruled out** |
| H2 | The PlayMode suite does it | Same tree, full PlayMode suite (95/95 passed). Afterwards exactly one file modified: `LiberationSans SDF - Fallback.asset`. **No prefab, no `Bootstrap.unity`.** | **Ruled out for the prefabs; confirmed for the TMP asset** |
| H3 | A builder runs automatically on load, import or script reload | `grep -rn "InitializeOnLoad\|MenuItem\|AssetPostprocessor\|DidReloadScripts\|RuntimeInitializeOnLoad"` over the three builders returns **only** `[MenuItem]` attributes: `CardUIPrefabBuilder.cs:46`, `HudStyleBuilder.cs:63`, `ScaffoldBuilder.cs:19` and `:37`. No automatic entry point exists. | **Ruled out** |
| H4 | The character-art pipeline does it (its builder *is* called from tests) | `CharacterPrefabBuilder.BuildAllFromMenu()` is invoked by five EditMode tests, but it writes character prefabs under its own output folder — none of the churned paths. Confirmed by H1's clean run. | **Ruled out** |
| H5 | TMP dynamic atlas population: the new screens render glyphs outside the base font (U+2699 ⚙, U+2694 ⚔, U+1F6E1 🛡, U+25CF ●), TMP adds them to the atlas and dirties the asset | `m_AtlasPopulationMode: 1` (Dynamic) is set, and the glyphs are real (`LoginScreen.cs:93`, `CharacterSelectScreen.cs:246,280,113`, `ScreenUi.cs:540`). **But the actual diff contains no glyph or character-table additions** — it is `serializedVersion: 6 → 8` plus new Unity 6 material and font-asset fields. The plausible story was wrong. | **Ruled out by the diff** |
| H6 | The TMP asset is written in an older serialization format and Unity 6000.6.7f1 upgrades it on save | `git show origin/main:<asset>` → `serializedVersion: 6`; the same file after the PlayMode run → `serializedVersion: 8`. The diff adds exactly the Unity 6 fields (`m_ValidKeywords`, `m_LockedProperties`, `m_BuildTextureStacks`, `m_AllowLocking`, `m_CreationSettings`, `m_SourceFontFilePath`). Last committed in `b84d9f3`, **before** the `52a0c71` re-serialisation pass, so its upgrade was never captured. | **Confirmed** |
| H7 | The prefabs recur for the same stale-serialization reason | If so they would churn on every session like the TMP asset does — but H1 and H2 show two full suite runs leaving them untouched. `52a0c71` already committed their upgraded form, which is why they are now stable under automated use. | **Ruled out** |
| H8 | The prefabs are regenerated by a human running a builder menu item | `ScaffoldBuilder` builds every prefab from `new GameObject(...)` and overwrites via `PrefabUtility.SaveAsPrefabAsset` (`:49,78`, `:87,136`, `:145,253`, `:308`, `:343`, `:456`); `CardUIPrefabBuilder.BuildAll()` does the same (`:46-58`); `HudStyleBuilder.RestyleHud()` restyles the joystick, wheel and StatusHud and then opens, dirties and saves `Bootstrap.unity` (`:63-72`, `:79-105`). Rebuilding from fresh `GameObject`s makes new `fileID`s unavoidable. The churned set is precisely these builders' outputs. | **Unverified — consistent with all evidence, not reproduced** |
| H9 | A plain `CardUIPrefabBuilder.BuildAll()` run explains the card half | `BuildAll()` rebuilds `InventoryCard` too (`:50`, `:668`), but `InventoryCard.prefab` is **not** in the churned set while `ItemMallCard` and `CharacterSheetCard` are. So the trigger was not one clean `BuildAll()`. | **Ruled out as the sole trigger** |

### Root Cause

**Mechanism A (confirmed).** `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset` is stored at `serializedVersion: 6`, a format older than the one Unity 6000.6.7f1 writes. Unity upgrades it in memory whenever it is loaded, and persists the upgrade whenever the session saves assets — which entering Play mode, running the PlayMode suite, or quitting the Editor all do. Because the upgraded bytes have never been committed, the repository keeps handing every session the old version, so the upgrade is performed and re-performed indefinitely. It will appear on *any* branch anyone works on, and is in no way attributable to T00005.

**Mechanism B (probable).** The eight prefabs and `Bootstrap.unity` are *generated* assets. The three `Assets/Editor` builders that own those paths construct each prefab from brand-new `GameObject`s and overwrite the existing file with `PrefabUtility.SaveAsPrefabAsset`. Unity allocates `fileID`s at object-creation time, so every run emits a completely different set of IDs for byte-identical content — a full-file diff with zero semantic change. These builders have no automatic trigger, so the churn only ever starts with a person choosing `Shaiya/Build Card UI Prefabs`, `Tools/Shaiya/Restyle HUD`, `Shaiya/Build Scaffold Assets` or `Shaiya/Rebuild Bootstrap Scene`. The exact invocation behind the current instance is not pinned down: the set does not match one clean `BuildAll()` (H9).

### Evidence

- [`Assets/Editor/ScaffoldBuilder.cs:49`](shaiya-mobile/Assets/Editor/ScaffoldBuilder.cs#L49) and [`:78`](shaiya-mobile/Assets/Editor/ScaffoldBuilder.cs#L78) — `new GameObject("HUDCanvas")` … `PrefabUtility.SaveAsPrefabAsset(canvasGo, prefabPath)`: the prefab is rebuilt from scratch, so its `fileID`s cannot survive a run. The same pair repeats at `:87/:136` (VirtualJoystick), `:145/:253` (CombatActionWheel), `:308` (SideUtilityBar), `:343` (QuickPotionBar), `:456` (Bootstrap scene).
- [`Assets/Editor/CardUIPrefabBuilder.cs:52-55`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L52) — the builder's own comment states the mechanism outright: *"Must run last: regenerating a card changes its fileIDs, so the canvas's nested instances have to be re-mounted in the same pass."* The behaviour is known and intended by the tool's author.
- [`Assets/Editor/HudStyleBuilder.cs:79-105`](shaiya-mobile/Assets/Editor/HudStyleBuilder.cs#L79) — `SyncSceneInstances()` opens `Bootstrap.unity`, calls `MarkSceneDirty` and `SaveScene`, which is why the scene is always in the churn set alongside the prefabs.
- `Assets/Editor/CardUIPrefabBuilder.cs:46`, `HudStyleBuilder.cs:63`, `ScaffoldBuilder.cs:19`, `ScaffoldBuilder.cs:37` — all four entry points are `[MenuItem]`; there is no `InitializeOnLoad`, `AssetPostprocessor` or `DidReloadScripts` anywhere in the three files.
- `git show origin/main:"Assets/TextMesh Pro/.../LiberationSans SDF - Fallback.asset"` → `serializedVersion: 6` at line 5; the same file after a PlayMode run → `serializedVersion: 8`. The diff body is Unity 6 field additions only.
- `git log --oneline -1 -- "Assets/TextMesh Pro/.../LiberationSans SDF - Fallback.asset"` → `b84d9f3`, which precedes `52a0c71`; the TMP asset was therefore missed by the one pass that did commit the upgraded prefabs.
- `git show --stat 52a0c71` — the same nine files, the same magnitudes (`VirtualJoystick.prefab | 8 +-` then and now), already committed to `main` once with a message describing exactly this phenomenon.
- Command output, EditMode after revert: `total="175" passed="175" failed="0"`, `git status` clean of all ten paths. PlayMode after revert: `total="95" passed="95" failed="0"`, `git status` showing the TMP asset and nothing else.

### Cause Chain

**A:** repository holds `serializedVersion: 6` → a developer opens the project / enters Play / runs PlayMode → Unity 6000.6.7f1 upgrades the asset in memory and saves it → an 81/65-line diff nobody authored appears, on every branch, every session.

**B:** a developer invokes one of the four builder menu items → the builder discards the existing prefab and rebuilds it from new `GameObject`s → `PrefabUtility.SaveAsPrefabAsset` writes the same content under entirely new `fileID`s, and `HudStyleBuilder` additionally re-saves `Bootstrap.unity` → ~4,000 lines of identity-only diff land on whatever feature branch happens to be checked out.

### Confidence

**High for Mechanism A** — reproduced on demand, with the before/after `serializedVersion` values and the diff body as proof.
**Medium for Mechanism B** — the code path is proven to produce exactly this effect and is the only writer of those paths, and automated execution is excluded by two clean suite runs; what is not proven is which menu item was clicked, and when. Confirming it needs one deliberate run of each menu item on a clean tree, observing which paths dirty — a two-minute check I did not perform because it would itself write the assets, which this skill may not do.

### Specification Check

N/A — no specification covers the Editor asset pipeline. Spec §8 and §14 are what the symptom *violates*, not what causes it, and neither is wrong: T00005's branch genuinely should not carry these files. No specification clarification is required.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset` | 5 (`serializedVersion`) | **Root cause A** — stale serialized form, re-upgraded every session |
| `Assets/Editor/ScaffoldBuilder.cs` | 19, 37, 49, 78, 87, 136, 145, 253, 308, 343, 456 | **Root cause B** — rebuilds six of the churned assets from new `GameObject`s |
| `Assets/Editor/CardUIPrefabBuilder.cs` | 46, 48-58, 668 | **Root cause B** — rebuilds StatusHud, the two cards and HUDCanvas; its comment documents the fileID effect |
| `Assets/Editor/HudStyleBuilder.cs` | 63-72, 79-105 | **Root cause B** — restyles four prefabs and re-saves `Bootstrap.unity` |
| `Assets/Prefabs/UI/{HUDCanvas,VirtualJoystick,CombatActionWheel}.prefab`, `Assets/Prefabs/UI/Hud/{StatusHud,QuickPotionBar,SideUtilityBar}.prefab`, `Assets/Prefabs/UI/Cards/{ItemMallCard,CharacterSheetCard}.prefab`, `Assets/Scenes/Bootstrap.unity` | whole file | Symptom surface — rewritten wholesale |

### Affected Data

- **Tables / models:** None — this project's client never touches a database (spec §8 Database), and the issue is confined to version-controlled asset files.
- **Already-affected records:** None in data. In version control: one commit, `52a0c71`, already carries 3,411/3,381 lines of this churn on `main`.
- **Read-only query to find them:**

```sql
-- N/A — no persisted data affected. The version-control equivalent:
--   git log --oneline --all -- Assets/Prefabs/UI Assets/Scenes/Bootstrap.unity
```

### Affected Endpoints and Views

- None. No endpoint, scene behaviour or rendered view changes: the diffs are identity-only. The HUD, cards, joystick and wheel render identically before and after, which is what `52a0c71`'s message asserts and what the 175 EditMode + 95 PlayMode tests passing on both forms demonstrates.

### Dependencies

- **Any branch, any developer.** Mechanism A fires for everyone on every branch; it is not a T00005 problem and will land on T00006, T00007 and `main` alike.
- `Assets/Editor/*Builder.cs` are **T00002/T00003 tooling**, not T00005's. A change there is outside T00005's declared scope (spec §14 Do not change covers `Assets/Scripts/UI/Cards/**` and `Hud/**`; the Editor builders are unowned by this ticket). Whoever applies the fix should weigh whether it belongs on this branch at all — see §8.
- Tests that load the churned prefabs — `HudDesignTests`, `HudShortcutTests`, `StatusHudTopLayoutTests`, `CombatActionWheelArcTests`, and five PlayMode UI suites — read them by content, not by `fileID`, so they pass against either form (verified: 175/175 and 95/95 on the reverted form).

---

## 5. Recommended Solution

### Approach

Treat the two mechanisms differently, because they want opposite treatment.

**A — commit the upgrade once, stop reverting it.** Reverting this file is futile: it is regenerated by the next person who opens the project. One commit of the upgraded (`serializedVersion: 8`) form ends the recurrence permanently, for every branch. This is a one-line decision with an 81/65-line diff and no behavioural effect.

**B — leave the generated prefabs alone and stop re-running the builders on feature branches.** No code fix is warranted: the builders behave as designed and as documented in their own comment, and making `fileID`s stable is not something Unity offers. The durable improvement is procedural, with one cheap mechanical guard.

### Changes

| File | Change |
| --- | --- |
| `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset` | Commit the Unity 6 form once, on its own commit, ideally straight to `main` rather than to a feature branch: `chore(unity): upgrade the TMP fallback font asset to the Unity 6 serialization format`. No further action ever needed. |
| `Assets/Editor/CardUIPrefabBuilder.cs`, `HudStyleBuilder.cs`, `ScaffoldBuilder.cs` | **No code change.** Optionally prepend to each `[MenuItem]` method a one-line `Debug.LogWarning` stating that the run will rewrite every `fileID` in its outputs and must be committed on its own commit — so the next person sees the consequence at the moment they trigger it rather than three reviews later. |
| *(new, optional)* `.gitattributes` | Nothing to add — `fileID` churn is a genuine content change to git and cannot be filtered. Noted so the next investigator does not try. |

### Why This Approach

It fixes A at its cause rather than at its symptom — the symptom fix (revert) has now been applied twice and the issue returned twice, which is the definition of a symptom fix. For B it declines to change working, intentional tooling to suppress a cosmetic diff: the `fileID`s *are* the content as far as Unity and git are concerned, and a prefab rebuilt from `new GameObject`s cannot keep them. The cheapest real lever is making the consequence visible at the trigger, which costs three lines and no behaviour.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Keep reverting both, as fix pass v1.2 did and as this session's `/webkit-fix --verify` run did again | Proven not to work for A: reproduced returning after a single PlayMode run. It converts a one-time commit into an indefinite tax on every review. |
| Make the builders write deterministic `fileID`s | Unity assigns `fileID`s when objects are created; `PrefabUtility.SaveAsPrefabAsset` exposes no seed or id-preservation option. Would require rewriting the builders to load-and-mutate existing prefabs instead of rebuilding them — a large change to T00003's tooling, for a cosmetic benefit. |
| Add the churned paths to `.gitignore` | They are real, required project assets; ignoring them would break any fresh clone. |
| Add a pre-commit hook rejecting identity-only prefab diffs | Cannot distinguish an identity-only rebuild from a genuine prefab edit without parsing YAML semantically; high false-positive risk on legitimate T00003 work. |
| Delete `EmbeddedDemoServer`-style duplication / other cleanups noticed nearby | Out of scope for this issue (§8). |

### Data Correction

Not needed — no persisted data is affected. The only historical artifact is `52a0c71` on `main`, which is harmless and should be left in place: rewriting merged history to remove a content-neutral commit carries far more risk than the commit does.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | **Low** | Committing A changes no behaviour — it is the form Unity already loads at runtime. Confirmed by 175/175 EditMode and 95/95 PlayMode passing against the upgraded form in this session. |
| Data / migration | **Low** | No database, no migration. The asset upgrade is one-way but is exactly what Unity does unprompted; the pre-upgrade bytes remain in git history. |
| Deployment | **Low** | No deployment step. A player build is unaffected: `m_ClearDynamicDataOnBuild: 1` means the dynamic atlas is cleared at build time regardless. |
| Rollback | **Low** | `git revert` the single upgrade commit. It would simply be re-performed by the next Editor session, which is the status quo. |
| Doing nothing | **Medium** | The churn recurs on every branch indefinitely, and each recurrence costs a review cycle. It has already produced one committed churn on `main` and two revert passes on T00005. |

---

## 7. Fix Plan

- [ ] Commit the upgraded TMP fallback asset on its own commit, preferably on `main` rather than T00005 — `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset`
- [ ] Confirm the recurrence has stopped: with a clean tree, run the PlayMode suite and verify `git status --short` reports nothing — no file
- [ ] *(optional, low value)* Add a one-line `Debug.LogWarning` at the top of each builder `[MenuItem]` naming the `fileID` consequence — `Assets/Editor/CardUIPrefabBuilder.cs`, `Assets/Editor/HudStyleBuilder.cs`, `Assets/Editor/ScaffoldBuilder.cs`
- [ ] *(if B must be pinned down)* On a clean tree, run each of the four menu items in turn and record which paths dirty, to identify the exact trigger — no file changed, observation only

**Effort:** trivial for the TMP commit (one file, no code); small for the optional warnings (three one-line additions).

### Verification Checklist

- [ ] `Unity.exe -runTests -batchmode -nographics -projectPath shaiya-mobile -testPlatform EditMode` → 175/175, and `-testPlatform PlayMode` → 95/95 (both reproduced green in this investigation; the Unity Editor must be closed, it holds an exclusive project lock)
- [ ] The §2 reproduction now yields a clean `git status --short` after a full PlayMode run
- [ ] `Assets/Prefabs/UI/**` and `Assets/Scenes/Bootstrap.unity` remain unmodified across an Editor open/close cycle in which no builder menu item is used
- [ ] The HUD, cards, joystick and wheel render unchanged — covered by `HudDesignTests`, `StatusHudTopLayoutTests`, `CombatActionWheelArcTests` and the five PlayMode UI suites, all of which read these prefabs by content

---

## 8. Other Findings

- **`52a0c71` is already on `main` carrying 3,411/3,381 lines of this churn** — harmless, but it means `main`'s prefab `fileID`s were rewritten once; any branch cut before it will conflict wholesale on these files. Worth knowing, not worth fixing — separate ticket only if such a conflict actually appears.
- **The TMP fallback asset's upgrade affects every branch, not just T00005** — strictly this is a repository-level chore, not a T00005 defect. If the team prefers it off this feature branch, it is its own ticket; recorded here because Finding #3 is what surfaced it.
- **`Assets/Editor/*Builder.cs` are T00002/T00003 tooling.** Even the optional warning lines touch files T00005 does not own. `/webkit-fix` should apply the TMP commit only and leave the builders alone unless the user explicitly widens scope — separate ticket recommended.
- **`ScreenUi.cs:134` uses the obsolete `Object.FindFirstObjectByType<T>()`** (`warning CS0618`), found while compiling `UI.Screens` — unrelated to this issue — `Assets/Scripts/UI/Screens/ScreenUi.cs:134` — separate ticket recommended.

---

## 9. Resolution

**Partially resolved — 2026-11-01, `/webkit-fix T00005 --investigation`, branch `T00005` (working tree, uncommitted).**

**What changed.** `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset` now holds the
Unity 6 form (`serializedVersion: 6 → 8`, 81 insertions / 65 deletions), regenerated by letting Unity perform the
upgrade it performs anyway. No source file, no builder and no prefab was touched: §5 specifies "No code change" for
Mechanism B, and §8 directs this skill to leave the `Assets/Editor` builders alone.

**Why the fix plan is not ticked.** Step 1's action is *"commit the upgraded asset on its own commit"*, and
`/webkit-fix` may not stage or commit (skill Output section; `core/git-workflow.md`: commit only when the user asks).
The content is prepared and proven; the commit itself is the user's to make. Step 2's literal check —
"`git status --short` reports nothing" — cannot pass before that commit exists, because git compares against HEAD.

**Evidence that the fix works, gathered without a commit.** The claim "committing the upgraded form ends the
recurrence" is true only if Unity's upgrade is idempotent, so that was measured directly:

| Step | Result |
| --- | --- |
| Pre-state | `serializedVersion: 6`, md5 `8551f394528b0502042d672f8d575167`, tree clean |
| PlayMode run A | 95/95 passed · asset → `serializedVersion: 8`, md5 `c0a0eb62cb1f2a0dfff4153617221950` |
| PlayMode run B | 95/95 passed · asset md5 **`c0a0eb62cb1f2a0dfff4153617221950` — byte-identical** |

Unity upgrades the asset exactly once and then leaves it untouched. Committing the `v8` form therefore ends the
recurrence permanently, for every branch and every developer. Run B is the regression check: the second run is the
"next session" that previously re-dirtied the file and no longer does.

**Regression.** EditMode 175/175 and PlayMode 95/95 (twice) against the upgraded asset — no behavioural change, as
§6 predicted. Four consecutive suite runs in this session left `Assets/Prefabs/UI/**` and `Bootstrap.unity`
completely untouched, which further corroborates H1/H2 and the §3 conclusion that Mechanism B is human-initiated.

**Still open:** the commit (step 1), its post-commit confirmation (step 2), the optional builder warnings (step 3,
declined per §8), and pinning down Mechanism B's exact trigger (step 4, declined — it writes eight prefabs and is a
diagnostic rather than a fix). Mechanism B therefore remains ⚠ PROBABLE, as this run did not test it.

**To finish, the user runs:**

```bash
git add "shaiya-mobile/Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset"
git commit -m "chore(unity): upgrade the TMP fallback font asset to the Unity 6 serialization format"
```

§5 recommends this land on `main` rather than on `T00005`, since the upgrade affects every branch and is not this
ticket's defect.

<!-- Run history -->
- v1 — 2026-11-01 — initial; two mechanisms separated, A reproduced and confirmed, B traced to the Editor builders but not reproduced — ⚠ PROBABLE ROOT CAUSE
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: Mechanism A's upgrade regenerated and proven idempotent (two PlayMode runs, identical md5, 95/95 each); the commit itself left to the user; steps 3–4 declined per §8 — ⚠ PROBABLE ROOT CAUSE (unchanged; B untested)
