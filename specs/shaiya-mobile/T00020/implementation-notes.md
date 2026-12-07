# T00020 implementation notes

Project: shaiya-mobile. Branch: T00020. Approved spec v1.1; plan revision 1. Implementation tasks 01–13 complete; task 14 and release validation remain open.

## Delivered behavior

935 cosmetic records / 5,818 variants; 2,084 Galeria model prefabs; 844 model icons, 12 Core title assets, and the rendered absorption-aura icon. 898 source-only records are preview/setup listings without rewards or invented prices/IDs. Together with 105 existing products this yields 1,003 mall listings. Existing prices, bundles, and native item identities remain authoritative. Ordinary weapons/shields were excluded; only 82 flagged Galeria weapon skins and verified native custom skins qualify. Skin slots 19/20 do not replace gear slots 5/6 or contribute stats, enchant, or gems.

54 source set records explicitly reference five shared model groups. 42 accessory/set records have no wearable model file and remain unavailable; the native Valkyrie Shadow costume has no verified art. Four native text titles retain their existing text presentation. The supplied 6 PNG and 6 GIF title files are 128×128 emoji icons, not the decorative banners in the owner's reference.

Raw Core/Fawkes/Galeria inputs and generated cosmetics/aura binaries are ignored by Git. The importer, script metadata, shared catalog, coverage, and setup CSV remain versionable. Rebuild instructions: `shaiya-mobile/tools/asset-extractor/COSMETICS.md`.

## Reuse ledger and plan drift

- `CosmeticCatalog.cs` created: existing item/product definitions have no source-qualified identity, availability, variant, or conflict registry; original database schema and prices reused.
- `CosmeticTitleFrames.cs` created: no existing asset stores transparent timed sprite frames; also reused for actual cosmetic icons.
- `GaleriaModelReader.cs` created: existing converters read native 3DC/ANI/MON, not Galeria quantized JSON. Handles extended riding bones and trims unused bind palettes.
- `TitleFrameDecoder.cs` created: no installed GIF frame decoder provides required timing/disposal/transparency without a new dependency.
- `CosmeticLibraryBuilder.cs` created: orchestrates existing monster/native-mesh/material/weapon/effect builders and emits deterministic source metadata. Uses explicit set `f` paths, verified model resolvers, cached fingerprints, and batched asset writes.
- `EquippedTitleVisual.cs` created: existing world title path supports text, not timed sprite billboards. Original text titles remain intact.
- `CosmeticVisualAttachment.cs` created: existing loadout bridge accepts native item IDs only; a pooled selected-source preview avoids inventing IDs and retains one active source model.
- `LoopingCosmeticAura.cs` created: wraps the existing pooled EFT player for one equipped/preview loop and cleanup; default combat effect capacity stays unchanged.
- Seven new EditMode test files cover registry, reader, GIFs, source library, icon/effect, skin/stat invariance, and title playback; new `CosmeticMallFlowTests.cs` covers source counts, price preservation, and purchase rejection. Existing runner reused.
- Generated `cosmetics.json`, coverage JSON, and setup CSV created because no prior cross-source inventory/setup artifact existed. Script `.meta` files preserve Unity references. New `COSMETICS.md` explains rebuilding ignored art.
- `ProductDef` gained cosmetic metadata; editor asmdef gained Data/UI/Entities references. Existing world equipment owner is `WorldBootstrap`, so title synchronization was added there instead of `PlayerEntity`. `StatCalculator` explicitly ignores skin slots. `CharacterPrefabBuilder` rotation helper is reused by the MON converter to avoid invalid matrix extraction.
- Final prefab change is limited to `ItemMallCard.prefab`. The existing full HUD builder removed touch controls; that approach was corrected. `UpgradeCosmeticCategories` edits the current sidebar in place, keeps the authored layout, and preserves all HUD/scenes. The normal new-prefab category builder is also updated.
- Existing mount tests now expect no substitute model for unequipped/unknown items. Native mount bindings use `MountEquipment.TryGetModelIndex`, including its verified overrides, rather than the incomplete generated text map.

## Validation evidence

- Python: 100/100, `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'`.
- New EditMode: 31/31. `CosmeticCatalogTests` 8; `CosmeticEquipmentTests` 4; `CosmeticLibraryBuilderTests` 8; `GaleriaModelReaderTests` 5; `TitleFrameDecoderTests` 3; `EquippedTitleVisualTests` 2; `CosmeticAuraTests` 1.
- Affected EditMode: 64/65, `/tmp/T00020-affected-edit-final.xml`; only the untouched synthetic cape-cloth case fails (0.030919 vs required 0.04 local z).
- New PlayMode: 3/3; existing Item Mall paging: 6/6.
- Final targeted PlayMode: 43/47, `/tmp/T00020-play-regression-final.xml`. Original HEAD using the same group: 40/44, `/tmp/T00020-play-baseline-final.xml`. Exact same four failures: inventory quantity label, Utility_AUTO pointer hit during modal test, utility spacing 0.745665 dp, Home tab width 5.273470 dp. All HUD/input regressions introduced during initial full-builder use were corrected.
- Full PlayMode attempt: 212 passed, 29 failed, 3 skipped; led to identifying and fixing the HUD rebuild regression. Final targeted comparison above supersedes those affected results.
- Full EditMode stopped after exceeding five minutes in existing ArtPipelineBuild setup; `/tmp/T00020-full-edit.log` identifies the native character rebuild.
- Cached repeat-import checkpoint: 69,265 generated files and metadata had identical SHA-256 hashes, `/tmp/T00020-repeat-result.json`. Native Python hashing completed in 22.7 seconds; subsequent native mount metadata correction is verified by mount tests.
- Baseline runs used complete temporary snapshots. Final source files and script metadata were restored byte-for-byte. Original HUDCanvas/Bootstrap/World files remain unchanged. Empty newly serialized YAML fields were whitespace-normalized; source semantics unchanged.
- `git diff --check` clean. New script metadata present. Raw staging, community staging, Resources/Cosmetics, and generated PcCombat textures/materials ignored. Graphify updated after final source changes.

## Remaining release checks

Manual visual/source comparison, real purchase/equip/reconnect, Android validation, and production-server compatibility were not performed. Android build module is absent. Task 14 stays open; no version bump/CHANGELOG or production deployment is claimed while the validation gate is not green.
