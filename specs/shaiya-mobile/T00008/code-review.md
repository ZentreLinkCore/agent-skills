# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Branch | `T00008` (base `origin/main`, 1652 files changed, +790532/-109754 lines across 13 commits including merged `T00020`, `T00021`, and `9d50c33`) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-07 |
| Review Run | v2 — reviewed TASK-31 (`FR-17` contextual HUD dimming) diff (`ShaiyaPcHudStyler.cs`, `WorldBootstrap.cs`, `PcHudLayoutTests.cs`) |

---

## Summary

### Overall Code Quality

APPROVED

### Summary

The `TASK-31` (`FR-17` contextual HUD dimming) implementation in `ShaiyaPcHudStyler.cs`, `WorldBootstrap.cs`, and `PcHudLayoutTests.cs` compiles cleanly across all 8 Unity assemblies (`0` errors via `csc.dll`), caches `CanvasGroup` references with a domain-reload reset (`ResetCombatDimmingCache`), early-returns in `Update()` with zero heap allocations, and preserves button interactivity (`interactable = true`, `blocksRaycasts = true`). No new CRITICAL, HIGH, MEDIUM, or LOW findings.

---

## Changed Areas

- **Frontend:** `WarehouseModal.cs`, `GatekeeperModal.cs`, `SkillCaster.cs`, `WorldBootstrap.cs`, `ShaiyaPcHudStyler.cs`, `WorldTapInput.cs`, `VirtualJoystick.cs`, `CombatActionWheel.cs`, `ShaiyaPcInventoryModal.cs`, `ItemMallCard.cs`, and cosmetic/VFX presenters
- **Backend:** `tools/DevServer/{dev_server.py,world.py,skill_book.py,skill_engine.py}`, `Assets/Scripts/Network/{OpcodeTable,PacketSerializer,GameClient}.cs`, `Assets/Scripts/Network/State/{PlayerState,ServerPlayerStateProvider}.cs`, `Assets/Resources/Network/opcodes.json`
- **Database:** `Assets/StreamingAssets/gamedefs.db`, `ShaiyaMobileCharState`, `ShaiyaMobileWarehouseItems`, `GameDatabase.cs`, `ItemDef.cs`
- **Other:** `tools/DevServer/test_*.py` (`142/142` passing), `Assets/Tests/**`, `CHANGELOG.md`, `ProjectSettings/ProjectSettings.asset`, art/prefab/data assets

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Server Validation — `equip_item` never validates that item type matches target `equip_slot` (`0..18`)
- **File:** [`shaiya-mobile/tools/DevServer/world.py`](shaiya-mobile/tools/DevServer/world.py#L2268-L2326)
- **Line:** 2268
- **Issue:** `WorldSession.equip_item(bag_slot, equip_slot)` validates weapon/shield skins for slots `19..20`, `req_level`, `country`, and `classes`, but performs zero check that `(src["type"], src["type_id"])` belongs in `equip_slot` for slots `0..18`. Sending `ItemEquipRequest(bag_slot, 0..13)` allows equipping a weapon into Helmet/Armor/Ring/Necklace slots or equipping consumables (`type 25`) into gear slots, stacking weapon `Effect1..Effect2` and enchant bonuses up to 14× in `recalculate_stats()`.
- **Why It Matters:** Any client can forge `ItemEquipRequest` to multiply combat attack/defense by equipping weapons or armor into arbitrary combat equipment slots (`security-baseline.md`: validate every input on the server).
- **Recommended Fix:** Add a server-side helper `valid_equip_slots_for(item_type, item_type_id)` in `world.py` mirroring Shaiya PC / `ShaiyaPcInventoryModal.ResolveEquipSlot` (e.g., `1..15` → `{5}`, `16/31` → `{0}`, `17/32` → `{1}`, `18/33` → `{2}`, `20/35` → `{3}`, `21/36` → `{4}`, `19/34` → `{6}`, `24/39` → `{7}`, `22/37` → `{8}`, `23/38` → `{9, 10}`, `40` → `{11, 12}`, `42` → `{13}`, pets `120` → `{14}`, costumes `150` → `{15}`, wings `121/122` → `{16}`, auras `124/126/150(6..9)` → `{17}`, titles → `{18}`) and reject with `self._reject_item(2, 4, "Cannot equip")` if `equip_slot` is not in the valid set.
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Added `WorldSession.valid_equip_slots_for(item_type, item_type_id)` and enforced slot-type matching for slots `0..18` in `equip_item` (`world.py:2268-2355`). Test: `tools/DevServer/test_world.py::test_equip_item_rejects_mismatched_slot_types_and_consumables` (failed before, 147/147 pass now).

#### Finding #2

- **Finding:** Business Logic — `blacksmith_enchant` hardcodes `roll = 0` when `rng` is omitted, causing 100% enchant success to `+20` in live `DevServer`
- **File:** [`shaiya-mobile/tools/DevServer/world.py`](shaiya-mobile/tools/DevServer/world.py#L2635)
- **Line:** 2635
- **Issue:** `dev_server.py:1056` invokes `self.player.blacksmith_enchant(npc_eid, gear_slot, lapisia_slot, mat_slot)` without passing `rng`. `world.py:2635` evaluates `roll = rng.randint(0, 999999) if rng is not None else 0`. Because every `ItemEnchant.ini` probability (`rate`) is `>= 2000`, `0 < rate` is unconditionally `True`, silently bypassing all `+0..+20` enchant failure rates.
- **Why It Matters:** Live gameplay silently grants guaranteed `+20` weapons/armor on every click regardless of `ItemEnchant.ini` (`WeaponStep19 = 0.2%`).
- **Recommended Fix:** Replace `roll = rng.randint(0, 999999) if rng is not None else 0` with `roll = (rng or random).randint(0, 999999)`, and pass a deterministic `rng` (`random.Random(...)` or stub returning `0` / `999999`) in `tools/DevServer/test_world.py` to test both success and failure outcomes.
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Replaced hardcoded `0` with `roll = (rng or random).randint(0, 999999)` in `world.py::blacksmith_enchant` and injected deterministic `rng` in tests. Test: `tools/DevServer/test_world.py::test_blacksmith_enchant_uses_random_roll_when_rng_omitted` (failed before, 147/147 pass now).

#### Finding #3

- **Finding:** Input Validation — `blacksmith_link` and `blacksmith_enchant` allow zero-socket items, non-gear items, and `gear_slot == material_slot`
- **File:** [`shaiya-mobile/tools/DevServer/world.py`](shaiya-mobile/tools/DevServer/world.py#L2565-L2571)
- **Line:** 2565
- **Issue:** In `blacksmith_link` (`world.py:2570`), `max_slots = min(6, idef["slot"] if (idef and idef["slot"] > 0) else 6)` treats `idef["slot"] == 0` as `6` sockets, allowing Lapis linking onto potions, quest items, or non-socketable items; and `int(gear_slot) == int(lapis_slot)` is not rejected, allowing a Lapis stack (`type 30`, `slot 0`) to link into itself. In `blacksmith_enchant` (`world.py:2621-2624`), `int(gear_slot) == int(lapisia_slot)` and non-weapon/non-armor `gear["type"]` are not rejected, allowing potions or Lapisia to be enchanted to `+20`.
- **Why It Matters:** Allows corrupting non-gear items with Lapis sockets or `+20` enchant levels via client or forged packets (`security-baseline.md`).
- **Recommended Fix:** In `blacksmith_link`, reject `int(gear_slot) == int(lapis_slot)` and reject when `idef is not None and idef["slot"] <= 0` or `gear["type"] in (25, 27, 30, 44, 95, 100)` (`max_slots = min(6, idef["slot"])` whenever `idef` exists). In `blacksmith_enchant`, reject `int(gear_slot) == int(lapisia_slot)` and require `gear["type"]` to be an enchantable weapon/armor/shield type (`1..21`, `31..36`, `24`, `39`, `45..65`).
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Added same-slot, zero-socket (`idef["slot"] <= 0`), and `is_enchantable_gear()` checks in `world.py::blacksmith_link` and `blacksmith_enchant`. Test: `tools/DevServer/test_world.py::test_blacksmith_link_and_enchant_reject_zero_socket_non_gear_and_same_slot` (failed before, 147/147 pass now).

### MEDIUM

#### Finding #4

- **Finding:** Validation — `quest_accept` accepts non-existent `quest_id` values and `quest_complete` ignores `item1_count` collection objectives
- **File:** [`shaiya-mobile/tools/DevServer/world.py`](shaiya-mobile/tools/DevServer/world.py#L2491-L2551)
- **Line:** 2498
- **Issue:** `quest_accept` proceeds even when `qdef is None`, inserting arbitrary client-supplied quest IDs into `self.quests`. Additionally, `on_mob_killed` (`world.py:2523`) marks `qstate["status"] = 2` without checking `qdef["item1_count"]`, and `quest_complete` never validates or consumes required quest collection items.
- **Recommendation:** Reject `if qdef is None: return self._reject_npc(4, 4, "Quest unavailable")` in `quest_accept`, and validate/consume required `item1_count` items when marking ready or completing quests.
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Rejected unknown `quest_id` (`qdef is None`) in `world.py::quest_accept` and validated/consumed `item1_count` via `_count_bag_item`/`_consume_bag_item` in `on_mob_killed` and `quest_complete`. Test: `tools/DevServer/test_world.py::test_quest_accept_rejects_unknown_id_and_complete_consumes_collect_items` (failed before, 147/147 pass now).

#### Finding #5

- **Finding:** Security Hygiene — `load_mobile_char_state`, `save_mobile_char_state`, and `save_char_slot` interpolate values via f-strings instead of `EXEC sys.sp_executesql`
- **File:** [`shaiya-mobile/tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L301-L325)
- **Line:** 301
- **Issue:** Unlike `skill_book.py` and `save_warehouse_slot`, the `T00008` helpers `load_mobile_char_state` (`dev_server.py:301-304`), `save_mobile_char_state` (`dev_server.py:318-325`), and `save_char_slot` (`dev_server.py:488, 505-512`) build SQL strings via f-string interpolation rather than parameterized `EXEC sys.sp_executesql`, deviating from `.agents/rules/core/security-baseline.md` ("Bind parameters in every custom query; no interpolated raw SQL"). Values are coerced via `int(...)` and `encode_weapon_enchant(...)`, so there is no immediate SQL injection exploit, making this MEDIUM.
- **Recommendation:** Convert `load_mobile_char_state`, `save_mobile_char_state`, and `save_char_slot` to `EXEC sys.sp_executesql` matching `save_warehouse_slot`.
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Parameterized `load_mobile_char_state`, `save_mobile_char_state`, and `save_char_slot` via `EXEC sys.sp_executesql` (`dev_server.py:301-335, 585-626`). Test: `tools/DevServer/test_dev_server.py::test_mobile_char_state_and_char_slot_use_parameterized_sp_executesql` (failed before, 147/147 pass now).

#### Finding #6

- **Finding:** Reliability — `GatekeeperModal._awaitingTeleport` can remain locked if socket disconnects mid-request
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs`](shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs#L265-L282)
- **Line:** 268
- **Issue:** `OnDestinationClicked` sets `_awaitingTeleport = true` (`GatekeeperModal.cs:268`) and ignores subsequent clicks until `OnGatekeeperTeleported` or `OnNpcActionRejected(Action == 14)` fires. If the socket drops mid-request, `_awaitingTeleport` stays `true` until the modal is closed and re-bound.
- **Recommendation:** Subscribe to `_boundClient.StateChanged` in `GatekeeperModal.Bind` (unsubscribing in `Unbind`) and clear `_awaitingTeleport = false` with `"Connection lost."` whenever state leaves `ConnectionState.InWorld`.
- **Resolution:** ✅ FIXED (traced) — 2026-12-07, /webkit-fix: Subscribed `_boundClient.StateChanged += OnClientStateChanged` in `GatekeeperModal.cs::Bind` (unsubscribed in `Unbind`), clearing `_awaitingTeleport = false` and displaying `"Connection lost."` if state leaves `ConnectionState.InWorld`. Traced: `GatekeeperModal.cs:205-242` (Unity batchmode unavailable in headless shell).

### LOW

None.

### INFO

- **Observation:** Not reviewed (~1,625 files beyond the 40-file cap): Unity art assets, `.meta` files, `.prefab` / `.unity` YAML, extracted JSON/SQLite/icon/audio files, Editor builders, and `T00020` cosmetic catalog/preview scripts (covered separately by `T00020` implementation validation and `T00021` `code-review.md` v2.1). This review focused on the highest-risk backend (`dev_server.py`, `world.py`, `skill_engine.py`), network protocol (`OpcodeTable`, `PacketSerializer`, `GameClient`, `PlayerState`), NPC/economy modals (`WarehouseModal`, `GatekeeperModal`), and post-`T00021` combat/input commits (`d3bc879`, `b04bd2b`, `9d50c33`).
- **Observation:** Pre-existing: Older SQL helpers in `dev_server.py` (`find_account`, `character_stats`, `character_place`, `guild_rows`) remain unparameterized as previously noted in `T00021/summary.md §7`.

---

## Positive Feedback

- **`WorldTapInput` multi-touch state machine (`b04bd2b`):** Tracks up to `10` independent touches with per-touch `OverUi`, prunes dropped Android touches that omit `Ended/Canceled`, and checks `_pinchIdA`/`_pinchIdB` pair continuity so finger swaps never cause camera zoom jumps, with zero heap allocations.
- **`SkillCaster` & `CombatActionWheel` combo windows (`d3bc879`):** Pre-sized `_comboWindows` (16), `_comboTickKeys` (16), bitmask `m_CurrentPageComboMask` early-out in `Update()`, and `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]` static reset keep combat HUD animations strictly allocation-free and domain-reload safe.
- **`WorldBootstrap` entity buff pooling (`d3bc879`):** `_entityBuffListPool` (`Stack<List<ActiveBuffTrack>>`) recycles per-entity buff lists cleanly without per-packet GC churn.
- **Authoritative Warehouse & Gatekeeper protocol (`9d50c33`):** Reusing `InventoryUpdatePacket` containers `3` & `4` preserves full `Quality`/`EnchantLevel`/`Gem1..Gem6` metadata across vault transfers with zero duplicate slot-serialization structs, backed by `EXEC sys.sp_executesql` persistence and `142/142` passing DevServer tests.
- **Contextual HUD Dimming (`TASK-31`):** `ShaiyaPcHudStyler.SetCombatDimming` caches `CanvasGroup` references per utility button with `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]` reset, and `WorldBootstrap.UpdateCombatHudDimming` early-returns on unchanged state with `0 B` `Update()` allocations.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings remain open (Findings #1–#6 closed in fix pass v1.1).

<!-- Run history -->
- v1 — 2026-12-07 — initial review of high-risk backend, network, modal, combat, and input diff (3 HIGH, 3 MEDIUM) — CHANGES REQUIRED
- v1.1 — 2026-12-07 — fix pass by /webkit-fix (Findings #1–#6 closed) — APPROVED (after fix pass v1.1)
