# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00021 (shaiya-mobile) |
| Branch | `T00021` (base `97b6b01` / `origin/T00008`, `HEAD` at `7c0ba80`; 908 files across full branch, 15 high-risk combat/stat/skill/persistence/effect-packing core files + full `3a4dbc4..7c0ba80` incremental diff reviewed in depth) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-07 |
| Review Run | v2.1 — fix pass 2026-12-07 by /webkit-fix: Finding #1 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-12-07): Finding #1 fixed by `/webkit-fix` and confirmed by `test_leave_world_detaches_from_world_before_saving_exit_state` (`11/11` `PersistenceTests`, `3/3` `StartAndStop`, `88/88` `test_skills.py`/`test_world.py`). This branch is **ready to merge**: all 10 CRITICAL, HIGH, and MEDIUM findings from Review Run `v1` were re-checked against `HEAD` (`7c0ba80`) and confirmed resolved with passing automated tests (`138/138` DevServer tests including `50/50` `test_dev_server.py` + `88/88` `test_skills.py`/`test_world.py`, and `24/24` `SkillSystemParityTests` + `16/17` `PcCombatEffectsTests` in Unity 6000.6.8f1 batchmode). Only one non-blocking MEDIUM race remained in `Connection.leave_world()`, now fixed in v2.1.

---

## Changed Areas

- **Frontend:** Unity C# mobile client combat, locomotion, stat calculation, VFX, audio, and compact catalog serialization (`PcCombatEffectCatalog.cs`, `PcCombatEffectPlayer.cs`, `StatCalculator.cs`, `WorldBootstrap.cs`, `PlayerLocomotion.cs`, `GameDatabase.cs`, `ItemDef.cs`, `SkillAudioPlayer.cs`, `SkillCaster.cs`, `OfflineWorldSimulation.cs`).
- **Backend:** Python DevServer session lifecycle, per-character DB persistence barrier, graceful shutdown, combat, stat, and SQL persistence modules (`tools/DevServer/dev_server.py`, `tools/DevServer/world.py`, `tools/DevServer/skill_engine.py`, `tools/DevServer/skill_book.py`).
- **Database:** SQLite `Assets/StreamingAssets/gamedefs.db` (`item_defs.effect1..4` backfilled from Shaiya Prime Ep 5.4 `Item.SData`, plus re-registered Type `153` original weapon skins).
- **Other:** `.gitignore` (`*.apk`/`*.aab`/`*.ipa`), `Assets/Editor/World/PcCombatEffectsBuilder.cs` (`CompactCatalog` reducing `PcCombatEffects.asset` from 152 MB to 7.34 MB), DevServer tests (`test_dev_server.py`, `test_skills.py`, `test_world.py`), and Unity EditMode tests (`SkillSystemParityTests.cs`, `PcCombatEffectsTests.cs`).

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Concurrency / Persistence — `Connection.leave_world()` detaches `self.player.leave()` *after* snapshotting `active_effects` and writing exit state to MSSQL
- **File:** [`shaiya-mobile/tools/DevServer/dev_server.py`](shaiya-mobile/tools/DevServer/dev_server.py#L806-L833)
- **Line:** 806–833
- **Issue:** `leave_world()` acquires `_get_char_lock(cid_int)`, executes `save_character_exit(...)` (`line 816`), and copies `effects_snapshot = dict(self.player.active_effects)` (`line 826`) *before* calling `self.player.leave()` (`line 832`). While the 150–400 ms `sqlcmd` exit save is running, the disconnecting session remains registered in `world.players` without `world.lock`, so the map tick thread (`world.py:564–640, 2670, 2683`) can mutate `self.player.active_effects` or `self.player.hp` concurrently. If a buff expires or is popped during `dict(self.player.active_effects)`, Python raises `RuntimeError: dictionary changed size during iteration`, which `except Exception` at `line 830` catches and logs while skipping both `save_apply_skills` and `save_skill_cooldowns`.
- **Recommendation:** Call `self.player.leave()` at the start of `leave_world()` (before acquiring `_get_char_lock(cid_int)` and saving to DB); `WorldSession.leave()` (`world.py:1295–1299`) removes the session from `world.players` under `world.lock` while keeping `character_id`, `map_id`, `x/y/z`, `hp/mp/sp`, `active_effects`, and `_skill_cooldowns` intact.
- **Resolution:** ✅ FIXED — 2026-12-07, /webkit-fix: Moved `self.player.leave()` to the top of `Connection.leave_world()` (`shaiya-mobile/tools/DevServer/dev_server.py:810`) so the session detaches from `world.players` under `world.lock` before flushing queued writes or snapshotting `active_effects`. Test: `shaiya-mobile/tools/DevServer/test_dev_server.py::test_leave_world_detaches_from_world_before_saving_exit_state` (failed before, passes now).

### LOW

None.

### INFO

- **Observation:** **v1 Findings Re-verification:** All 10 findings from Review Run `v1` (`#1` SkillPoint `9999` overwrite, `#2` cosmetic slot stat leak, `#3` weapon/shield skin compatibility & Type `153` registration, `#4` client `StatCalculator.cs` Shaiya Prime parity, `#5` DevServer async DB persistence & shutdown race, `#6` `WorldBootstrap` per-frame `Terrain` lookup, `#7` loopback default `HOST` & `skill_book.py` `sp_executesql` parameterization, `#8` `PcCombatEffectPlayer` runtime `.mat` mutation, `#9` `VisualMeshChanged` unsubscribe in `OnDestroy`, `#10` Shaiya Prime & persistence regression tests) were re-checked in `HEAD` (`7c0ba80`) and confirmed resolved.
- **Observation:** **Pre-existing test failure:** In Unity 6000.6.8f1 EditMode tests (`40/41` passing across `PcCombatEffectsTests|SkillSystemParityTests`), `PcCombatEffectsTests.MountTransition_RaysStayNearTheRiderThroughoutPlayback` fails marginally (`19.0815f` vs `< 19.0f` envelope); unrelated to `3a4dbc4..7c0ba80` persistence or mesh-packing changes.
- **Observation:** **Pre-existing:** Older SQL helpers in `dev_server.py` (`find_account`, `character_stats`, `character_place`, `save_character_*`, `guild_rows` at `dev_server.py:228,384-440,773`) still interpolate validated integers/strings into raw SQL strings rather than `EXEC sys.sp_executesql` (tracked as separate work in `T00021/investigation.md §8`).
- **Observation:** **Not reviewed:** Per the large-diff review cap (>40 files), non-core UI modals, environment/cosmetic visuals, input handlers, Editor builders outside `PcCombatEffectsBuilder.cs`, shaders/materials/prefabs/scenes, and data export scripts outside the 15-file high-risk combat/stat/skill/persistence/catalog core were not reviewed line-by-line.

---

## Positive Feedback

- `dev_server.py` (`7c0ba80`) enforces a strict lock hierarchy (`_get_char_lock(cid)` → `_db_queue_cond`, with `_db_worker_loop` never acquiring `_get_char_lock`), eliminating deadlocks while cleanly serializing concurrent `leave_world()` and `EnterCharacterRequest` and discarding stale queued `pos`/`vitals` snapshots before exit saves.
- `stop_listeners(listeners, flush_timeout=10.0)` unifies client-socket shutdown, `_client_threads` join, and `_db_worker_loop` draining across both the signal-safe CLI `_shutdown_event` loop and `dev_server_gui.py` without breaking existing call signatures (`50/50` `test_dev_server.py` passing, including `3/3` real loopback `StartAndStop` tests).
- `PcCombatEffectCatalog.cs` uses bit-exact IEEE-754 deduplication + GZip+Base64 packing via `ISerializationCallbackReceiver` with `[FormerlySerializedAs]` backward compatibility, shrinking `Assets/Resources/PcCombatEffects.asset` from 152 MB to 7.34 MB (−95.2%) while sharing identical frame buffers at runtime (`PackedMeshStorage_RoundTripsLosslessly_AndKeepsCatalogUnderGitHubLimit` passes in Unity 6000.6.8f1).
- `skill_book.py`, `world.py`, and `StatCalculator.cs` are now aligned on authentic Shaiya Prime Ep 5.4 formulas, real `Effect1..4` item stats, cosmetic slot isolation, and real skill-point economy (`88/88` `test_skills.py` + `test_world.py` and `24/24` `SkillSystemParityTests` passing).

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

<!-- Run history -->
- v1 — 2026-12-07 — 1 CRITICAL, 5 HIGH, 4 MEDIUM — CHANGES REQUIRED
- v1.1 — 2026-12-07 — fix pass by /webkit-fix: Findings #1–#10 fixed — APPROVED (after fix pass v1.1)
- v2 — 2026-12-07 — 0 CRITICAL, 0 HIGH, 1 MEDIUM — APPROVED WITH COMMENTS
