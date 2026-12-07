# Ticket Summary — Shaiya Core Skill Parity, Prime Formulas, Locomotion Sequence, and DevServer Persistence

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00021 (shaiya-mobile) |
| Feature | Shaiya Core Skill Parity, Prime Ep 5.4 Stat/Damage Formulas, Teleport Locomotion Sync, Compact VFX Catalog & DevServer Persistence |
| Branch | `T00021` (base `97b6b01` / `origin/T00008`, `HEAD` at `b7f18ec`) |
| Spec | None — bug & parity ticket |
| Plan | None — bug & parity ticket (fix plans tracked in `investigation.md` §7 across v1–v3) |
| Summary Run | v1 — 2026-12-07 — initial |
| Sources | `investigation.md` (v1, v1.1, v2, v2.1, v3, v3.1), `code-review.md` (v1, v1.1, v2, v2.1), `git diff 97b6b01...b7f18ec` |

---

## 1. Feature Purpose

Resolved three connected root-cause investigations and two code reviews on `shaiya-mobile` branch `T00021`: (1) full Shaiya Core skill parity (VFX, audio, animations, projectiles, targeting, skill book, and Shaiya Prime Ep 5.4 stat/damage formulas) (`investigation v1.1`, `code-review v1`); (2) false `"Out of range"` rejections after Town Portal (`SID 192`), Charge (`SID 56`), and PvP Black Hole (`SID 341`) caused by `PlayerLocomotion.Teleport()` rewinding client `_sequence` to `0` while DevServer kept `session.sequence = N` (`investigation v2.1`); and (3) DevServer async DB persistence races and shutdown data loss where reconnects read stale state before flushing, exit saves raced with older queued writes and live world ticks, and shutdown bypassed client teardown (`investigation v3.1`, `code-review v2.1`).

## 2. Status

- Investigation: ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1) (`investigation.md`; covers v1.1 skill parity, v2.1 out-of-range sequence fix, and v3.1 DevServer persistence/shutdown fix)
- Code Review: APPROVED (after fix pass v2.1) — READY TO MERGE (`code-review.md`; v1 Findings #1–#10 and v2 Finding #1 all closed)
- Verify: Never run — bug ticket has no `spec.md` (`T00021` folder contains `investigation.md`, `code-review.md`, and `summary.md`)
- Version: `shaiya-mobile` `0.11.0` (`ProjectSettings/ProjectSettings.asset`, `CHANGELOG.md`)
- Ready to merge into `T00008` / `main` (all required automated DevServer and client parity checks pass; two optional manual Play Mode checks from `investigation v2.1` remain unrecorded).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `tools/DevServer/dev_server.py` | M | backend | Loopback default `HOST`, per-character `RLock`, pre-read `flush_db_writes`, stale `pos`/`vitals` discard, early `player.leave()` detach, client-thread join + DB flush in `stop_listeners()`, signal-safe `_shutdown_event` (`code-review v1 #5/#7`, `investigation v3.1`, `code-review v2 #1`) | changed, not planned (no `plan.md`) |
| `tools/DevServer/skill_book.py` | A | backend | Server-authoritative skill book, `sp_executesql` buff/cooldown persistence, real `SkillPoint` cost/refund enforcement (`code-review v1 #1/#7`) | changed, not planned |
| `tools/DevServer/skill_engine.py` | A | backend | Shaiya Prime Ep 5.4 combat engine: 9×9 elemental matrix, `DamageType 0..11`, PvE/PvP damage & status effects (`code-review v1`) | changed, not planned |
| `tools/DevServer/world.py` | M | backend | Prime Ep 5.4 stats (`effect1..4`, Ranged ATK, Lapis), cosmetic slot stat isolation, weapon/shield skin validation including Type `153`, `sequence = 0` reset on Town Portal & Black Hole (`investigation v2.1`, `code-review v1 #2/#3`) | changed, not planned |
| `tools/DevServer/test_dev_server.py` | M | tests | 50/50 tests including loopback default, pre-read flush, stale overwrite prevention, concurrent `leave_world()` serialization, `stop_listeners()` drain, and early world detach (`investigation v3.1`, `code-review v2 #1`) | changed, not planned |
| `tools/DevServer/test_skills.py` | A | tests | Core skill parity, post-teleport range validation, parameterized SQL & skill-point cost/refund, and Prime Ep 5.4 formula tests (`investigation v2.1`, `code-review v1 #1/#10`) | changed, not planned |
| `tools/DevServer/test_world.py` | M | tests | Cosmetic stat isolation and weapon/shield skin compatibility tests (`code-review v1 #2/#3`) | changed, not planned |
| `tools/data-extractor/Program.cs` | M | database | Export `effect1..4` (`MinAtk`, `AddAtk`, `Defense`, `MagicResist`) from `Item.SData` into `gamedefs.db` (`code-review v1`) | changed, not planned |
| `Assets/StreamingAssets/gamedefs.db` | M | database | Backfilled 23,366 `item_defs.effect1..4` rows from Shaiya Prime Ep 5.4 and re-registered Type `153` original weapon skins (`code-review v1 #3`) | changed, not planned |
| `Assets/Scripts/Data/Models/ItemDef.cs` | M | frontend | Added `Effect1..Effect4` item combat fields (`code-review v1 #4`) | changed, not planned |
| `Assets/Scripts/Data/GameDatabase.cs` | M | frontend | Loaded `effect1..4` with legacy fallback in `LoadItemsNative` and `LoadItems` (`code-review v1 #4`) | changed, not planned |
| `Assets/Scripts/Combat/StatCalculator.cs` | M | frontend | Synced client stat calculator to Shaiya Prime Ep 5.4 formulas, removed `case 70:` bonus, skipped `i >= 14` cosmetics, removed bogus Lapis STR fallback (`code-review v1 #4`) | changed, not planned |
| `Assets/Scripts/Combat/PlayerLocomotion.cs` | M | frontend | Kept outbound `_sequence` strictly monotonic across `Teleport()` while advancing `_lastAppliedSequence = _sequence` (`investigation v2.1`) | changed, not planned |
| `Assets/Scripts/Combat/WorldBootstrap.cs` | M | frontend | Cached `_cachedTerrain` via `ResolveCachedTerrain()`, unsubscribed `VisualMeshChanged` in `OnDestroy()`, flushed Charge dash completion in-band (`investigation v2.1`, `code-review v1 #6/#9`) | changed, not planned |
| `Assets/Scripts/Combat/PcCombatEffectCatalog.cs` | M | frontend | Added `ISerializationCallbackReceiver` bit-exact deduplicated GZip+Base64 mesh packing with `[FormerlySerializedAs]` legacy fallback (`code-review v2`) | changed, not planned |
| `Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | M | frontend | Native 3-stage Core EFT playback, pooled allocations, removed runtime shared `.mat` `renderQueue` mutation (`code-review v1 #8`) | changed, not planned |
| `Assets/Scripts/Combat/SkillAudioPlayer.cs` | A | frontend | Shaiya Core `Game.exe` pooled audio cue dispatch without duplicate cues (`code-review v1`) | changed, not planned |
| `Assets/Scripts/Combat/SkillCoreCueTable.cs` | A | frontend | Core skill audio/VFX cue table loader backed by `Resources/SkillCoreCues.json` (`code-review v1`) | changed, not planned |
| `Assets/Editor/World/PcCombatEffectsBuilder.cs` | M | editor | Bundled Core skill EFTs, wired `PackMeshesForStorage()`, added `Shaiya/Compact PC Combat Effects` shrinking `PcCombatEffects.asset` from 152 MB to 7.34 MB (`code-review v2`) | changed, not planned |
| `Assets/Resources/PcCombatEffects.asset` | M | assets | Re-saved in packed mesh format (7.34 MB, 537 extra sequences preserved losslessly) (`code-review v2`) | changed, not planned |
| `Assets/Tests/EditMode/Combat/SkillSystemParityTests.cs` | A | tests | 24/24 EditMode parity tests covering Core cues, forward flip, weapon gates, and `StatCalculator` Prime parity (`code-review v1 #4/#10`) | changed, not planned |
| `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs` | M | tests | Added `PackedMeshStorage_RoundTripsLosslessly_AndKeepsCatalogUnderGitHubLimit` (`code-review v2`) | changed, not planned |
| `.gitignore` | M | config | Ignored `*.apk`, `*.aab`, and `*.ipa` mobile build packages (`git diff 97b6b01...b7f18ec`) | changed, not planned |
| Other UI modals, environment, audio, prefabs, scenes, and `Data/*.json` (~885 files) | A/M | frontend / assets | Supporting NPC/UI modals, extracted Core skill audio/icons/cues, `cosmetics.json` Type `153` re-registration, and scene/prefab updates (`code-review v1`/`v2` INFO Not reviewed) | changed, not planned |

## 4. Architecture Decisions

- Keep client `PlayerLocomotion._sequence` strictly monotonic across `Teleport()` and advance `_lastAppliedSequence = _sequence` rather than resetting to `0` — prevents stale server sequence drops after any teleport or dash (`investigation v2.1`).
- Use a strict per-character lock hierarchy (`_get_char_lock(cid)` → `_db_queue_cond`, with `_db_worker_loop` never acquiring `_get_char_lock`) and discard superseded queued `pos`/`vitals` writes before synchronous exit saves — eliminates reconnect stale reads, exit overwrites, and deadlock risk without blocking TCP gameplay on every `sqlcmd` (`investigation v3.1`, `code-review v2`).
- Detach `self.player.leave()` at the top of `Connection.leave_world()` before flushing queued writes or snapshotting `active_effects` — prevents map tick mutations during the 150–400 ms exit save (`code-review v2 #1`, `✅ FIXED 2026-12-07`).
- Unify client-socket shutdown, `_client_threads` join, and `_db_worker_loop` flush inside `stop_listeners(listeners, flush_timeout=10.0)` driven by a signal-safe `_shutdown_event` in CLI `__main__` — protects both CLI `Ctrl+C`/`SIGTERM`/`q` and `dev_server_gui.py` Stop/close from one API (`investigation v3.1`).
- Store `PcCombatEffectCatalog` mesh frames as bit-exact deduplicated GZip+Base64 (`m_PackedMeshesBase64`) via `ISerializationCallbackReceiver` with `[FormerlySerializedAs]` legacy fallback — shrinks `PcCombatEffects.asset` from 152 MB to 7.34 MB (−95.2%) while staying 100% backward compatible with legacy assets and tests (`code-review v2`).
- Align both DevServer (`world.py`, `skill_engine.py`) and client (`StatCalculator.cs`, `ItemDef.cs`, `GameDatabase.cs`) onto Shaiya Prime Ep 5.4 `Item.SData` `effect1..4` and `ps_game.exe` formulas (`code-review v1 #4`).

## 5. Important Constraints

- `PS_GameData.dbo.Chars.SkillPoint` must always enforce `ISNULL(@points, 0) < @cost` (`@result = 3`), deduct `@cost` on learn, and refund `@refund` on reset; never hardcode `SkillPoint = 9999` (`code-review v1 #1`, `✅ FIXED 2026-12-07`).
- Cosmetic equipment slots (`eslot >= 14`) must be skipped before accumulating `const_*` stats in both `world.py` and `StatCalculator.cs`, and weapon/shield skins (including Type `153`) must validate against `equipment[5]` / `equipment[6]` (`code-review v1 #2/#3`, `✅ FIXED 2026-12-07`).
- DevServer must default `HOST` to `127.0.0.1` (LAN bind opt-in via `SHAIYA_HOST`) and parameterize `skill_book.py` queries via `EXEC sys.sp_executesql` (`code-review v1 #7`, `✅ FIXED 2026-12-07`).
- Never call `FindAnyObjectByType<Terrain>()` per frame in `WorldBootstrap.Update()`, always unsubscribe `LocalPlayerEntity.VisualMeshChanged` in `OnDestroy()`, and never mutate shared `.mat` assets' `renderQueue` at runtime (`code-review v1 #6/#8/#9`, `✅ FIXED 2026-12-07`).
- Every builder mutating `PcCombatEffectCatalog` must call `catalog.PackMeshesForStorage()` before `AssetDatabase.SaveAssets()`, and `PcCombatEffects.asset` must remain well under GitHub's 100 MB limit (`PcCombatEffectsTests`, `code-review v2`).
- Never stage/commit `.apk`/`.aab`/`.ipa` build artifacts (enforced by `.gitignore`) (`git diff 97b6b01...b7f18ec`).

## 6. Open Items

- Manual Play Mode checks from `investigation v2.1` §7 (walk 30+ s, cast Town Portal `SID 192` & Charge `SID 56`, verify zero false `"Out of range"` and no rubber-banding on Gatekeeper/death respawn) — automated unit/EditMode tests pass (`56/56`), manual Play Mode checklist still unticked (`investigation v2.1`).
- Pre-existing EditMode failure: `PcCombatEffectsTests.MountTransition_RaysStayNearTheRiderThroughoutPlayback` (`19.0815f` vs `< 19.0f` envelope; unrelated to `3a4dbc4..b7f18ec`) (`code-review v2 INFO`).

**Optional, not scheduled:** None (all CRITICAL, HIGH, and MEDIUM findings in `code-review.md` v1 and v2 are closed).

## 7. Future Improvements

- Parameterize remaining older SQL helpers in `dev_server.py` (`find_account`, `character_stats`, `character_place`, `save_character_*`, `guild_rows` at `dev_server.py:228,384-440,773`) with `EXEC sys.sp_executesql` — separate ticket recommended (`investigation v3 §8`, `code-review v2 INFO`).
- Avoid calling `m_Player.Teleport(dashPos)` on every interpolation frame during Charge dash (`WorldBootstrap.cs:1963`) — separate locomotion refactor ticket (`investigation v2 §8`).
- Line-by-line review of non-core UI modals, environment visuals, and Editor builders skipped under the >40-file large-diff cap (`code-review v2 INFO Not reviewed`).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [investigation.md](./investigation.md) | v3.1 | ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1) | Detailed root-cause trails, live repro logs, and fix plans for DevServer persistence/shutdown (v3.1), plus run history for out-of-range locomotion (v2.1) and Core skill parity (v1.1) |
| [code-review.md](./code-review.md) | v2.1 | APPROVED (after fix pass v2.1) — READY TO MERGE | Full v2 review & v1.1/v2.1 fix-pass resolutions across all 11 findings and the INFO Not reviewed list |

<!-- Run history -->
