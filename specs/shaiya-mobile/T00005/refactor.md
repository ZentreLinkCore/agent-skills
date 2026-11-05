# Webkit Refactor Record

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (in sync with `origin/T00005` at `f761ae6`; all changes uncommitted) |
| Refactor Goal | Move Login and Character Select to an Editor-first architecture: prefabs authored in the Editor are the single source of truth, and C# only binds, holds state and spawns dynamic content (server rows, character slots) |
| Source | User request — [refactor-implementation.md](./refactor-implementation.md) |
| Refactor Date | 2026-11-04 |
| Refactor Run | v1 — initial |

---

## 1. Summary

### Refactor Status

⚠ PRESERVED WITH UNVERIFIED AREAS

### Summary

Both screens were prefabs in name only. The prefabs were baked from C# by `ScreenPrefabBuilder`. 78 Images had their sprite re-drawn on `Awake` by `ScreenImageSkin`. Character Select's prefab had been trimmed in the Editor (`f761ae6`) and left unwired, so every `ShowCharacters` destroyed the authored layout and rebuilt it in code. That is why Editor edits never reached Play Mode.

The layout the player actually sees was baked once into 12 nested prefabs and 17 sprite assets, every builder was deleted, and the screens now bind authored controls only. **9 of 12 captured screen states are identical in everything drawn.** The other 3 differ only where the old runtime replacement itself misbehaved (see §5 Behavior change): two first-visit differences that need the owner's confirmation, and one invisible frame-1 transient.

---

## 2. Scope

- **In scope:** `Assets/Scripts/UI/Screens/**` (Login, Character Select, transition, glass backdrop), `Assets/Editor/ScreenPrefabBuilder.cs`, `Assets/Prefabs/UI/Screens/**` → `Assets/Prefabs/UI/{Common,Login,CharacterSelect}/`, `Assets/Scenes/{Login,CharacterSelect}.unity`, the seven test files that drove the code-built path.
- **Out of scope:** `Assets/Scripts/Network/**` (no packet, client or config change), HUD/cards (T00003), new UI the goal lists that has no counterpart today (Toast, 3D environment). Details in §7.

---

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `LoginScreen.cs` `BuildUiFallback`, `CreateOverlayInput`, `CreatePasswordRevealButton`, `CreateRememberMeToggle`, `CreatePlate` (≈250 lines of geometry) | `Prefabs/UI/Login/LoginScreen.prefab` | `mobile-game.md` §2.B Prefab-First: layout authored in the Editor, script binds `[SerializeField]`s |
| `LoginScreen.cs` `ShowServerConfigModal` / `SaveServerHost` / `BuildServerConfigModalFallback` | `ServerConfigPopup.cs` on `Login/ServerConfigPopup.prefab` (variant of `Common/Popup.prefab`) | one responsibility per script (goal §Script Responsibilities); test seams kept on `LoginScreen` |
| `LoginScreen.CentreServerRow` (rewrote badge and gear X every enable) | `ServerRow` `HorizontalLayoutGroup` in `LoginScreen.prefab` | designers move it in the Editor; hiding the gear in a release build re-centres the badge by layout |
| `LoginChrome.SyncSheetButton` (`Resources` load per state change) | `PlateButton.cs` (idle / active sprites in the Inspector) | art in the Inspector, not names in code |
| `ScreenUi.EnsureRoot` (canvas, backdrop, safe area **and EventSystem** created at runtime; backdrop re-painted on every call) | `Common/ScreenCanvas.prefab` + an `EventSystem` authored in each scene | no runtime-created static UI; one canvas and one EventSystem per scene |
| `ScreenImageSkin` (re-assigned or re-drew the sprite of 78 Images on `Awake`), `ScreenUi.CreatePillSprite`, `GlassStyle` | 17 baked sprites in `Assets/UI/Screens/`, referenced directly by the prefabs | the art shows in the Scene view, and an Inspector change is no longer overwritten in Play Mode |
| `ScreenTransition.Run` building a second canvas + card copy per scene change | `Common/LoadingOverlay.prefab`, instantiated by `ScreenTransition.Run(prefab, …)` | duplicate canvas removed; the bridge is authored |
| `CharacterSelectScreen.cs` `BuildStatusBannerFallback`, `BuildServerModalFallback`, `BuildServerList`, `BuildServerRowTemplate`, `BuildEmptyRosterFallback`, `BuildBackToServersFallback`, name-based `ClearRows` sweep | `CharacterSelect/CharacterSelectionUI.prefab`, `Login/ServerSelection.prefab`, `CharacterSelect/EmptyRosterPopup.prefab` | Prefab-First |
| `CharacterSelectChrome.Build` (699 lines; destroyed and rebuilt the authored chrome on every `ShowCharacters`) | `CharacterSelectionView` + `CharacterInformation.prefab` / `CharacterInformationView` + `CharacterActions.prefab` / `CharacterActionsView` | goal: no scene object replaced at runtime |
| 3 fixed `RosterRow`s, hidden when unused | `CharacterSlot.prefab` / `CharacterSlotView`, one instance per character (max 3) in a `VerticalLayoutGroup` | goal: only CharacterSlot is generated from server data |
| `RosterRow.Bind` class art by `Resources` name; `Outline` added at runtime | `CharacterSlotView` class-art table + an authored, toggled `Outline` | art and effect in the Inspector |
| `SelectServerRow` → `StyleAsGlass` (new pill sprite per selection) | `ServerRowView` normal / selected plates | art in the Inspector |
| `CathedralAtmosphereEffect.Attach` creating its host at runtime | host authored in `CharacterSelect.unity` (inactive), wired to the screen; its animated fog and dust still build on `Awake` | static host authored, dynamic VFX stays runtime |

---

## 4. Duplication Removed

| Removed Copy | Replaced By | Coverage Check |
| --- | --- | --- |
| Three runtime builds of the glass card (Login form, server card, transition bridge) via `LoginChrome.BuildCard` | `Common/GlassCard.prefab`, nested 3× | Bake copied each copy's values onto the instance: **0 non-transform overrides** (identical). Snapshot: Login, server-list and bridge cards identical |
| Two Character Select chromes (trimmed authored + code-built) | one `CharacterSelectionView` | Snapshot: every roster state identical (`two_characters` differs only by the Back button, §5) |
| Server-config modal and empty-roster card | `Common/Popup.prefab` + 2 variants | Each original's values copied as variant overrides; snapshot `login_server_config_open`, `charselect_empty_from_servers` identical |
| A canvas built per screen and per transition | `Common/ScreenCanvas.prefab` | `ScreenPrefabTests.TheCanvas_ScalesWithTheScreen…`; snapshot canvas scaler/mode/order identical in all 12 states |

---

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| EditMode suite | `Unity -batchmode -runTests -projectPath shaiya-mobile -testPlatform EditMode` | 223/226 — FAIL ×3, all `ScreenPrefabTests` on `CharacterSelectScreen.prefab`: unwired `statusPanel`/`statusLabel`, chrome not authored, 20 < 60 skins (the symptom this refactor removes) | **254/254 PASS** |
| PlayMode suite | `… -testPlatform PlayMode` | 102/105 — FAIL ×3: `HudAllocationTests.AC18` (320.3 B > 192 B, T00003); `ScreenTouchTargetTests` Login 6 of 6 under 48 dp (56×56, 542×66 ×2, 52×52, 222×48, 360×106); Character Select `BackBtn` 120×105 | 105/108 — **the same 3 FAIL, identical sizes** (HUD 318.3 B; Login same six sizes; `BackBtn` 120×105) |
| Layout snapshot (temporary characterization, not shipped) | `LayoutSnapshotCapture` loading the real scenes in 12 states; per visible graphic: canvas-space rect, colour, sprite texel hash + border + PPU, text, font, size, alignment, selectable state, outline; plus draw order of every overlapping pair (≤ 518 per state) and canvas / EventSystem counts | captured (12 states) | **9/12 identical**; 3 differ, explained below |
| `InputAllocationTests.AC17` (T00002, runs before every screen test) | part of the PlayMode suite | PASS | PASS in 2 of 3 runs; one run failed on frame 240 → flaky, unrelated |

- **API payloads:** N/A — no endpoint, packet or `Network/` file touched.
- **Behavior change:** three visible differences, all in places where the old runtime replacement misbehaved. They were not restored, because restoring them means re-creating what the goal removes.
  1. **First visit to the server list:** the roster's Logo and the inert Create / Change Faction / READY / Delete / Settings buttons no longer show over the server card. Before, `f761ae6` left the trimmed authored chrome *active*, and nothing hid it until a roster had been shown, so it appeared on the first visit only. That was a second, unbound Character Select UI instance, which the goal names for removal.
  2. **First visit to the roster:** the Back button (120×105 at −860, 480) now appears. Before, `CharacterSelectChrome.Build` deferred-destroyed the authored chrome while `backToServersButton` still pointed at its Back button, so no Back button was built on the first visit (only from the second). That is a symptom of "scene objects replaced at runtime".
  3. **Transition bridge, frame 1 only:** the glass-blur UV is now Login's steady state, (0.31, 0.18, 0.37, 0.44), instead of a canvas that had not been sized yet. The bridge sits under the opaque outgoing canvas on that frame, so nothing visible changes.

  Items 1 and 2 **need the owner's confirmation**.
- **Unverified areas:**
  - Android / iOS / IL2CPP builds (no build module on this machine).
  - Rasterized output: the snapshot compares draw data and texels, not GPU-rendered pixels or the blur.
  - Prefab Mode and Inspector editing: batch mode only, no interactive Editor session.
  - Release-build gear hiding and the `HorizontalLayoutGroup` re-centring: the Editor is always a development build (`BuildMode` is compile-time).
  - `ScreenTouchTargetTests` now measures *active* controls only. The screens author every state and switch them with `SetActive`, and an inactive object is neither drawn nor raycast. This is why Character Select reads "1 of 15" (was "1 of 17").

---

## 6. Files Changed

- **Modified:**
  - Scenes: `Assets/Scenes/Login.unity`, `Assets/Scenes/CharacterSelect.unity`
  - Screens: `LoginScreen.cs`, `CharacterSelectScreen.cs`, `ScreenTransition.cs`, `GlassBackdrop.cs` (`GlassStyle` removed), `AssemblyInfo.cs`, all in `Assets/Scripts/UI/Screens/`
  - `Assets/Scripts/UI/CathedralAtmosphereEffect.cs` (doc comment only)
  - Tests: `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs`; `HostModalTests.cs`, `LoginFlowTests.cs`, `SessionManagerWiringTests.cs` in `Assets/Tests/PlayMode/Network/`; `ScreenPrefabRuntimeTests.cs`, `ScreenTouchTargetTests.cs` in `Assets/Tests/PlayMode/UI/`
- **Added:**
  - Prefabs: `Common/{ScreenCanvas,GlassCard,Popup,LoadingOverlay}.prefab`, `Login/{LoginScreen,ServerSelection,ServerConfigPopup}.prefab`, `CharacterSelect/{CharacterSelectionUI,CharacterSlot,CharacterInformation,CharacterActions,EmptyRosterPopup}.prefab`, all under `Assets/Prefabs/UI/`
  - Sprites: `Assets/UI/Screens/Screen_*.png` (17)
  - Scripts: `PlateButton.cs`, `ServerRowView.cs`, `PopupController.cs`, `ServerConfigPopup.cs`, `CharacterSlotView.cs`, `CharacterInformationView.cs`, `CharacterActionsView.cs`, `CharacterSelectionView.cs`, all in `Assets/Scripts/UI/Screens/`
  - Tests: `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs`, `Assets/Tests/PlayMode/UI/ScreenPrefabs.cs`
  - Every addition has its `.meta`.
- **Deleted:**
  - `Assets/Editor/ScreenPrefabBuilder.cs`
  - `Assets/Prefabs/UI/Screens/{LoginScreen,CharacterSelectScreen}.prefab`
  - `ScreenUi.cs`, `LoginChrome.cs`, `ScreenImageSkin.cs`, `CharacterSelectChrome.cs`, `CharacterSelectChromeView.cs`, `EternalReignLoginScreen.cs` (dead: referenced by nothing), all in `Assets/Scripts/UI/Screens/`
  - `Assets/Tests/EditMode/UI/CharacterSelectChromeTests.cs` (replaced by `CharacterSelectionLayoutTests.cs`, same assertions on the authored prefab)
  - Every deletion was confirmed unreferenced first: no GUID in any prefab, scene or settings file, and no code reference.

Screens code: 4,002 → 1,843 lines (`LoginScreen` 559 → 224, `CharacterSelectScreen` 714 → 403).

The one-shot bake (`ScreenEditorFirstMigration`) ran once in batch mode and was deleted; it is not in the tree. `ProjectSettings.asset` (a package dropped `SENTIS_ANALYTICS_ENABLED`) and `shaiya-mobile.slnx` (project order) were rewritten by Unity during the batch runs and were restored to HEAD.

---

## 7. Deliberately Not Done

- `ToastNotification.prefab` — no toast exists today; it would be new behavior → `/webkit-specify`.
- Character Select scene Environment / Lighting / Character Spawn Points — 3D character presentation is new behavior → `/webkit-specify`.
- Moving server selection into the Login scene — changes Flow 1 (where the scene boundary falls) → `/webkit-specify`. `ServerSelection.prefab` is in `Prefabs/UI/Login/` as requested, but stays mounted in the Character Select screen where the flow runs it.
- `AuthenticationService` / `CharacterService` / `SceneLoader` — `LoginClient` and `GameClient` already are those services, and `NetworkSessionManager.LoadScene` is the scene seam. Wrapping them adds a layer that moves no responsibility.
- Renaming `LoginScreen` / `CharacterSelectScreen` to `*Controller` — they already are the controllers; renaming churns 30+ spec and report references for no structural gain.
- `Networking/`, `Authentication/`, `Characters/`, `Utilities/` folders — `mobile-game.md` §1 fixes `Assets/Scripts/Network/`, and the skill forbids a new folder hierarchy. The scenes already are `Assets/Scenes/Login.unity` and `CharacterSelect.unity`.
- The Remember Me toggle is read by nothing — wiring it to `SessionStore` is new behavior (spec §13 allows remembering the account at the player's choice) → `/webkit-specify`.
- The Remember Me box and check render as plain white squares: their rounded sprites were drawn at runtime and never recorded by `84a4bdb`. Preserved as-is; visual defect → `/webkit-investigate`, then `/webkit-fix`.
- The touch-target defects (six Login controls under 48 dp; the roster Back button at 40 dp) are preserved → `/webkit-fix` (design review).
- `Login.unity` has been `enabled: 0` in `EditorBuildSettings` since `84a4bdb`, so a player build starts at Character Select, whose return-to-login cannot load. Left alone (build settings, likely a deliberate temporary state) → the owner, or `/webkit-investigate`.
- Spec §14 still says "screens build their UI at runtime only (code-review v1 #5)". That has been contradicted since `84a4bdb` and is now fully superseded; its intent (nothing writes to a scene in edit mode) still holds → `/webkit-specify` to reword. The spec is not edited here.
- The 4.3 MB of screen art in `Assets/Resources/` (verify v1 Improvement #1) — the screens no longer load any of it by name, so moving it out of `Resources/` is now possible. Out of scope.
- The TMP fallback font asset was already modified before this run (task.md: deliberate, awaiting its own `chore(unity):` commit). Left untouched.
- `InputAllocationTests.AC17` failed in 1 of 3 runs, on frame 240 → `/webkit-investigate` (flaky GC assertion).

<!-- Run history -->
