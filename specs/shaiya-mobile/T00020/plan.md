# Implementation Plan — Cosmetic Asset Library and Item Mall Expansion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00020 |
| Feature Name | Cosmetic Asset Library and Item Mall Expansion |
| Specification | `.agents/specs/shaiya-mobile/T00020/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 1 |
| Created Date | 2026-12-03 |
| Plan Status | Implemented; validation pending |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile/Assets/` and `ProjectSettings/`; source Git repository is `shaiya-mobile`, currently clean on T00008 |
| Backend | Existing Python `tools/DevServer/world.py`, session dispatch in `dev_server.py` |
| Frontend | Unity 6000.6.7f1 / C# existing Data/UI/Combat asmdefs and entity components |
| HTTP client | N/A — existing socket packets, no new HTTP API |
| State | Existing player providers and `ItemMallCard` selection; new shared CosmeticCatalog metadata |
| Database conventions | Existing SQLite item_defs/product_defs, static export; authoritative server owns balances/inventory; no new schema |
| Design system | Existing ItemMallCard prefab and `Assets/Editor/CardUIPrefabBuilder.cs`; prefab-first mobile UI |
| Reference implementation | Existing Shaiya asset builders, ItemMallPreviewLoadout/VisualBridge, ShaiyaItemIconLoader, world.py mall_buy |
| Checks | Unity compilation and affected Test Runner suites; Python unit tests; final graph refresh/version step under implementation workflow |
| Tests | `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'`; Unity ItemMall/Cosmetic/Title/affected-entity tests, then required final EditMode/PlayMode run; existing Windows runner tools/run-tests.ps1; record actual macOS Unity command |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Mall browsing/purchase/prefab | Graphify explain ItemMallCard; source sections 185, 859, 1091 | ItemMallCard, CardUIPrefabBuilder, existing prefab/tests | EXTEND |
| Preview identity and cosmetic slots | Graphify explain ItemMallPreviewLoadout; source lines 30–165; VisualBridge | Existing preview/loadout/bridge | EXTEND |
| Native data/catalog | SQLite read-only schema/count scan; GameDatabase product_defs search; world.py loader | Existing item_defs and product_defs; 105 products | REUSE; no new pricing authority or SQL seed |
| Exact runtime appearance | PetFollowerVisual ResolvePetModel; EquippedCosmeticVisuals ResolveAuraId/RebuildWings; entity filename search | Existing entity/equipment components and builders | EXTEND |
| Icons/effects | UI icon/effect filename search; ShaiyaItemIconLoader and PcCombatEffectPlayer source | Existing icon loader, pooled effect player and builder | EXTEND |
| Cross-source registry/import | AssetPipeline files and Resources/Data scan; Galeria catalog/gear and representative JSON reads | Native builders; no cross-source registry or Galeria reader | CREATE CosmeticCatalog.cs, CosmeticLibraryBuilder.cs and GaleriaModelReader.cs because source JSON formats and cross-source identities are not covered |
| Animated title decode/render | Targeted title filenames and entity source searches; Core manifest/file verification | 6 PNG + 6 GIF assets; text-only side panel; no equipped artwork component | CREATE TitleFrameDecoder.cs and EquippedTitleVisual.cs; existing text profile is not animated artwork rendering |
| Generated outputs | Existing tools staging manifest and Resources conventions | Native staging complete; community data external; runtime cosmetic registry absent | CREATE staging-community inputs, cosmetic-coverage.json, cosmetics.json and Resources/Cosmetics generated outputs |
| Import/registry/visual regression tests | Existing ItemMallCardTests, ItemMallCharacterPreviewTests, mount tests, Python suites | Existing fixtures for extended code; no new reader/registry/title coverage | EXTEND existing tests; CREATE named CosmeticLibraryBuilderTests, GaleriaModelReaderTests, TitleFrameDecoderTests, CosmeticCatalogTests, CosmeticEquipmentTests, CosmeticAuraTests, EquippedTitleVisualTests and CosmeticMallFlowTests for new contracts |

---

## 3. File Change Map

Every newly generated Unity asset and script also receives its normal `.meta`; source archives remain read-only. Paths below are relative to `shaiya-mobile`.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)`; `tools/asset-extractor/staging-community/ (new source-input folder)`; `tools/asset-extractor/cosmetic-coverage.json (new generated report)` | Create / Modify | TASK-01 | FR-01, FR-02, FR-04, NFR-03, NFR-04 |
| 2 | `Assets/Editor/AssetPipeline/GaleriaModelReader.cs (new)` | Create / Modify | TASK-02 | FR-01, FR-04 |
| 3 | `Assets/Editor/AssetPipeline/TitleFrameDecoder.cs (new)` | Create / Modify | TASK-03 | FR-05 |
| 4 | `Assets/Scripts/Data/CosmeticCatalog.cs (new)`; `Assets/Scripts/Data/GameDatabase.cs`; `Assets/StreamingAssets/Data/cosmetics.json (new generated asset)` | Create / Modify | TASK-04 | FR-01, FR-02, FR-03, NFR-01, NFR-04 |
| 5 | `tools/DevServer/world.py`; `tools/DevServer/test_dev_server.py`; `tools/DevServer/test_world.py` | Modify | TASK-05 | FR-03, FR-07, NFR-01, NFR-05 |
| 6 | `Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)`; `Assets/Editor/AssetPipeline/WeaponArtBuilder.cs`; `Assets/Editor/AssetPipeline/CostumeAndWingBuilder.cs`; `Assets/Editor/AssetPipeline/MonsterArtBuilder.cs`; `Assets/Editor/AssetPipeline/MountArtBuilder.cs`; `Assets/Resources/Cosmetics/ (new generated assets)` | Create / Modify | TASK-06 | FR-01, FR-04, FR-05, NFR-03, NFR-04 |
| 7 | `Assets/Scripts/Entities/PetFollowerVisual.cs`; `Assets/Scripts/Entities/EquippedCosmeticVisuals.cs`; `Assets/Scripts/Entities/MountEquipment.cs`; `Assets/Scripts/Entities/ArmorPartEquipment.cs`; `Assets/Scripts/Entities/PlayerEntity.cs` | Modify | TASK-07 | FR-02, FR-04, FR-07 |
| 8 | `Assets/Editor/World/PcCombatEffectsBuilder.cs`; `Assets/Scripts/Combat/PcCombatEffectPlayer.cs`; `Assets/Scripts/Entities/EquippedCosmeticVisuals.cs`; `Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)` | Create / Modify | TASK-08 | FR-06, NFR-02, NFR-05 |
| 9 | `Assets/Scripts/Entities/EquippedTitleVisual.cs (new)`; `Assets/Scripts/Entities/PlayerEntity.cs` | Create / Modify | TASK-09 | FR-02, FR-05, NFR-02 |
| 10 | `Assets/Scripts/UI/Components/ShaiyaItemIconLoader.cs`; `Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)` | Create / Modify | TASK-10 | FR-04 |
| 11 | `Assets/Scripts/UI/Cards/ItemMallCard.cs`; `Assets/Tests/EditMode/UI/ItemMallCardTests.cs` | Modify | TASK-11 | FR-03, FR-07, NFR-02, NFR-05 |
| 12 | `Assets/Scripts/UI/Components/ItemMallCharacterPreview.cs`; `Assets/Scripts/UI/Components/ItemMallPreviewLoadout.cs`; `Assets/Scripts/Combat/ItemMallPreviewVisualBridge.cs`; `Assets/Tests/EditMode/UI/ItemMallCharacterPreviewTests.cs` | Modify | TASK-12 | FR-02, FR-04, FR-05, FR-06 |
| 13 | `Assets/Editor/CardUIPrefabBuilder.cs`; `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | Modify | TASK-13 | FR-03, FR-05, NFR-02 |
| 14 | `Assets/Tests/PlayMode/UI/CosmeticMallFlowTests.cs (new)`; `generated coverage/registry/runtime assets from prior tasks` | Create / Modify | TASK-14 | AC-01–AC-20 |

---

## 4. Phase 1 — Preparation

- **Goal:** Index and decode local source data with verified eligibility.
- **Exit check:** Source reader/index tests pass.

- [x] **TASK-01 — Index all eligible source cosmetics**
  - **Files:** Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new); tools/asset-extractor/staging-community/ (new source-input folder); tools/asset-extractor/cosmetic-coverage.json (new generated report)
  - **Change:** Index Core/Fawkes/Galeria wearable records and dependency hashes; bring community inputs into the mobile tools folder; reconcile source counts. Restrict Galeria weapons to the 82 skin:1 records; never turn ordinary weapons/shields into custom products.
  - **Test:** Assets/Tests/EditMode/UI/CosmeticLibraryBuilderTests.cs (new): source eligibility, explicit conflict report, source path safety, counts and repeat-import identity.
  - **Covers:** FR-01, FR-02, FR-04, NFR-03, NFR-04
  - **Depends on:** None
  - **Done when:** All eligible source records accounted for; unsafe/conflicting records identified; repeat-import and path tests pass.

- [x] **TASK-02 — Read converted Galeria meshes, rigs, and animations**
  - **Files:** Assets/Editor/AssetPipeline/GaleriaModelReader.cs (new)
  - **Change:** Decode the verified parts/tex/anims/attachment data, source coordinate transforms, bone weights, transparency and family/class/gender variants; reject malformed dependencies explicitly.
  - **Test:** Assets/Tests/EditMode/UI/GaleriaModelReaderTests.cs (new): representative static/skinned assets, animation, alpha, attachment transforms, corrupt data and bounds.
  - **Covers:** FR-01, FR-04
  - **Depends on:** TASK-01
  - **Done when:** Representative assets produce validated Unity mesh/rig/material data; malformed sources produce named failures; tests pass.

- [x] **TASK-03 — Decode static and animated title artwork**
  - **Files:** Assets/Editor/AssetPipeline/TitleFrameDecoder.cs (new)
  - **Change:** Import Core 6 PNG and 6 GIF files with frame delays, disposal, alpha, loop data and stable source keys.
  - **Test:** Assets/Tests/EditMode/UI/TitleFrameDecoderTests.cs (new): 12 real source records, frame disposal/nonuniform timing, malformed GIF, alpha and aspect ratio.
  - **Covers:** FR-05
  - **Depends on:** TASK-01
  - **Done when:** All 12 source title records are accounted for and decoding tests pass.

---

## 5. Phase 2 — Backend

- **Goal:** Finish shared data, authoritative availability guards and generated library before UI integration.
- **Exit check:** Registry/import and server tests pass; existing products unchanged.

- [x] **TASK-04 — Create shared registry and load verified product bindings**
  - **Files:** Assets/Scripts/Data/CosmeticCatalog.cs (new); Assets/Scripts/Data/GameDatabase.cs; Assets/StreamingAssets/Data/cosmetics.json (new generated asset)
  - **Change:** Load the spec schema, resolve source identity and verified native item bindings, preserve every original product value, expose unavailable reasons and optional existing product codes. A missing price differs from an existing zero-cost product.
  - **Test:** Assets/Tests/EditMode/UI/CosmeticCatalogTests.cs (new): semantic ID collision, unpriced/zero-cost distinction, all 105 original products unchanged and unknown mapping behavior.
  - **Covers:** FR-01, FR-02, FR-03, NFR-01, NFR-04
  - **Depends on:** TASK-01
  - **Done when:** Registry and catalog tests pass; no original item/product mutation or schema migration.

- [x] **TASK-05 — Enforce registry availability in authoritative purchases**
  - **Files:** tools/DevServer/world.py; tools/DevServer/test_dev_server.py; tools/DevServer/test_world.py
  - **Change:** Read shared registry alongside existing static definitions; preflight cosmetic availability/rewards and validate existing request fields before debit. Keep current response packets, product pricing and persistence hooks.
  - **Test:** Extend existing Python suites for unavailable/unknown product, currency/quantity bounds, bundle capacity, exact rewards/costs and unchanged state on every rejection.
  - **Covers:** FR-03, FR-07, NFR-01, NFR-05
  - **Depends on:** TASK-04
  - **Done when:** Affected Python purchase and equipment tests pass with disposable fixtures; live SQL remains untouched.

- [x] **TASK-06 — Generate the runtime asset library**
  - **Files:** Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new); Assets/Editor/AssetPipeline/WeaponArtBuilder.cs; Assets/Editor/AssetPipeline/CostumeAndWingBuilder.cs; Assets/Editor/AssetPipeline/MonsterArtBuilder.cs; Assets/Editor/AssetPipeline/MountArtBuilder.cs; Assets/Resources/Cosmetics/ (new generated assets)
  - **Change:** Reuse existing builders for Core/Fawkes formats and the Galeria reader for converted sources. Output stable metadata, meshes, rigs, clips, materials, sprite/title frame assets and per-source dependency results.
  - **Test:** CosmeticLibraryBuilderTests: repeat imports preserve keys/GUIDs, custom-only source eligibility, variant counts and explicit missing-dependency outcomes.
  - **Covers:** FR-01, FR-04, FR-05, NFR-03, NFR-04
  - **Depends on:** TASK-02, TASK-03, TASK-04
  - **Done when:** Generated runtime library exists and source coverage reconciles; all import tests pass.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Connect verified cosmetics to existing visuals, mall and prefab UI.
- **Exit check:** Affected Unity compilation, preview, equipment and mall suites pass.

- [x] **TASK-07 — Apply exact cosmetic and skin mappings in the world**
  - **Files:** Assets/Scripts/Entities/PetFollowerVisual.cs; Assets/Scripts/Entities/EquippedCosmeticVisuals.cs; Assets/Scripts/Entities/MountEquipment.cs; Assets/Scripts/Entities/ArmorPartEquipment.cs; Assets/Scripts/Entities/PlayerEntity.cs
  - **Change:** Use shared registry for pets, wings, mounts and costumes; remove unverified wrapping/clamping behavior. Apply weapon/shield skins through slots 19/20 and preserve slots 5/6, combat class, stats and restrictions.
  - **Test:** Assets/Tests/EditMode/UI/CosmeticEquipmentTests.cs (new), plus existing mount/equipment tests: exact mappings, unknown entries, race/sex/job compatibility, skin/stat invariance and cleanup.
  - **Covers:** FR-02, FR-04, FR-07
  - **Depends on:** TASK-05, TASK-06
  - **Done when:** World mapping tests pass; custom skin equip changes appearance only; no unrelated fallback visual appears.

- [x] **TASK-08 — Import and equip verified source aura effects**
  - **Files:** Assets/Editor/World/PcCombatEffectsBuilder.cs; Assets/Scripts/Combat/PcCombatEffectPlayer.cs; Assets/Scripts/Entities/EquippedCosmeticVisuals.cs; Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)
  - **Change:** Reuse effect parser/player for verified aura dependencies and attachment behavior; include AbsortionAura.EFT coverage; report unsupported records; bound emitters and clear on preview replacement/unequip.
  - **Test:** Assets/Tests/EditMode/UI/CosmeticAuraTests.cs (new): dependency failures, actual mapped identity, existing four products, repeated replace/unequip cleanup.
  - **Covers:** FR-06, NFR-02, NFR-05
  - **Depends on:** TASK-06, TASK-07
  - **Done when:** Source aura accounted for, supported mapped auras replay correctly, unresolved effects blocked, aura tests pass.

- [x] **TASK-09 — Display exact static and animated equipped titles**
  - **Files:** Assets/Scripts/Entities/EquippedTitleVisual.cs (new); Assets/Scripts/Entities/PlayerEntity.cs
  - **Change:** Render cached billboard sprites/frame sequences using registry mapping and original GIF delays; synchronize preview/world/equip/reconnect; clear on removal. Preserve text-only title items.
  - **Test:** Assets/Tests/EditMode/UI/EquippedTitleVisualTests.cs (new): frame timing, aspect ratio, alpha, single active title, removal and restoration.
  - **Covers:** FR-02, FR-05, NFR-02
  - **Depends on:** TASK-03, TASK-06, TASK-07
  - **Done when:** All title rendering tests pass; no text-to-art association is fabricated.

- [x] **TASK-10 — Resolve matching cosmetic icons**
  - **Files:** Assets/Scripts/UI/Components/ShaiyaItemIconLoader.cs; Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs (new)
  - **Change:** Use verified source icon indices or actual generated cosmetic thumbnails keyed by source; retain verified native item icon behavior for original products.
  - **Test:** Assets/Tests/EditMode/UI/CosmeticCatalogTests.cs (new): distinct icon mapping, unknown icon state, no stale icon after selection change.
  - **Covers:** FR-04
  - **Depends on:** TASK-06
  - **Done when:** Icon tests pass and representative title, aura, pet, wing and skin icons match their assets.

- [x] **TASK-11 — Expose categories and setup-pending cosmetics in Item Mall**
  - **Files:** Assets/Scripts/UI/Cards/ItemMallCard.cs; Assets/Tests/EditMode/UI/ItemMallCardTests.cs
  - **Change:** Merge source-backed visual entries with optional existing products; add specified categories; search/paginate setup-pending entries; disable purchases with exact reasons; retain original prices/bundles and single pending request. Never use online failure as local purchase success.
  - **Test:** Extend ItemMallCardTests: all categories, empty search, missing price versus zero, original products, custom-only weapons/shields, blocked eligibility and pending/online rejection.
  - **Covers:** FR-03, FR-07, NFR-02, NFR-05
  - **Depends on:** TASK-04, TASK-05, TASK-10
  - **Done when:** Mall tests pass, every eligible entry is discoverable, setup-pending entries cannot be purchased.

- [x] **TASK-12 — Synchronize preview with registry and cosmetic slots**
  - **Files:** Assets/Scripts/UI/Components/ItemMallCharacterPreview.cs; Assets/Scripts/UI/Components/ItemMallPreviewLoadout.cs; Assets/Scripts/Combat/ItemMallPreviewVisualBridge.cs; Assets/Tests/EditMode/UI/ItemMallCharacterPreviewTests.cs
  - **Change:** Preview source assets awaiting price/item setup without pretending they are purchasable. Use exact shared variants, titles, auras and skins; preserve base combat equipment and clear unavailable/previous models.
  - **Test:** Extend ItemMallCharacterPreviewTests: exact preview/world registry identity, cosmetic slots 19/20, unchanged underlying gear/stats, title timing and missing variants.
  - **Covers:** FR-02, FR-04, FR-05, FR-06
  - **Depends on:** TASK-07, TASK-08, TASK-09, TASK-11
  - **Done when:** Preview tests pass; selecting different entries never leaves stale or substituted visuals.

- [x] **TASK-13 — Author updated mall presentation in prefabs**
  - **Files:** Assets/Editor/CardUIPrefabBuilder.cs; Assets/Prefabs/UI/Cards/ItemMallCard.prefab
  - **Change:** Extend existing prefab builder/category controls and unavailable-state presentation; preserve safe area, scrolling and minimum touch targets; use existing title artwork with natural aspect ratio.
  - **Test:** Extend existing mall prefab/PlayMode assertions and manually inspect full collection on mobile landscape layout.
  - **Covers:** FR-03, FR-05, NFR-02
  - **Depends on:** TASK-11, TASK-12
  - **Done when:** Prefab bindings resolve, all categories accessible, availability messages readable and existing mall UI tests pass.

---

## 7. Phase 4 — Validation

- **Goal:** Exercise every acceptance criterion and report exact validation results.
- **Exit check:** Acceptance walk complete and required tests/manual checks recorded.

- [ ] **TASK-14 — Verify full coverage, commerce, appearance, and mobile browsing**
  - **Files:** Assets/Tests/PlayMode/UI/CosmeticMallFlowTests.cs (new); generated coverage/registry/runtime assets from prior tasks
  - **Change:** Add cross-system representative flows, reconcile full source coverage, run affected then final required suites, perform MT-01–MT-03 and report measured results/limits. Complete version step only after required validation passes.
  - **Test:** Cross-system tests: confirmed purchase→inventory→skin/cosmetic equip→reconnect, exact configured costs, rejected purchases unchanged, page/model lifecycle bounds.
  - **Covers:** AC-01–AC-20
  - **Depends on:** TASK-01–TASK-13
  - **Done when:** Acceptance walk is complete; all required checks have actual results; manual/device limitations are explicitly outstanding rather than reported as passed.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated / Manual | CosmeticLibraryBuilderTests; MT-01 | TASK-01, TASK-06, TASK-14 |
| AC-02 | Automated | CosmeticLibraryBuilderTests repeat-import fixture | TASK-01, TASK-06 |
| AC-03 | Automated | CosmeticCatalogTests semantic collision fixture | TASK-04 |
| AC-04 | Automated | CosmeticEquipmentTests unknown mapping fixtures | TASK-07 |
| AC-05 | Automated | CosmeticCatalogTests 105-product snapshot | TASK-04 |
| AC-06 | Automated | ItemMallCardTests unpriced fixture | TASK-11 |
| AC-07 | Automated | CosmeticCatalogTests deliberate existing zero price | TASK-04, TASK-11 |
| AC-08 | Automated / Manual | CosmeticEquipmentTests + ItemMallCharacterPreviewTests; MT-01 | TASK-07, TASK-12, TASK-14 |
| AC-09 | Automated | GaleriaModelReaderTests missing variant + preview unavailable test | TASK-02, TASK-12 |
| AC-10 | Automated | TitleFrameDecoderTests actual Core source set | TASK-03 |
| AC-11 | Automated / Manual | EquippedTitleVisualTests; CosmeticMallFlowTests; MT-02 | TASK-09, TASK-14 |
| AC-12 | Automated | CosmeticAuraTests source dependency coverage | TASK-08 |
| AC-13 | Automated / Manual | CosmeticAuraTests repeated cleanup; MT-02 | TASK-08, TASK-14 |
| AC-14 | Automated / Manual | Existing Python purchase suites; CosmeticMallFlowTests; MT-02 | TASK-05, TASK-14 |
| AC-15 | Automated | Existing Python purchase rejection fixtures | TASK-05 |
| AC-16 | Automated | ItemMallCardTests pending/online reject fixtures | TASK-11 |
| AC-17 | Automated / Manual | CosmeticMallFlowTests object lifecycle bounds; MT-03 | TASK-13, TASK-14 |
| AC-18 | Automated / Manual | ItemMallCardTests category/search/empty-state fixtures; MT-01 | TASK-11, TASK-13, TASK-14 |
| AC-19 | Automated | CosmeticLibraryBuilderTests unsafe path/dependency fixtures | TASK-01 |
| AC-20 | Automated / Manual | CosmeticEquipmentTests and preview tests skin/stat invariance; MT-02 | TASK-07, TASK-12, TASK-14 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | Review and approve spec v1.1, then `/webkit-implement T00020` | Before application-code changes | Revise draft |
| 2 | Review generated missing-price/item-binding list and provide individual setup decisions | After library audit; these entries stay unpurchasable until configured | Retain setup-pending entries |
| 3 | Review Android MT-03 and production server compatibility results before production deployment | After implementation validation | Keep current production release |

No migration, seeder, package installation, or live database write is prescribed by this plan.

---

## 10. Plan Change Log

> Spec Minor changes update affected unticked tasks and plan revision; Spec Major changes update Based on Spec Version. Completed tasks are never rewritten or unticked.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-03 | 1.1 | Created plan after owner clarified custom weapon/shield skins only and existing prices only | All |
