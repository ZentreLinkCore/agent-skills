# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Branch | `T00006` (base `origin/main` `2301c6c`, `HEAD` `ee09de1`, `774` files changed, `+270778`/`-26403` lines) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-11-18 |
| Review Run | v1.1 — fix pass 2026-11-18 by `/webkit-fix`: Findings #1–#2 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED WITH COMMENTS (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-18): Findings #1–#2 fixed by `/webkit-fix` and confirmed by their own scenarios. The core `T00006` C# gameplay systems, binary packet handling, Entity/World pooling, and `tools/DevServer/` Python world simulation are well-structured with clean zero-allocation hot loops, defensive `PacketSpanReader.Ok` parsing, and thread-locked server state. Both **HIGH** findings (`DeathRespawnPopup` / `m_DeathPrompt` wiring in `World.unity` with a `Resources/UI/DeathRespawnPopup` player-build fallback, and `ShaiyaPcHudStyler` portrait `RenderTexture` release + `Texture2D`/`Sprite` caching) are now fixed and verified by regression tests; only optional **MEDIUM** (#3–#4) and **LOW** (#5) items remain open.

---

## Changed Areas

- **Frontend:** `Assets/Scripts/Combat/*` (`WorldBootstrap`, `PlayerLocomotion`, `PositionReconciler`, `TargetLockController`, `TapTargetPicker`, `SkillCaster`, `DeathController`, `DamageFloater`, `DamageFloaterPool`, `MountRideController`, `PcCombatEffectCatalog`, `PcCombatEffectPlayer`, `ShaiyaPcHudStyler`, `ShaiyaPcInventoryModal`, `ShaiyaDayNightCycle`, `ShaiyaGrassRenderer`, `ShaiyaSkyAndEffects`, `ShaiyaWaterAnimator`), `Assets/Scripts/Entities/*` (`EntitySyncService`, `EntityRegistry`, `EntityMeshLoader`, `MobEntity`, `PlayerEntity`, `WorldHealthBar`, `ArmorPartEquipment`, `ArmorSetLookup`, `CapeEquipment`, `MountEquipment`, `Map1NpcLabels`), `Assets/Scripts/Input/{OrbitCamera,WorldTapInput,CombatActionWheel,MobileInputManager,VirtualJoystick,UtilityAction}.cs`, `Assets/Scripts/UI/{Hud/StatusHud,Hud/SideUtilityBar,Screens/NetworkSessionManager,Screens/CharacterSelectScreen,Screens/CharacterDaisPreview,Screens/LoadingOverlayView,Screens/PcWeaponGlowCatalog,Screens/PcWeaponGlowPlayer}.cs`, `Assets/Scenes/{World,CharacterSelect,Bootstrap}.unity`, `Assets/Prefabs/**`
- **Backend:** Client binary TCP serialization/dispatch (`Assets/Scripts/Network/{PacketSerializer,GameClient,OpcodeTable,State/WorldState,State/PlayerState,State/ServerPlayerStateProvider}.cs`, `Assets/Resources/Network/opcodes.json`) + local development Python server (`tools/DevServer/{world.py,dev_server.py,test_world.py,test_dev_server.py}`)
- **Database:** Read-only `gamedefs.db` loader (`Assets/Scripts/Data/GameDatabase.cs` native macOS/iOS SQLite fallback & `ResetForTests()`) + `tools/DevServer/enchant_fighter_spear.sql`
- **Other:** Binary format readers (`Assets/Scripts/Formats/Shaiya*.cs`), `Assets/Scripts/Core/ObjectPool.cs`, `Assets/Editor/**`, `Assets/Tests/{EditMode,PlayMode,Shared}/**`, `Assets/Art/**`, `CHANGELOG.md`, `ProjectSettings/**`, `Packages/**`

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Combat / UI — `DeathRespawnPopup` missing from `World.unity` and `#if UNITY_EDITOR` fallback builds an invisible, untappable modal in player builds
- **File:** [WorldBootstrap.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L614-L669)
- **Line:** 614–654
- **Issue:** `WorldSceneBuilder.cs:422-428` contains code to instantiate `Assets/Prefabs/UI/Common/Popup.prefab` as `DeathRespawnPopup` under `SafeAreaPanel`, yet neither `Assets/Scenes/World.unity` nor `Assets/Prefabs/UI/HUDCanvas.prefab` currently contains `DeathRespawnPopup` or a serialized `m_DeathPrompt` (`grep -nE "DeathRespawnPopup|m_DeathPrompt"` returned zero matches). In Editor PlayMode, `EnsureDeathPrompt()` masks this via `#if UNITY_EDITOR UnityEditor.AssetDatabase.LoadAssetAtPath(...)` (`WorldBootstrap.cs:629-640`). In any device/standalone build (`!UNITY_EDITOR`), the `#if UNITY_EDITOR` block compiles out and execution falls into `:641-653`, instantiating a bare `RectTransform` (`DeathRespawnPopup`) with a zero-size `RespawnButton` that has no `Image` (`targetGraphic == null`), no background, and null `Title`/`Message` TMP labels (`WireHeadlessDeathPopup` sets only `primaryButton`).
- **Why It Matters:** On an Android/iOS build, a killed player enters `Death.IsDead == true` (`Death.CanAct == false`), cannot see a death dialog, and has no raycastable button surface to confirm respawn — permanently soft-locking gameplay on death.
- **Recommended Fix:** Instantiate `DeathRespawnPopup` (`Popup.prefab`) inside `World.unity` via `WorldSceneBuilder.InstantiateHud()` and assign `m_DeathPrompt` on `[WorldBootstrap]`, or promote a respawn popup prefab into `Assets/Resources/UI/` and load it via `Resources.Load<GameObject>` so device builds never rely on `#if UNITY_EDITOR` or the empty headless fallback (keeping the bare fallback only when neither scene object nor Resources prefab exists).
- **Resolution:** ✅ FIXED — 2026-11-18, `/webkit-fix`: wired `DeathRespawnPopup` (`Popup.prefab`) and `m_DeathPrompt` in `World.unity` via `WorldSceneBuilder.WireDeathPromptInWorldScene()`, authored `Assets/Resources/UI/DeathRespawnPopup.prefab`, and loaded `UI/DeathRespawnPopup` via `Resources.Load` in `WorldBootstrap.EnsureDeathPrompt()` (`WorldBootstrap.cs:628-638`, `WorldSceneBuilder.cs:234,383-482`). Test: `WorldSceneTests.TheWorldScene_HasWiredDeathRespawnPopup_AndResourcesFallback` & `DeathRespawnTests.WorldBootstrap_WithoutScenePrompt_UsesAuthoredPopupFromResources_WithVisibleTitleMessageAndButton` (failed before, pass now).

#### Finding #2

- **Finding:** Rendering / Memory — Unmanaged GPU `RenderTexture` and `Texture2D` instances leaked across scene reloads in `ShaiyaPcHudStyler`
- **File:** [ShaiyaPcHudStyler.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs#L170-L197)
- **Line:** 76–82, 100–114, 181, 1081–1111
- **Issue:** `ShaiyaPcHudStyler.BuildPortrait` (`:181`) creates `new RenderTexture(128, 128, 16) { name = "PlayerFace" }` for `PortraitCamera.targetTexture`, and `ShaiyaPcHudStyler.Reset()` (`:1081-1111`) clears the static flags/fields without tracking, calling `.Release()`, or calling `UnityEngine.Object.Destroy` on that `RenderTexture`. Likewise, `ShaiyaPcHudStyler.Load(file)` (`:76-82`) and `Disc(128)` (`:100-114`) allocate new unmanaged `Texture2D` and `Sprite` instances on every call (invoked across `StylePlayerFrame`, `StyleTargetFrame`, `StyleMinimap`, `StyleMenuButtons`, `StyleExpAndBlessBars`, `StyleControlIcons`, `UpdateTargetElement`, and `ShaiyaPcInventoryModal.BuildUi`) with no cache reuse or destruction on `Reset()`.
- **Why It Matters:** Returning to Character Select and re-entering `World` leaks an unmanaged `128×128` GPU `RenderTexture` and multiple `Texture2D` allocations on every transition, causing progressive native/VRAM growth on mobile devices (whereas `ShaiyaPcInventoryModal.OnDestroy` properly releases its own `_previewTex`).
- **Recommended Fix:** Track the portrait `RenderTexture` (`_portraitRt`) and any generated textures/sprites in `ShaiyaPcHudStyler`, call `_portraitRt.Release()` + `UnityEngine.Object.Destroy(_portraitRt)` inside `ShaiyaPcHudStyler.Reset()` (and invoke `ShaiyaPcHudStyler.Reset()` from `WorldBootstrap.OnDestroy()`), and cache decoded `Load(file)` textures/disc textures by filename so repeated `Apply(...)` / scene entries reuse existing `Texture2D` instances instead of reallocating native memory.
- **Resolution:** ✅ FIXED — 2026-11-18, `/webkit-fix`: tracked `_portraitRt` and `_portraitCam` in `ShaiyaPcHudStyler`, released/destroyed `_portraitRt` in `ShaiyaPcHudStyler.Reset()`, invoked `ShaiyaPcHudStyler.Reset()` from `WorldBootstrap.OnDestroy()`, replaced EditMode-unsafe `Object.Destroy` calls with `SafeDestroy`, and cached `Load(file)`, `Disc(size)`, and `Crop(...)` assets (`ShaiyaPcHudStyler.cs:72-193,251-285,403,1208-1231`, `WorldBootstrap.cs:732-736`). Test: `PcHudLayoutTests.Load_And_Disc_ReuseCachedTextures_AcrossResetAndApply` & `HudVisualTests.ShaiyaPcHudStyler_Reset_ReleasesAndDestroysPortraitRenderTexture` (failed before, pass now).

### MEDIUM

#### Finding #3

- **Finding:** Mobile UI Architecture — `ShaiyaPcInventoryModal` constructs production UI procedurally in C# instead of using an authored prefab
- **File:** [ShaiyaPcInventoryModal.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs#L295-L490)
- **Line:** 295–490, 981–1053
- **Issue:** Violates `.agents/rules/conditional/mobile-game.md §2.B` ("Prefab-First Architecture (Never Hardcode UI in C#)"): unlike `LoadingOverlay.prefab` + `LoadingOverlayView.cs`, `ShaiyaPcInventoryModal.BuildUi` constructs its `Canvas`, `GraphicRaycaster`, 17 equipment slots, 24 bag slots, 5 tabs, tooltips, and action buttons via `new GameObject(...)` and pixel math in C#, while holding uncleaned static `IconAtlases`/`IconSprites` dictionaries across scene reloads.
- **Recommendation:** Author `ShaiyaPcInventoryModal.prefab` with `[SerializeField]` slot/tab/label bindings (following `LoadingOverlay.prefab` + `LoadingOverlayView.cs`) when wiring server inventory mutations in `T00009`, and release procedural `_solidSprite` / dynamic textures on cleanup.
- **Resolution:** Open

#### Finding #4

- **Finding:** Performance / Maintainability — Redundant per-frame `GameDatabase.TryGetItem` lookup in `WorldBootstrap.Update()` and monolithic `WorldBootstrap.cs` (`2,817` lines)
- **File:** [WorldBootstrap.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L737-L740)
- **Line:** 737–740, 1878–1903
- **Issue:** Violates `.agents/rules/conditional/code-quality.md §1` (single responsibility / past ~40 lines per logical unit). `WorldBootstrap.Update()` calls `ResolveEquippedAttackRange()` every frame (`60+ Hz`) when `PrimaryAttack.SkillId == 0`, performing a dictionary lookup on `GameDatabase.Instance.TryGetItem` even when equipment has not changed. At `2,817` lines, `WorldBootstrap` also combines scene bootstrapping, input binding, skill casting, mount summon/riding/bone sync, armor/cape/glow sync, death/respawn UI, minimap/HUD sync, and offline combat simulation in one class.
- **Recommendation:** Update `PrimaryAttack.AttackRange` once on character load (`EquipLocalPlayer`) and equipment change (`RefreshEquipmentVisuals`) rather than every `Update()` frame, and extract cohesive subsystems (mount riding presenter, offline editor combat loop, death prompt view) into focused components.
- **Resolution:** Open

### LOW

#### Finding #5

- **Finding:** Style / Documentation — Interleaved private fields, stale `(0 to 2)` page doc comments, and dead initializer in `CombatFlowTests`
- **File:** [CombatActionWheel.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs#L31)
- **Line:** `WorldBootstrap.cs:257-259,1424-1432,1585,2510-2519`, `MobileInputManager.cs:149,202,208`, `CombatActionWheel.cs:31,274`, `CombatFlowTests.cs:375`
- **Suggestion:** Per `code-quality.md §5` & `§6`, consolidate interleaved mid-class fields to the top of `WorldBootstrap` and `MobileInputManager`, update stale `(0 to 2)` / `("1/3", "2/3", "3/3")` docstrings to match `SkillPageCount == 5`, and remove the dead `startX = activeBars[0].Target != null ? 0f : 0f;` assignment overwritten at `CombatFlowTests.cs:382`.
- **Resolution:** Open

### INFO

- **Observation — Not reviewed in detail (> 40 files diff rule):** Branch `T00006` modifies `774` files against `origin/main` (`2301c6c`). Full line-by-line inspection covered the high-risk runtime core (`Assets/Scripts/{Network,Combat,Entities,Data,Core,Input,UI/Screens,UI/Hud}/*`, `WorldSceneBuilder.cs`, `PcCombatEffectsBuilder.cs`, `tools/DevServer/{world.py,dev_server.py}`). The remaining `33` Editor asset-pipeline scripts (`Assets/Editor/AssetPipeline/**`, `TerrainBuilder.cs`, `WorldPropBuilder.cs`, `HudStyleBuilder.cs`, `ScaffoldBuilder.cs`), binary format decoders (`Assets/Scripts/Formats/Shaiya*Reader.cs`), environment scripts (`ShaiyaDayNightCycle.cs`, `ShaiyaGrassRenderer.cs`, `ShaiyaSkyAndEffects.cs`, `ShaiyaWaterAnimator.cs`), `484` asset/prefab/scene/meta YAML files, and non-HUD `Assets/Tests/**` fixtures were checked via targeted grep and test execution (`EditMode !ArtPipeline` `749/749`, `ArtPipeline` `104/104` on `f0da464`, `PlayMode` `225/228` with `0` failed, `DevServer` `74/74`), not line-by-line review.

---

## Positive Feedback

- `ObjectPool<T>` ([ObjectPool.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Core/ObjectPool.cs)) combined with concrete struct enumerators on `EntityRegistry.GetEnumerator()` and `WorldState.GetEnumerator()` eliminates hot-path GC allocations and is verified allocation-free by `FrameBudgetTests`.
- `PacketSerializer` ([PacketSerializer.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs)) and `GameClient` ([GameClient.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Network/GameClient.cs#L380-L455)) validate every payload with `PacketSpanReader.Ok`, guard sequence ordering against stale updates (`WorldState.cs:90-95`), deduplicate unknown entity/opcode warnings, and mark every new wire entry `"provisional": true` in [opcodes.json](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Resources/Network/opcodes.json#L18-L26).
- `EntitySyncService.ForgetRecycled` ([EntitySyncService.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Entities/EntitySyncService.cs#L149-L157)) and `WorldBootstrap.TakeHealthBar` ([WorldBootstrap.cs](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L400-L420)) prevent stale entity/nameplate aliasing when pooled instances wrap at capacity.
- `tools/DevServer/world.py` and `dev_server.py` enforce explicit `threading.RLock()` / `_sessions_lock` / `_clients_lock` synchronization and keep server authority over damage, kills, leashing, and respawn coordinates.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings (after fix pass v1.1; optional MEDIUM #3–#4 and LOW #5 remain open).

<!-- Run history -->
- v1 — 2026-11-18 — 0 CRITICAL, 2 HIGH, 2 MEDIUM, 1 LOW — CHANGES REQUIRED
