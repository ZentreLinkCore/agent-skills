# Ticket Summary — Mobile Card UI System

<!--
TEMPLATE: ticket-summary (summary.md — written by /webkit-summarize; read FIRST by later sessions, before task.md's
sources and instead of the old reports)
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Feature | Mobile Card UI System |
| Branch | `T00003` (base `origin/main`) |
| Spec | [spec.md](./spec.md) v1.0 — Approved (spec.md) |
| Plan | [plan.md](./plan.md) rev 1 — Done (25/25 tasks) (plan.md) |
| Summary Run | v1 — 2026-10-25 — initial compression (task.md) |
| Sources | spec v1.0, plan rev 1, task.md, verify v1, code-review v1.1 (task.md) |

---

## 1. Feature Purpose

The Mobile Card UI System replaces the legacy desktop client's multi-window layout (`CONFIG.INI`) with touch-optimized card overlays sized to the device safe area (spec §1–§3). It delivers animated modal overlays for the player inventory (5-column recycling grid), character equipment sheet (8 equipment slots and unclamped stats), and Item Mall (paged product carousel), alongside an always-visible, zero-allocation HP/MP/SP Status HUD (spec §1, §2). To enable offline development and automated testing ahead of network packets, all live UI state is decoupled behind `IPlayerStateProvider` with mock fixture data (spec §1, §15 D-01).

## 2. Status

- Verify: ✅ PASS (23/23 AC met, 0 BLOCKER, 0 REQUIRED FIX) (verify.md v1)
- Code review: APPROVED (after fix pass v1.1) (0 open findings, Findings #1–#3 fixed) (code-review.md v1.1)
- Fix pass: 3/3 findings fixed (code-review.md v1.1, task.md §1)
- Waits on: Next step is `/webkit-design-review T00003` or merge; upstream T00001 (GameDatabase) and T00002 (safe-area canvas) landing, and Q-01–Q-04 product decisions (task.md §4).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Prefabs/UI/HUDCanvas.prefab` | M | frontend | Mount cards, full-screen touch blocker, and Status HUD into safe-area panel (plan TASK-18) | planned + changed |
| `Assets/Scripts/UI/UI.asmdef` | M | frontend | Expose Cards, Hud, Components, and State subfolders (plan TASK-01) | planned + changed |
| `Assets/UI/Atlases/UI-Cards.spriteatlas` | A | frontend | Sprite atlas packing card frames, slots, and placeholder graphics (plan TASK-02) | planned + changed |
| `Assets/Scripts/Data/Data.asmdef` | A | backend | Assembly definition isolating database and model layer (plan TASK-01) | changed, not planned |
| `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | A | backend | Decoupled state provider contract for bag, equipment, and resources (plan TASK-03) | planned + changed |
| `Assets/Scripts/UI/State/MockPlayerStateProvider.cs` | A | backend | Offline development fixture provider with initial bag and equipment (plan TASK-04) | planned + changed |
| `Assets/Scripts/UI/Hud/ResourceBar.cs` | A | frontend | Zero-allocation HP/MP/SP bar with cached StringBuilder and clamped fill (plan TASK-05) | planned + changed |
| `Assets/Scripts/UI/Hud/StatusHud.cs` | A | frontend | Always-visible HUD binding resource bars and card toggle buttons (plan TASK-06) | planned + changed |
| `Assets/Scripts/UI/Components/ItemSlot.cs` | A | frontend | Pooled 48 dp item slot component with composite key fallback binding (plan TASK-07) | planned + changed |
| `Assets/Scripts/UI/Components/VirtualizedGrid.cs` | A | frontend | Bounded cell pooling recycling grid for bag scrolling (plan TASK-08) | planned + changed |
| `Assets/Scripts/UI/Components/ItemDetailFormatter.cs` | A | frontend | Centralized item inspect stat formatting utility (code-review v1.1 #3) | changed, not planned |
| `Assets/Scripts/UI/Cards/CardModalController.cs` | A | frontend | Modal stack controller with slide-in animation and resting position cache (plan TASK-09, code-review #1) | planned + changed |
| `Assets/Scripts/UI/Cards/InventoryCard.cs` | A | frontend | 5-column inventory grid with detail inspect pane (plan TASK-10) | planned + changed |
| `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` | A | frontend | 8 equipment slots, unclamped level/enchant formatting, and detail panel (plan TASK-11) | planned + changed |
| `Assets/Scripts/UI/Cards/ItemMallCard.cs` | A | frontend | 6-tile paged carousel over product_defs with non-throwing TryGetItemById (plan TASK-12, code-review #2) | planned + changed |
| `Assets/Prefabs/UI/Components/ItemSlot.prefab` | A | frontend | Production prefab for pooled slot cell (plan TASK-13) | planned + changed |
| `Assets/Prefabs/UI/Hud/StatusHud.prefab` | A | frontend | Production prefab for resource HUD (plan TASK-14) | planned + changed |
| `Assets/Prefabs/UI/Cards/InventoryCard.prefab` | A | frontend | Production prefab for inventory card overlay (plan TASK-15) | planned + changed |
| `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | A | frontend | Production prefab for character sheet overlay (plan TASK-16) | planned + changed |
| `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | A | frontend | Production prefab for Item Mall carousel overlay (plan TASK-17) | planned + changed |
| `Assets/Tests/EditMode/Tests.EditMode.asmdef` | M | test | Add Data assembly reference for EditMode tests | changed, not planned |
| `Assets/Tests/PlayMode/Tests.PlayMode.asmdef` | M | test | Add Data assembly reference for PlayMode tests | changed, not planned |
| `Assets/Tests/EditMode/UI/ResourceBarTests.cs` | A | test | EditMode unit tests for resource bar fill and label formatting (plan TASK-05) | planned + changed |
| `Assets/Tests/EditMode/UI/ItemSlotTests.cs` | A | test | EditMode unit tests for slot composite key and unknown item fallback (plan TASK-07) | planned + changed |
| `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` | A | test | EditMode unit tests verifying bounded pool size ≤ visibleRows + 2 (plan TASK-08) | planned + changed |
| `Assets/Tests/EditMode/UI/CardModalControllerTests.cs` | A | test | EditMode unit tests for card push/pop and resting position restoration (plan TASK-09, code-review #1) | planned + changed |
| `Assets/Tests/EditMode/UI/ItemMallCardTests.cs` | A | test | EditMode unit tests for page counts and non-throwing item binds (plan TASK-12, code-review #2) | planned + changed |
| `Assets/Tests/EditMode/UI/ItemDetailFormatterTests.cs` | A | test | EditMode unit tests for shared item detail formatting (code-review v1.1 #3) | changed, not planned |
| `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` | A | test | PlayMode FPS and bounded cell recycling test over 200 slots (plan TASK-19) | planned + changed |
| `Assets/Tests/PlayMode/UI/CardStackTests.cs` | A | test | PlayMode modal back-navigation and touch blocking test (plan TASK-20) | planned + changed |
| `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` | A | test | PlayMode 0-byte GC allocation test over 300 frames (plan TASK-21) | planned + changed |
| `Assets/Tests/PlayMode/UI/ItemMallPagingTests.cs` | A | test | PlayMode carousel swipe and clamp paging test (plan TASK-22) | planned + changed |
| `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs` | A | test | PlayMode simulated notch and safe-area margin test (plan TASK-23) | planned + changed |
| `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` | A | test | PlayMode touch target audit (≥ 48 dp, ≥ 8 dp margin) (plan TASK-24) | planned + changed |
| `CHANGELOG.md` | M | doc | Added [0.3.0] entry for Mobile Card UI System (plan TASK-25) | planned + changed |
| `ProjectSettings/ProjectSettings.asset` | M | config | Bumped bundleVersion from 0.2.0 to 0.3.0 (plan TASK-25) | changed, not planned |

## 4. Architecture Decisions

- Dynamic state read through `IPlayerStateProvider` with mock implementation — decouples UI layer from networking, enabling test automation before T00005 lands (spec §15 D-01).
- Recycling grid with bounded cell pooling — holds instantiated cells flat at `(visibleRows + 2) * columns` to avoid runtime instantiation and preserve frame budget (spec §15 D-02).
- Single-focus card modal stack — replaces desktop multi-window clutter with a structured overlay stack constrained to the 400 px safe area (spec §15 D-03).
- Status HUD placed outside card stack CanvasGroup — keeps HP/MP/SP readable at all times, including during combat while cards are open (spec §15 D-04).
- Placeholder sprite fallback for unextracted icons — renders placeholders keyed by `ItemDef.Icon` until art pipeline extraction is assigned (spec §15 D-05).
- Server actions excluded — item use, equipment swapping, and Item Mall purchases are excluded to preserve server authority in T00005 (spec §15 D-06).
- Card resting positions explicitly cached and restored on close — eliminates animation position drift when modals are interrupted or closed mid-slide (code-review v1 #1).
- Non-throwing item lookups in Item Mall — `GameDatabase.TryGetItemById` eliminates exception allocations during catalog rendering (code-review v1 #2).
- Centralized `ItemDetailFormatter` — unifies item inspect string formatting across inventory and equipment cards (code-review v1 #3).

## 5. Important Constraints

- Composite key lookup: Items must be addressed by composite key `(byte type, byte typeId)`, never a single ID (spec §14, plan §1).
- Zero-allocation HUD: `StringBuilder` must be cached per bar; no runtime string interpolation on frame updates (spec §14, AC-18).
- Safe area clearance: Cards and HUD must mount within `SafeAreaPanel` and clear device notches/home bars (spec §14, NFR-04, AC-22).
- Minimum touch targets: Interactive elements must maintain ≥ 48 × 48 dp touch boundaries with ≥ 8 dp spacing (spec §2 SC-04, AC-23).
- Touch isolation: Full-screen raycast blocker must engage while cards are open to isolate underlying gameplay input (spec §13, AC-04).
- Modal animation resting position preservation: Animations must interpolate towards cached resting coordinates and restore them on `Close()` (spec §14 Review findings).
- Read-only data bridge: Card UI never writes to SQLite databases or modifies local definition tables (spec §13, §14).
- Do-not-touch paths: Must not modify `Assets/Scripts/Data/**`, `Assets/Scripts/Input/**`, `Assets/Scripts/Network/**`, `Server Files/`, or legacy client directories (spec §14).

## 6. Open Items

- Hardware validation runs recommended for MT-01 (Android thumb reachability) and MT-02 (iPhone notch margin) before client release (verify.md §6).
- Q-01: Confirm exact inventory slot, equipment slot, and bag page counts for this server build (spec §15 Q-01, task.md §4).
- Q-02: Decide which legacy windows (quest, guild, minimap, options, chat) become mobile cards in future milestones (spec §15 Q-02).
- Q-03: Assign extraction of real item and product icon artwork from `data.saf` (spec §15 Q-03).
- Q-04: Determine mobile card requirements for server-toggled Reward bar and Roulette panels (spec §15 Q-04).

**Optional, not scheduled:** Improvement #1 from verify.md (standardize catalog composite key lookup or add GameDatabase cache in T00005).

## 7. Future Improvements

- Wire live packet feeds for inventory, equipment, and gold via T00005 (spec §4).
- Implement authenticated server transactions for item mall purchasing, equipping, unequipping, and item usage in T00005 (spec §4).
- Standardize catalog product items on composite keys or add explicit item cache in `GameDatabase` when T00005 lands (verify.md §3 Improvement #1).
- Extract production DDS/PNG item and skill icons from `data.saf` to replace placeholder graphics (spec §4, §15 Q-03).
- Design and implement mobile card overlays for quest log, guild manager, options, and chat (spec §4, §15 Q-02).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.0 | Approved | Acceptance criteria (AC-01 to AC-23), UI component specifications, and flow definitions |
| [plan.md](./plan.md) | rev 1 | Done | Implementation task breakdown (TASK-01 to TASK-25) and verification steps |
| [verify.md](./verify.md) | v1 | ✅ PASS | Adversarial verification evidence, benchmark test results, and compliance matrix |
| [code-review.md](./code-review.md) | v1.1 | APPROVED | Code quality findings (#1–#3), fix pass v1.1 resolutions, and architecture notes |
| [context.md](./context.md) | v1.0 | Baseline | Initial scope investigation, legacy window layout mapping, and dependency map |
| [task.md](./task.md) | 2026-10-25 | In Progress | Ticket progress tracker, activity log, and next steps |

<!-- Run history -->
- v1 — 2026-10-25 — initial compression from spec v1.0, plan rev 1, verify v1, code-review v1.1
