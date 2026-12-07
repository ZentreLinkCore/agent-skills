# Feature Specification — Cosmetic Asset Library and Item Mall Expansion

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile — Unity 6000.6.7f1 / C# |
| Ticket Number | T00020 |
| Feature Name | Cosmetic Asset Library and Item Mall Expansion |
| Created Date | 2026-12-03 |
| Specification Version | 1.1 |
| Status | Approved |

---

## 1. Overview

- **What is being built:** Import the available wearable cosmetic assets into the mobile project and connect verified visuals to the Item Mall, purchase, inventory, and equipment flows.
- **Problem it solves:** The bundled mall contains 105 products while additional assets remain outside the runtime library, and fallback mappings can display another item's appearance.
- **Why this feature exists:** Players need to see the actual cosmetic they select and receive that same item after an authorized purchase.

---

## 2. Objective

### Main Goals

1. Account for every wearable source asset and its import/mapping status.
2. Resolve icons, previews, and equipped visuals by explicit source and item mappings.
3. Preserve existing prices; list assets without a verified existing price for later setup.

### Expected Outcome

Players browse the expanded collection, preview supported cosmetics, and buy eligible products through the current server flow. Unpriced or unmapped cosmetics remain visible with an explanation and disabled purchasing.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Wearable source coverage | Every source record has one imported or explicitly unresolved result | Generated coverage report |
| SC-02 | Product integrity | Zero purchasable products with missing assets, invalid items, or unverified prices | Catalog validator |
| SC-03 | Appearance identity | Preview and equipped visual use the same mapping | Unity integration tests and manual review |

---

## 3. Background and Motivation

- **Current limitation:** `Assets/StreamingAssets/gamedefs.db` contains 105 `product_defs` rows, including 7 wing products, 5 pet products, 5 costumes, 4 auras, and one title-mantle product. Existing item definitions include 255 records for each of types 120, 121, and 150; their presence does not prove distinct assets exist.
- **Business or technical reason:** `EquippedCosmeticVisuals.cs:414` clamps wings to 1–7; `PetFollowerVisual.cs:55` cycles unknown pets through seven models; `EquippedCosmeticVisuals.cs:56` cycles aura types 124/126 through four styles. These implementation facts motivate explicit mappings; they are not a completed investigation of every user-reported display error.
- **Why this solution is needed:** The local Core archive is already fully extracted: 31,142 entries have matching sizes and the SAH hash matches its manifest. Its 6 PNG and 6 GIF title files match the source archive byte-for-byte. Galeria contributes 109 pet, 55 wing, 77 mount, 99 costume, 96 set, and 1,244 total weapon/shield catalog entries, of which 82 are explicitly flagged `skin: 1` weapon skins. The 82 skin entries are eligible source records; ordinary combat weapon/shield entries are excluded. Source records and item variants are not interchangeable counts.

---

## 4. Scope

### Included

- Wearable assets from local Core staging, local Fawkes assets, and the downloaded Galeria repository: pets, mounts, wings, costumes, armor sets, custom weapon skins, custom shield skins, auras, and titles.
- A reproducible import and coverage workflow; raw community inputs reside under `shaiya-mobile/tools/asset-extractor/staging-community/` (new), outside Unity's runtime asset imports.
- Runtime meshes, materials, textures, animations, icons, title sprites/animation frames, and verified item mappings.
- Item Mall categories for Pets, Mounts, Wings, Costumes, Custom Weapons, Custom Shields, Armor Sets, Auras, and Titles, alongside the existing non-cosmetic products.
- Matching selection preview, confirmation, purchase receipt, inventory icon, equipped world visual, and reconnect behavior.
- Existing product codes, bundles, prices, currency behavior, character requirements, and gameplay stats remain authoritative.

### Not Included

- Selling every asset automatically: the owner selected existing prices only; unpriced records are listed for setup.
- Inventing or reusing an occupied item ID for a different cosmetic; ambiguous records require mapping.
- Copying the reference image into purchasable artwork or generating its pictured designs; the image establishes the decorative banner style only.
- Maps, monsters, NPCs, audio, and environment assets: they are not wearable Item Mall cosmetics.
- Ordinary combat weapons/shields in the custom cosmetic categories: the owner explicitly requested appearance skins only. Ordinary source meshes can be dependencies of a verified custom skin, never new combat-gear products from this import.
- New payment processing, currency exchange rates, durations, or stat bonuses: these require separate business requirements.
- Production MSSQL mutation or legacy Windows executable patching: deployment commands remain reviewable and are not run by this workflow.

---

## 5. User Flow

### Flow 1 — Browse, preview, purchase, and equip (signed-in player)

**Entry point:** Existing Item Mall overlay.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Open category or search | Load paged catalog entries and current balances | Existing priced items and newly indexed visuals are discoverable |
| 2 | Select cosmetic | Resolve exact source mapping, character compatibility, and icon | Actual 3D visual or title banner appears |
| 3 | Select an unpriced or unresolved entry | Display its setup reason | Purchase remains disabled |
| 4 | Confirm an eligible product | Send existing product code, quantity, and currency request | Server validates product, requirements, balance, and capacity |
| 5 | Equip received item | Use the same mapping as preview | The purchased appearance displays on the character |
| 6 | Reconnect | Reload server equipment and inventory | The same visual remains equipped |

**Failure paths:**

- Step 2, missing or incompatible variant: show `Preview unavailable for this character.` without substituting a different cosmetic.
- Step 3, missing price: show `Price not configured.`; missing or ambiguous item mapping: show `Item setup required.`; missing imported dependency: show `Asset unavailable.`.
- Step 4, existing server rejection: retain its response and leave inventory and points unchanged; an online failure cannot fall back to a local successful purchase.

---

## 6. Functional Requirements

### FR-01 — Complete, reproducible source coverage

- **Requirement ID:** FR-01
- **Description:** Index every wearable source record with provenance and dependency coverage.
- **Expected Behavior:** Record source, source key, file checksums, item bindings, variant identity, import output, and unresolved reasons. Re-import produces identical stable keys and does not duplicate entries. Preserve source variants and deduplicate only proven identical dependencies.
- **Verified by:** AC-01, AC-02

### FR-02 — Exact shared cosmetic identity

- **Requirement ID:** FR-02
- **Description:** Resolve visuals through one explicit registry shared by preview and equipped appearance.
- **Expected Behavior:** Unknown mappings never clamp, wrap, or cycle to another cosmetic. Existing native item bindings remain unchanged. A Galeria/Fawkes record that collides with an existing identity is retained as a separate source asset with `Item setup required.` until its binding is verified. Names alone do not establish identity.
- **Verified by:** AC-03, AC-04

### FR-03 — Expanded catalog with existing pricing

- **Requirement ID:** FR-03
- **Description:** Expose imported cosmetics in their own categories with purchase eligibility.
- **Expected Behavior:** Preserve all 105 existing product definitions and exact prices, including a deliberate existing zero price. Match imported visuals to existing products by verified item IDs. Never derive a mall price from NPC `buy` or `sell`. Unpriced entries appear with `Price not configured.` and no purchase action. An existing bundle remains a bundle; no fabricated individual price is inferred from it.
- **Verified by:** AC-05, AC-06, AC-07

### FR-04 — Correct visual variants and icons

- **Requirement ID:** FR-04
- **Description:** Import textures, meshes, skeletons, animations, hand/back attachments, transparency, and race/class/gender variants faithfully.
- **Expected Behavior:** Use verified source icon indices or a generated thumbnail of that actual cosmetic. Only explicitly verified custom skins qualify: Galeria `skin: 1` entries or verified Core/Fawkes custom-item bindings. Custom weapons use cosmetic slot 19; custom shields use cosmetic slot 20. Applying/removing a skin never replaces the underlying slot 5 weapon or slot 6 shield, adds stats, changes combat weapon class, bypasses job/equipment requirements, or makes an incompatible offhand usable. Unsupported compatibility disables equip with the existing restriction response. Unsupported variants are identified visibly rather than borrowing a different model.
- **Verified by:** AC-08, AC-09, AC-20

### FR-05 — Static and animated titles

- **Requirement ID:** FR-05
- **Description:** Import all 6 Core PNG titles and 6 Core GIF titles as distinct source assets.
- **Expected Behavior:** Preserve transparency, aspect ratio, frame delays, and loop behavior. Render titles above the character in preview and the world with the same mapping. Clear the title on unequip. Text-only title items keep their text presentation; no relationship between text items and numbered artwork is assumed.
- **Verified by:** AC-10, AC-11

### FR-06 — Source-backed auras

- **Requirement ID:** FR-06
- **Description:** Register source-backed aura effects with their verified dependencies and attachment behavior.
- **Expected Behavior:** Include existing four aura products; import `Effect/AbsortionAura.EFT` and its actual referenced meshes/textures as a source asset. Audit other candidate effects and record them by verified purpose. A filename containing `aura` does not by itself create an item or purchasable effect. Equip, movement, preview changes, and unequip do not leave stray emitters.
- **Verified by:** AC-12, AC-13

### FR-07 — Server-authoritative delivery

- **Requirement ID:** FR-07
- **Description:** Expanded products use existing authoritative purchase and equipment flows.
- **Expected Behavior:** Validate identity, availability, price, quantity, currency, restrictions, and complete bundle capacity before debit or delivery. Missing mappings cannot grant another item. Block repeat confirmation while pending and never automatically replay an unanswered purchase. Preserve inventory and equipment persistence behavior.
- **Verified by:** AC-14, AC-15, AC-16

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Client cannot choose price or reward identity | Only existing product code/quantity/currency fields cross the purchase boundary; server rechecks all eligibility |
| NFR-02 | Performance | Expanded collection does not instantiate every model | Page-sized tile pool; at most one active cosmetic per preview slot; no per-frame catalog scans |
| NFR-03 | Scalability | Complete collection can be browsed | All source counts reconciled; assets loaded on selection, released on replacement; identical textures shared |
| NFR-04 | Maintainability | Reuse current mall and import patterns | One mapping registry, deterministic source keys, generated assets with stable Unity metadata |
| NFR-05 | Reliability | Failures do not silently substitute cosmetics | Invalid entries blocked with a reason; repeated import gives zero duplicate entries |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Existing Data, UI, Entities, Combat, Editor asset pipeline, and Python DevServer layers.
- **Pattern followed:** Existing `ItemMallPreviewLoadout`, `ItemMallPreviewVisualBridge`, asset builders, `GameDatabase`, and `world.py` catalog loading.

| Component | Status | Path |
| --- | --- | --- |
| Source index/import orchestration | New | `Assets/Editor/AssetPipeline/CosmeticLibraryBuilder.cs` |
| Converted Galeria mesh/rig/texture reader | New | `Assets/Editor/AssetPipeline/GaleriaModelReader.cs` |
| Animated GIF frame decoder | New | `Assets/Editor/AssetPipeline/TitleFrameDecoder.cs` |
| Cosmetic registry | New | `Assets/Scripts/Data/CosmeticCatalog.cs` |
| Generated shared registry JSON | New | `Assets/StreamingAssets/Data/cosmetics.json` |
| Generated runtime assets | New | `Assets/Resources/Cosmetics/` |
| Generated coverage output | New | `tools/asset-extractor/cosmetic-coverage.json` |
| Game database | Extended | `Assets/Scripts/Data/GameDatabase.cs` |
| Original asset builders | Reused / Extended | `Assets/Editor/AssetPipeline/WeaponArtBuilder.cs`, `CostumeAndWingBuilder.cs`, `MonsterArtBuilder.cs`, `MountArtBuilder.cs` |
| Existing effect builder/player | Reused / Extended | `Assets/Editor/World/PcCombatEffectsBuilder.cs`, `Assets/Scripts/Combat/PcCombatEffectPlayer.cs` |
| MountEquipment / ArmorPartEquipment | Extended | `Assets/Scripts/Entities/MountEquipment.cs`, `Assets/Scripts/Entities/ArmorPartEquipment.cs` |

The JSON registry schema (new) contains `schemaVersion: 1` and `entries`. Each entry contains `key` (source-qualified stable string), `source`, `sourceKey`, `category`, `displayName`, `isCosmeticSkin`, `variants`, `bindings`, `productCodes`, and `unavailableReasons`. Variants contain `variantKey`, `resourcePath`, `iconPath`, `family`, `sex`, `job`, and referenced dependency hashes; nullable character fields denote an asset that does not depend on that dimension. Bindings contain verified native `type` and `typeId` (1–255). `isCosmeticSkin` must be true for Custom Weapons/Custom Shields, proven from the source skin flag or explicit native custom binding; ordinary combat-item categories cannot satisfy this by name or model similarity. Product codes refer to existing `product_defs` records; prices are read from that table, never copied into a second pricing authority. `unavailableReasons` uses `missing_price`, `unmapped_item`, `identity_conflict`, `missing_asset`, or `unsupported_variant`. Multiple reasons can coexist. The coverage output additionally records source paths, errors, and per-source/category counts. No unresolved registry entry is silently dropped.

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| ItemMallCard | `Assets/Scripts/UI/Cards/ItemMallCard.cs` | Extended | Category/search/paging, preview eligibility, disabled unresolved entries, verified purchase selection |
| ItemMallCharacterPreview | `Assets/Scripts/UI/Components/ItemMallCharacterPreview.cs` | Extended | Asset-only preview support for entries awaiting item/price setup |
| ItemMallPreviewLoadout | `Assets/Scripts/UI/Components/ItemMallPreviewLoadout.cs` | Extended | Registry-aware wearable slots and real weapon/shield costume mappings |
| ShaiyaItemIconLoader | `Assets/Scripts/UI/Components/ShaiyaItemIconLoader.cs` | Extended | Explicit registry icons before original verified icon fallback |
| ItemMallPreviewVisualBridge | `Assets/Scripts/Combat/ItemMallPreviewVisualBridge.cs` | Extended | Shared appearance mapping applied to preview body |
| PetFollowerVisual / EquippedCosmeticVisuals | `Assets/Scripts/Entities/` | Extended | Registry-backed exact pets, wings, costumes, and auras |
| EquippedTitleVisual (new) | `Assets/Scripts/Entities/EquippedTitleVisual.cs` | New | Cached static/animated billboard above the character |
| PlayerEntity | `Assets/Scripts/Entities/PlayerEntity.cs` | Extended | Synchronize title and cosmetics from equipment updates |
| CardUIPrefabBuilder / ItemMallCard prefab | `Assets/Editor/CardUIPrefabBuilder.cs`, `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | Extended | Author categories and title/availability presentations in the existing prefab workflow |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Imported cosmetic metadata | CosmeticCatalog (new) | Read-only registry keyed by source identity and verified native binding | Catalog load |
| Selected visual / product | ItemMallCard | Source key and optional existing product code | Selection/category change |
| Equipment and mall balances | Existing player providers | Existing InventorySlotState and balance state | Server packets |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Confirm valid existing product | Existing `MallBuyRequest` socket packet | Existing pending state | Existing server inventory/points updates | Existing rejection; never local online fallback |
| Equip purchased cosmetic | Existing equipment socket flow | Existing pending state | Shared appearance resolves item binding | Existing reject preserves equipment |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| Socket | `MallBuyRequest` | Existing opcode | `world.py` player `mall_buy` | Signed-in character session |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| Existing player/mall flow | `tools/DevServer/world.py` | Extended | Load shared registry availability and reject unresolved rewards |
| Existing session router | `tools/DevServer/dev_server.py` | Reused | Dispatch current purchase packet and persistence callbacks |

**Request / response contract** — existing `MallBuyRequest` / `MallBuyResponse` packets remain unchanged. The request carries existing product code, quantity, and currency type. The response uses existing result byte, DP/SP balances, and 64-byte message. Known results remain `0` success, `1` insufficient points, `2` insufficient inventory space, `3` unavailable product, `4` invalid quantity. Invalid/unavailable cosmetic requests use result `3`, `Product unavailable.`; invalid currency is rejected rather than interpreted as DP. No new HTTP API is introduced.

**Processing logic**

1. Resolve current server product, validate quantity/currency and complete reward list.
2. Require verified item definitions and available cosmetic mappings for cosmetic rewards.
3. Preflight capacity and current balance before any write.
4. Commit the debit/delivery through the existing authoritative flow; emit existing packets.
5. Retain current persistence; no runtime SQL schema changes are part of this catalog import.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `item_defs` | Reused | Authoritative existing local item definitions |
| `product_defs` | Reused | Authoritative existing local product names, bundles, and prices |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `item_defs.item_id` | INTEGER | Primary key | Existing | PRIMARY KEY | Reused |
| `item_defs.type`, `item_defs.type_id` | INTEGER | No | Existing | Existing schema | Reused; native item identity |
| `product_defs.product_code` | TEXT | Primary key | Existing | PRIMARY KEY / unique index | Reused |
| `product_defs.buy_cost` | INTEGER | No | Existing | Existing schema | Reused without changes |
| `product_defs.item_id1..24`, `item_count1..24` | INTEGER | No | Existing | Existing schema | Reused bundles |

**Relationships:** Existing products reference existing item definitions through their reward item IDs. Registry bindings reference these identities after semantic validation.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| None | N/A — metadata is generated into a shared sidecar | Restore prior generated sidecar and assets |

**Data backfill / seed:** None. New product pricing and new native IDs remain explicit setup work. The report lists unresolved records instead of synthesizing server database rows.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| None at runtime | All source inputs already exist locally | File reads | N/A | N/A | Import report retains unavailable dependency |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, NFR-03 | Local Core/Fawkes/Galeria inputs | Build coverage | Every wearable source record has an imported/unresolved result; Galeria counts reconcile to the baseline in §3 |
| AC-02 | FR-01, NFR-04, NFR-05 | Same input checksums | Import twice | Stable keys/output hashes remain equal; duplicate keys = 0 |
| AC-03 | FR-02 | Two source records share a native item ID with different visuals | Validate registry | Existing binding is preserved; conflicting record says `Item setup required.` and cannot be bought |
| AC-04 | FR-02 | Unknown wing/pet/aura binding | Preview/equip | No unrelated visual appears; a visible unavailable state is displayed in the mall |
| AC-05 | FR-03 | Original 105 product rows | Import/catalog load | Codes, prices, currencies, quantities, and bundles remain unchanged |
| AC-06 | FR-03 | Cosmetic without verified product/price | Open its category | Entry shows `Price not configured.`; Buy and Confirm are disabled |
| AC-07 | FR-03 | Existing zero-cost product | Open a fully mapped eligible entry | Zero remains a deliberate existing price; missing-price logic does not classify it by numeric cost alone |
| AC-08 | FR-04 | Supported family/class/gender variant | Select and equip cosmetic | Same source variant, attachments, transparency, and actual icon display in preview and world |
| AC-09 | FR-04 | Missing model or incompatible variant | Select | Exact unavailable message appears; old preview is cleared; another cosmetic is never substituted |
| AC-10 | FR-05 | Core extracted titles | Import | 6 static and 6 animated title source records exist with original aspect ratios and alpha |
| AC-11 | FR-05 | Mapped animated title with nonuniform delays | Preview, equip, unequip, reconnect | Original frame timing is preserved; one title appears above the character; unequip clears it; reconnect restores it |
| AC-12 | FR-06 | `AbsortionAura.EFT` and dependencies | Import and select | Coverage includes source references; verified effect renders or an explicit unresolved reason identifies the missing capability |
| AC-13 | FR-06 | Valid mapped aura | Change preview, equip, move, unequip repeatedly | No stray aura root or emitting particle system remains after removal |
| AC-14 | FR-07, NFR-01 | Authenticated eligible purchase | Confirm once | Exact configured reward arrives and exact existing cost is debited; client price overrides are impossible |
| AC-15 | FR-07, NFR-05 | Unknown/unavailable product, invalid currency/quantity, low balance, or full bag | Submit request | Existing rejection contract applies; no points or items change |
| AC-16 | FR-07 | Pending request or online rejection | Tap again or receive failure | Only one request is sent while pending; no local success path grants the reward |
| AC-17 | NFR-02, NFR-03 | Full imported collection | Browse all categories/search/page | Tile instances remain page-bounded; only selected cosmetic models are active; catalog is not scanned per frame |
| AC-18 | FR-03 | Full collection | Open each named category and search a title | Matching category and search results include priced and setup-pending entries without hiding originals |
| AC-20 | FR-04 | Verified custom weapon/shield skins plus an ordinary weapon | Browse custom categories, preview, purchase, equip, unequip, reconnect | Only verified skins appear in custom categories; underlying weapon/shield identities and all combat stats remain unchanged; preview and world use slots 19/20 |
| AC-19 | NFR-01, NFR-04 | Unsafe source path or missing dependency | Import | No file escapes output roots; source inputs are unchanged; report names the failure |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Quantity 0/100, unknown code, invalid currency | Existing server reject, no mutation | AC-15 |
| EC-02 | Empty data | Empty category or no matching search | Existing empty-state UI; no stale selected model or buy button | AC-18 |
| EC-03 | Permission | Signed-out player or server-disallowed item | Existing session/requirements guard; no delivery | AC-14, AC-15 |
| EC-04 | Failure | Corrupt texture, malformed JSON, invalid GIF, missing effect dependency | Asset-specific failure in report; safe unavailable tile | AC-09, AC-12, AC-19 |
| EC-05 | Unexpected behavior | Duplicate source, colliding IDs, rapid repeat taps | Deterministic deduplication, explicit conflict, single pending request | AC-02, AC-03, AC-16 |
| EC-06 | Identity | Modern type 150 item overlaps a legacy aura type/ID | Existing semantic binding retained; source cosmetic awaiting verified mapping | AC-03 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| Registry/import readers (new tests) | Counts, source identity, unsafe paths, conflicts, dependency failures, idempotent output | AC-01–AC-04, AC-19 |
| Existing Item Mall tests | Categories, price absence versus zero, bundle identity, blocked purchases, variant selection | AC-05–AC-09, AC-16, AC-18 |
| Title decoder/renderer (new tests) | GIF frame disposal, delays, transparency, aspect ratio, world/preview cleanup | AC-10, AC-11 |
| Effect import/visual tests | Dependency references and emission cleanup | AC-12, AC-13 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Existing DevServer mall tests | Disposable fixture catalog/players | Valid exact delivery and complete rejection without mutation | AC-14, AC-15 |
| Unity mall preview and purchase | Registry fixture, existing mock provider, current prefabs | Correct icon/model/title, no online local fallback, page-bounded views | AC-08, AC-11, AC-16, AC-17 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Generated library, open Unity project | Browse each category; compare several first/middle/last assets with source viewer | Exact models and supported variants; custom categories contain skins only; unresolved entries visibly identified | AC-01, AC-08, AC-09, AC-18 |
| MT-02 | Signed-in development character with existing points | Buy representative eligible products, equip, unequip, reconnect | Exact existing price/reward and matching appearance persist | AC-11, AC-13–AC-16 |
| MT-03 | Android build with full catalog | Page/search rapidly; switch animated title, pet, wing, aura | Touch targets remain usable; objects and memory do not grow with repeated selection | AC-17 |

**Test command:** From `shaiya-mobile`, `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'`; Unity Test Runner filtered first to ItemMall/Cosmetic/Title/affected effect suites, then one final EditMode/PlayMode regression run per `mobile-game.md §2.F`. `tools/run-tests.ps1` is the existing Windows runner; use the matching Unity 6000.6.7f1 test runner on macOS and record its actual command/results during implementation.

---

## 13. Security Considerations

### Authentication

- Reuse authenticated character-session socket dispatch. An offline mock purchase cannot authorize an online grant.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Signed-in character | Eligible existing products and permitted equipment | Existing purchase/equip rejection, no inventory/balance mutation |
| Unauthenticated client | No purchase or equipment write | Existing session rejection/disconnect |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Product code | Exact server catalog entry with verified rewards | Result 3, `Product unavailable.` |
| Quantity | Existing integer 1–99 | Result 4, `Invalid quantity.` |
| Currency | Existing DP/SP supported values only | Existing rejection contract; cannot default to DP |
| Source path and dimensions | Confined paths, bounded counts/dimensions, complete dependencies | Named importer error and unavailable registry entry |
| Native binding | Existing item definition, byte-sized type/typeId, no semantic collision | `Item setup required.`; server unavailable result |

### Data Protection

- **Sensitive fields:** Account points/inventory remain server-side state; no new credentials enter the client.
- **Exposure rules:** Public asset metadata excludes account/session details.
- **Write protection:** Client-supplied price, item bindings, and reward lists are never accepted; bundled source archives are treated as data.

### API Security

- **Object access (IDOR):** Rewards and equipment apply only to the authenticated character's inventory.
- **Mass assignment:** Existing typed packet fields remain the request surface.
- **Rate limits:** Reuse existing session dispatch limits; one outstanding purchase per UI flow; no automatic purchase retry.

---

## 14. Implementation Notes

- **Conventions to follow:** Existing asmdefs, prefab-first UI, stable `.meta` GUIDs, cached/pool-backed visuals, existing server packets.
- **Do not change:** Source archives, original 105 product definitions/prices, original item semantics/stats, unrelated combat balance, or live MSSQL data.
- **Known pitfalls:** 255 placeholder item rows do not establish 255 valid models; modern and legacy type/ID meanings can conflict. Titles numbered 1–6 in each folder are separate static/animated assets and are not automatically associated with a text-title item. Galeria JSON embeds mesh/rig/texture data and is not a Unity prefab. Source compatibility and availability must be proven.
- **Config / environment:** No new environment keys. Import uses verified local source folders; preserves upstream attribution and ownership notices.
- **Deployment / rollback:** Deliver generated runtime assets and registry with matching client/server revisions; restore prior generated outputs to roll back. Production price/ID creation is a separate reviewed setup action.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Available collections means wearable Core, Fawkes, and downloaded Galeria records | Adjust source coverage, not silently omit a source | Conversation context; owner can refine |
| A-02 | Reference image indicates decorative titles rather than an exact requested set | New artwork requires a separate asset task | Owner: image is reference only |
| A-03 | Existing development client/server is the implementation target | Production server requires its own compatibility/deployment validation | Current project architecture; production deployment is outside this change |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Existing prices only; list unpriced cosmetics for setup | Invent default prices or derive from NPC prices | Owner answer on 2026-12-03 |
| D-02 | Source-qualified registry plus verified native bindings | Reuse an occupied type/ID or infer identity from a name | Preserve inventory/network semantics and prevent wrong appearances |
| D-03 | Share exact visual registry between preview/world/server availability | Independent hardcoded mappings | Current clamps/cycles cannot represent a larger collection accurately |
| D-04 | Extend current mall/prefab and socket flows | Parallel store UI or new HTTP commerce API | Reuse existing tested behavior |
| D-06 | Custom weapon/shield entries are appearance skins only; Galeria has 82 explicitly flagged weapon-skin entries and no shield skin is inferred from ordinary shield entries | Sell all 1,244 weapon/shield records as customs | Owner clarification on 2026-12-03 |
| D-05 | Create T00020 for cross-source library/catalog integration | Reopen T00003's completed card-shell tasks or T00008's inventory/combat tasks | Those tickets provide reused components; this request adds a new multi-source cosmetic library |

### Open Questions

None. This draft is ready for owner review; absence of a verified price or item binding is a specified unavailable state, not permission to invent one.

---

## 16. Change Log

> **Versioning**
>
> - **Minor**: edit affected implementation details or acceptance criteria in place and log under the current version.
> - **Major**: increment the specification version when user flows, data contracts, or business requirements change.
> - Implementation reviews record findings in §14 without creating a version by themselves.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.1 | 2026-12-03 | Major | Restrict weapons/shields to verified custom appearance skins; preserve underlying combat gear and stats | Owner clarified custom means skins, not ordinary combat weapons/shields | §3, §4, FR-04, §8, AC-20, §15 |
| 1.0 | 2026-12-03 | Initial | Created specification | Owner requested all wearable assets in mobile and Item Mall; existing prices only | All |
