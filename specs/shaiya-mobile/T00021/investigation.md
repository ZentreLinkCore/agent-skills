# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00021 (shaiya-mobile) |
| Investigation Type | Data Integrity |
| Severity | HIGH — reconnects read stale gold/position/vitals/points/cooldowns, disconnecting players' final exit state can be overwritten by older queued writes, and Ctrl+C/SIGTERM/GUI shutdown drops active players' exit position, buffs, and skill cooldowns |
| Affected Area | DevServer Persistence & Session Lifecycle · `dev_server.py`, `dev_server_gui.py` · Backend / Persistence |
| Branch Analyzed | `T00021`, commit `3a4dbc4` (follow-up on `.agents/specs/shaiya-mobile/T00021/code-review.md` Finding #5) |
| Investigation Date | 2026-12-07 |
| Investigation Run | v3.1 — fix pass 2026-12-07 by /webkit-fix: all 5 §7 Fix Plan steps applied on branch `T00021`; not re-investigated |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED (after fix pass v3.1)

### Summary

Fix pass v3.1 (2026-12-07): All 5 §7 Fix Plan steps applied by `/webkit-fix` and confirmed by DevServer regression tests (`50/50` in `test_dev_server.py` including all 4 new persistence regression tests + `3/3` `StartAndStop` loopback tests, and `88/88` in `test_skills.py` + `test_world.py`). Although commit `3a4dbc4` added `flush_db_writes()` and made disconnect skill-state saves synchronous to address T00021 code-review Finding #5, `dev_server.py` still splits character persistence across an unsynchronized background daemon queue (`_db_worker_loop`) and synchronous TCP-thread writes without a per-character lifecycle barrier or graceful client-drain shutdown. Live in-memory reproduction confirms four remaining failure modes: (1) `EnterCharacterRequest` reads `Chars` stats, `Money`, position, `Point`, and `ShaiyaMobileCharState` **before** `flush_db_writes()` runs at `dev_server.py:740`; (2) synchronous `leave_world()` / `is_logout_flush` writes do not drain older queued `("pos", cid)` / `("vitals", cid)` writes first, allowing stale queued snapshots to overwrite the final exit state; (3) no per-character lock serializes a departing socket's `leave_world()` ahead of a reconnecting socket's `EnterCharacterRequest`; and (4) CLI `_instant_shutdown` (`os._exit(0)` from a signal handler) and `stop_listeners()` (used by `dev_server_gui.py`) never wait for active clients' `leave_world()` or flush `_db_worker_loop` safely before exit. Adding a per-character I/O lock, moving `flush_db_writes(char_id=cid)` before `EnterCharacterRequest` reads and `leave_world()`/`is_logout_flush` writes, and unifying client-thread join + DB flush inside `stop_listeners()` driven by a signal-safe `threading.Event` eliminates all four races.

---

## 2. Issue Description

- **Reported Symptom:** Follow-up root-cause investigation of `shaiya-mobile/tools/DevServer/dev_server.py` Finding #5 from `.agents/specs/shaiya-mobile/T00021/code-review.md` ("Persistence Race & Data Loss — `dev_server.py` queues disconnect skill-state saves on a daemon thread and exits via `os._exit(0)` without flushing").
- **Expected Behavior:** Every character mutation persisted through `dev_server.py` (`Chars` position/vitals/gold, `Users_Master.Point`, `ShaiyaMobileCharState`, `CharApplySkills`, `CharSkills.[Delay]`) must be strictly ordered per character, visible to any immediate reconnect (`EnterCharacterRequest`), never rolled back by older queued writes on disconnect, and cleanly flushed for all connected players on CLI (`Ctrl+C`/`SIGTERM`/`q`) or GUI (`Stop`/window close) shutdown.
- **Actual Behavior:**
  1. Reconnecting while any async write (`gold`, `pos`, `vitals`, `points`, `unviewed`) for `char_id` is in flight loads stale values during `EnterCharacterRequest` (`dev_server.py:848–881`, `629–673`) because `flush_db_writes(timeout=3.0, char_id=cid)` is not called until `enter_world()` line `740` (after all five DB reads have already completed).
  2. Disconnecting (`leave_world()`, `dev_server.py:784`) or sending a logout position flush (`is_logout_flush`, `dev_server.py:908`) writes synchronously while older `("pos", cid)` / `("vitals", cid)` writes remain queued or in flight on `_db_worker_loop`; when the background thread finishes those older writes, they overwrite the final exit position/vitals in `PS_GameData.dbo.Chars`.
  3. Reconnecting on a new socket while the old socket's thread is still inside `leave_world()` (`save_character_exit`, `save_apply_skills`, `save_skill_cooldowns`) sees `flush_db_writes(char_id=cid) == True` immediately and loads stale buffs/cooldowns before the old socket commits them.
  4. Stopping the CLI server (`Ctrl+C`, `SIGTERM`, or `q`) triggers `_instant_shutdown` (`dev_server.py:1191–1199`), which closes only listening sockets, never closes `_clients` or runs `leave_world()` for online players, acquires `_db_queue_lock` and calls `print(..., flush=True)` inside a signal handler, ignores `flush_db_writes()`'s `bool` return, and exits via `os._exit(0)`. Stopping or closing the GUI (`dev_server_gui.py:207,230`) calls `stop_listeners()` (`dev_server.py:1165–1183`), which returns immediately without joining `serve_client` threads or calling `flush_db_writes()`.
- **Steps to Reproduce:**
  1. **Stale reconnect read:** Enqueue a slow `("gold", 42)` write via `enqueue_db_write` and send `EnterCharacterRequest(42)`; observe `character_stats`, `character_inventory`, `character_place`, `account_points`, and `load_mobile_char_state` reading pre-write DB values before `flush_db_writes` executes at `line 740`.
  2. **Out-of-order exit overwrite:** Enqueue an older `("pos", 42)` write (`x=10.0`), then call `conn.leave_world()` with final `x=99.0`, then release the queued write; observe `save_character_position(42, ..., x=10.0)` running after `save_character_exit(42, ..., x=99.0)` and reverting DB `PosX` to `10.0`.
  3. **Concurrent disconnect/reconnect:** Hold Socket 1 inside `conn1.leave_world()` (`save_skill_cooldowns` saving `60.0s`), then call `flush_db_writes(timeout=0.5, char_id=42)` on Socket 2; observe it returning `True` immediately while DB cooldown is still `0.0`.
  4. **Shutdown without client drain / DB flush:** Enqueue a pending write and call `stop_listeners([])` (or send `SIGINT` while a client is logged in); observe `stop_listeners()` returning while `_db_worker_loop` is still busy, and `_instant_shutdown` calling `os._exit(0)` without running `conn.leave_world()` for any connected player.
- **Reproduced:** YES — all four failure modes reproduced deterministically in-memory against `shaiya-mobile/tools/DevServer/dev_server.py` (commit `3a4dbc4`) with mocked `query()` / persistence hooks (read-only; no live DB modified).
- **Frequency and Reach:** Affects every player connected to `dev_server.py` (CLI and `dev_server_gui.py`) on server stop/restart, quick relog/reconnect, or disconnect within one `sqlcmd` latency window (~150–600 ms) of a queued position/vitals/gold/points write.
- **First Seen:** Introduced on branch `T00021` in commit `3a4dbc4` (`enqueue_db_write`, `flush_db_writes`, `_instant_shutdown` in `shaiya-mobile/tools/DevServer/dev_server.py`); `stop_listeners()` lacking thread-join/flush has existed since `dev_server.py` initial creation.

**Error / log excerpt:**

```text
REPRO 1 (stale reads before flush): {'stats_gold_at_read': 100, 'inv_gold': 100, 'place_pos': (1.0, 0.0, 1.0), 'dp_at_read_gold': 100, 'mobile_at_read_gold': 100} | final DB gold: 999 | session gold: 100 | session pos: (1.0, 1.0)
REPRO 2 (exit overwritten by older queued pos): write_order= [('sync_exit', 99.0), ('queued_pos', 10.0)] | final DB x= 10.0 (expected 99.0)
REPRO 3 (concurrent leave_world vs reconnect): flush_db_writes returned= True | cooldown read by socket 2= 0.0 | saved after leave_world= 60.0
REPRO 4 (stop_listeners returns before DB flush): db_finished_at_return= False | pending_or_in_flight= True
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | Commit `3a4dbc4` already resolved all Finding #5 disconnect/reconnect/shutdown races completely | Inspected `dev_server.py:114–174`, `626–801`, `846–917`, `1165–1212`; ran REPRO 1–4 against `3a4dbc4`. All four races still reproduce live. | Ruled out |
| H2 | `EnterCharacterRequest` calls `character_stats`, `character_inventory`, `character_place`, `account_points`, and `load_mobile_char_state` before `enter_world()` reaches `flush_db_writes(timeout=3.0, char_id=cid)` at line `740` | `dev_server.py:848, 857, 629, 666, 671` execute sequentially before `dev_server.py:740`; REPRO 1 confirmed session loaded stale `gold=100` and `pos=(1.0, 1.0)` while DB flushed `gold=999` and `pos=(88.0, 88.0)`. | Confirmed |
| H3 | Synchronous `leave_world()` (`save_character_exit`) and `is_logout_flush` (`save_character_position`) race with older queued `("pos", cid)` / `("vitals", cid)` tasks in `_db_worker_loop` | `dev_server.py:784` and `dev_server.py:908` invoke synchronous DB writes without draining or dropping pending async writes for `cid`; REPRO 2 confirmed `write_order = [('sync_exit', 99.0), ('queued_pos', 10.0)]`, reverting DB `PosX` to `10.0`. | Confirmed |
| H4 | `flush_db_writes(char_id=cid)` does not wait for another socket thread's synchronous `leave_world()` execution, allowing a reconnecting socket to read stale `Chars` / `CharSkills.[Delay]` / `CharApplySkills` | `dev_server.py:156–173` inspects only `_db_pending` and `_db_in_flight`; `dev_server.py:779–800` runs on the disconnecting `serve_client` thread with no per-character lock. REPRO 3 confirmed `flush_db_writes` returned `True` while Socket 1 had not yet written cooldown `60.0`. | Confirmed |
| H5 | `_instant_shutdown` (CLI) and `stop_listeners()` (GUI/tests) drop online players' exit state/buffs/cooldowns and risk signal-handler deadlock or premature daemon termination | `dev_server.py:1191–1201` closes only `listeners`, never closes `_clients` or runs `leave_world()`, acquires `_db_queue_lock` and prints inside a POSIX signal handler, ignores `flush_db_writes()` return value, and calls `os._exit(0)`. `dev_server.py:1165–1183` closes `_clients` without joining `serve_client` threads or calling `flush_db_writes()`; `dev_server_gui.py:230–233` immediately exits after `stop_listeners()`. REPRO 4 confirmed `stop_listeners` returns with `db_finished_at_return=False`. | Confirmed |

### Root Cause

`shaiya-mobile/tools/DevServer/dev_server.py` lacks a unified per-character persistence barrier and a clean client-draining shutdown sequence. Specifically:

1. **Late flush placement:** `flush_db_writes(timeout=3.0, char_id=cid)` sits at `dev_server.py:740`, *after* `EnterCharacterRequest` (`lines 848–857`) and `enter_world()` (`lines 629–673`) have already read `Chars`, `CharItems`, `Users_Master.Point`, and `ShaiyaMobileCharState` from MSSQL.
2. **Unsynchronized sync-vs-async writers:** `leave_world()` (`line 784`) and `is_logout_flush` (`line 908`) write directly to `PS_GameData.dbo.Chars` on the TCP thread without draining or superseding queued `("pos", cid)` / `("vitals", cid)` entries on `_db_worker_loop`, allowing out-of-order stale overwrites.
3. **Missing per-character serialization across connections:** No per-`char_id` lock coordinates a disconnecting `serve_client` thread running `leave_world()` against a reconnecting `serve_client` thread running `EnterCharacterRequest`.
4. **Incomplete, signal-unsafe shutdown:** CLI `_instant_shutdown` (`lines 1191–1201`) skips closing active client sockets (so `serve_client`'s `finally: conn.leave_world()` never runs), performs lock acquisition and I/O inside a POSIX signal handler, ignores `flush_db_writes()` timeout failures, and calls `os._exit(0)`; meanwhile `stop_listeners()` (`lines 1165–1184`, used by `dev_server_gui.py:207,230`) closes client sockets without joining `serve_client` threads or flushing `_db_worker_loop`.

### Evidence

- [`shaiya-mobile/tools/DevServer/dev_server.py:114-174`](shaiya-mobile/tools/DevServer/dev_server.py#L114-L174) — `_db_worker_loop` runs on `daemon=True` (`line 149`); `flush_db_writes` only checks `_db_order`, `_db_pending`, and `_db_in_flight` and cannot observe synchronous `leave_world()` writes running on `serve_client` threads.
- [`shaiya-mobile/tools/DevServer/dev_server.py:846-881`](shaiya-mobile/tools/DevServer/dev_server.py#L846-L881) — `EnterCharacterRequest` reads `character_stats` (`line 848`) and `character_inventory` (`line 857`, including `Chars.Money`) before calling `self.enter_world(...)` (`line 881`).
- [`shaiya-mobile/tools/DevServer/dev_server.py:626-741`](shaiya-mobile/tools/DevServer/dev_server.py#L626-L741) — `enter_world()` reads `character_place` (`line 629`), `account_points` (`line 666`), and `load_mobile_char_state` (`line 671`), enqueues `("enter", cid)` (`line 733`), and only then calls `flush_db_writes(timeout=3.0, char_id=cid)` (`line 740`, return value discarded).
- [`shaiya-mobile/tools/DevServer/dev_server.py:779-800`](shaiya-mobile/tools/DevServer/dev_server.py#L779-L800) — `leave_world()` executes synchronous `save_character_exit`, `save_apply_skills`, and `save_skill_cooldowns` with no per-character lock and without draining/canceling pending `("pos", cid)` or `("vitals", cid)` writes first.
- [`shaiya-mobile/tools/DevServer/dev_server.py:903-916`](shaiya-mobile/tools/DevServer/dev_server.py#L903-L916) — `PlayerMoveRequest` runs synchronous `save_character_position` on `is_logout_flush` (`line 908`) without draining/canceling an older queued `("pos", cid)` write (`line 912`).
- [`shaiya-mobile/tools/DevServer/dev_server.py:1075-1100`](shaiya-mobile/tools/DevServer/dev_server.py#L1075-L1100) — `serve_client()` tracks client sockets in `_clients` (`line 1078`) but does not track the worker threads, and only calls `conn.leave_world()` in `finally:` (`line 1097`).
- [`shaiya-mobile/tools/DevServer/dev_server.py:1165-1184`](shaiya-mobile/tools/DevServer/dev_server.py#L1165-L1184) — `stop_listeners()` closes sockets asynchronously, clears `_clients`, stops map tick threads, and returns immediately without joining `serve_client` threads or calling `flush_db_writes()`.
- [`shaiya-mobile/tools/DevServer/dev_server.py:1191-1212`](shaiya-mobile/tools/DevServer/dev_server.py#L1191-L1212) — `_instant_shutdown` closes only listener sockets (`lines 1193–1197`), calls `print()` and `flush_db_writes(timeout=5.0)` inside `SIGINT`/`SIGTERM` handler (ignoring return value), and kills the process with `os._exit(0)` (`line 1199`) without closing `_clients` or invoking `leave_world()`.
- [`shaiya-mobile/tools/DevServer/dev_server_gui.py:206-209,226-233`](shaiya-mobile/tools/DevServer/dev_server_gui.py#L226-L233) — GUI `_on_stop` and `_close` rely solely on `ds.stop_listeners(self._listeners)` before `self.destroy()`, terminating daemon writer/client threads mid-write on window close.

### Cause Chain

1. **Reconnect stale-read chain:** Player spends gold / moves / takes damage (`enqueue_db_write` queues slow `sqlcmd` on `_db_worker_loop`) → Player relogs (`EnterCharacterRequest`) → `dev_server.py:848, 857, 629, 666, 671` read `Chars` / `Users_Master` / `ShaiyaMobileCharState` **before** `flush_db_writes` runs at `line 740` → Client spawns with stale gold, position, vitals, DP/SP, or unviewed count.
2. **Disconnect stale-overwrite chain:** Player moves (`enqueue_db_write(("pos", cid), old_pos)`) → Player disconnects (`serve_client` `finally:` → `leave_world()`) → `save_character_exit(cid, final_pos, final_vitals)` commits synchronously (`line 784`) while older `("pos", cid)` is still queued/in-flight → `_db_worker_loop` executes `save_character_position(cid, old_pos)` afterwards → Final exit position/vitals are silently overwritten with older data.
3. **Rapid reconnect race chain:** Socket 1 disconnects and enters `leave_world()` (`save_character_exit`, `save_apply_skills`, `save_skill_cooldowns` on Socket 1's thread) → Socket 2 immediately sends `EnterCharacterRequest(cid)` → `flush_db_writes(char_id=cid)` returns `True` immediately because Socket 1's writes are not in `_db_pending`/`_db_in_flight` → Socket 2 loads stale cooldowns/buffs before Socket 1 finishes saving.
4. **Shutdown data-loss chain:** Operator presses `Ctrl+C` / sends `SIGTERM` / closes GUI window → CLI `_instant_shutdown` never closes `_clients` (so `leave_world()` never runs) and calls `os._exit(0)` after a 5 s unchecked flush (from a signal handler); GUI `_close` calls `stop_listeners()` (which neither joins client threads nor flushes `_db_worker_loop`) and exits → All connected players lose up to 8 s of movement, plus all active buffs (`CharApplySkills`) and skill cooldowns (`CharSkills.[Delay]`), and any queued writes not yet executed are silently discarded.

### Confidence

High — all four failure modes are proven directly in source and reproduced deterministically in-memory against commit `3a4dbc4`.

### Specification Check

N/A — no spec for DevServer internal persistence threading; expected behavior derives from T00021 code-review Finding #5 (`code-review.md:82-90`) and Shaiya persistence integrity requirements (`T00008` / `T00021`).

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/tools/DevServer/dev_server.py` | 114–174 | Root cause — async write queue lacks drop-superseded helper and cannot coordinate with sync `leave_world()` writers |
| `shaiya-mobile/tools/DevServer/dev_server.py` | 626–741, 846–881 | Root cause — `EnterCharacterRequest` / `enter_world()` reads persisted state before calling `flush_db_writes(char_id=cid)` and without per-character serialization |
| `shaiya-mobile/tools/DevServer/dev_server.py` | 779–800, 903–916 | Root cause — synchronous `leave_world()` and `is_logout_flush` execute without draining/superseding queued async writes for `cid` and without per-character locking |
| `shaiya-mobile/tools/DevServer/dev_server.py` | 1075–1100, 1165–1212 | Root cause — `serve_client` threads untracked; `stop_listeners()` does not join client threads or flush DB; `_instant_shutdown` skips client teardown, runs lock/I/O inside signal handler, and calls `os._exit(0)` |
| `shaiya-mobile/tools/DevServer/dev_server_gui.py` | 206–209, 226–233 | Caller / symptom surface — relies on `ds.stop_listeners()` to cleanly persist state on Stop and window close |
| `shaiya-mobile/tools/DevServer/test_dev_server.py` | 627–647 | Test surface — currently verifies only isolated `flush_db_writes` drain, not reconnect ordering, exit overwrite, concurrent `leave_world()`, or `stop_listeners()` drain |

### Affected Data

- **Tables / models:** `PS_GameData.dbo.Chars` (`Map`, `PosX`, `PosY`, `PosZ`, `HP`, `MP`, `SP`, `Money`, `LeaveDate`), `PS_GameData.dbo.CharApplySkills`, `PS_GameData.dbo.CharSkills` (`[Delay]`), `PS_UserData.dbo.Users_Master` (`Point`), `PS_GameData.dbo.ShaiyaMobileCharState` (`UnviewedMallItems`, `SpPoints`).
- **Already-affected records:** Transient per-session state only (rollback of last position/vitals/gold/buffs/cooldowns on affected disconnect/shutdown events); no schema corruption or permanent structural inconsistency.
- **Read-only query to find them:**

```sql
-- Read-only audit: inspect recent character exit timestamps, positions, active buffs, and cooldowns
SELECT TOP 50 c.CharID, c.CharName, c.Map, c.PosX, c.PosY, c.PosZ, c.HP, c.MP, c.SP, c.Money, c.JoinDate, c.LeaveDate,
       (SELECT COUNT(*) FROM PS_GameData.dbo.CharApplySkills a WHERE a.CharID = c.CharID) AS ActiveBuffs,
       (SELECT COUNT(*) FROM PS_GameData.dbo.CharSkills s WHERE s.CharID = c.CharID AND s.[Delay] > 0) AS ActiveCooldowns
FROM PS_GameData.dbo.Chars c
WHERE c.Del = 0
ORDER BY ISNULL(c.LeaveDate, c.JoinDate) DESC;
```

### Affected Endpoints and Views

- TCP Game Server (`127.0.0.1:30810`) opcodes: `EnterCharacterRequest`, `PlayerMoveRequest` (`is_logout_flush`), client socket disconnect (`serve_client` `finally:`).
- DevServer CLI (`dev_server.py` `__main__`: `SIGINT`, `SIGTERM`, `stdin` quit) and DevServer GUI (`dev_server_gui.py`: Stop button and `WM_DELETE_WINDOW`).

### Dependencies

- `shaiya-mobile/tools/DevServer/dev_server_gui.py` — calls `ds.start_listeners()` and `ds.stop_listeners(listeners)`; upgrading `stop_listeners()` to join client threads and flush DB writes automatically makes GUI Stop and window close safe without changing its API signature.
- `shaiya-mobile/tools/DevServer/skill_book.py` — `save_apply_skills`, `save_skill_cooldowns`, `load_apply_skills`, `load_skill_cooldowns` are called inside `leave_world()` and `enter_world()`; no changes needed in `skill_book.py`.
- `shaiya-mobile/tools/DevServer/test_dev_server.py` — calls `stop_listeners()`, `flush_db_writes()`, `enqueue_db_write()`, and `Connection.handle()` directly; default parameters on `stop_listeners(listeners, flush_timeout=10.0)` preserve full backward compatibility.

---

## 5. Recommended Solution

### Approach

Keep the existing single-file architecture in `dev_server.py` (`enqueue_db_write` + `flush_db_writes` + `stop_listeners`) and close all four gaps with four targeted, composable primitives:

1. **Per-character persistence lock (`_get_char_lock(cid)`):** Maintain a module-level `_char_locks_guard = threading.Lock()` + `_char_locks = {}` mapping `int(cid) -> threading.RLock()`. Acquire `_get_char_lock(cid)` around:
   - `EnterCharacterRequest`'s initial flush + DB reads + `enter_world()` setup (so Socket 2 waits until Socket 1's `leave_world()` completes), and
   - `leave_world()`'s drain + synchronous `save_character_exit` / `save_apply_skills` / `save_skill_cooldowns` block.
2. **Pre-read & pre-sync-write draining (`flush_db_writes` + superseded-key discard):**
   - Add a helper `discard_pending_db_writes(keys)` that removes stale still-queued `("pos", cid)` / `("vitals", cid)` entries from `_db_pending` and `_db_order` under `_db_queue_cond`, then waits for any already-in-flight write for `cid` to finish (`flush_db_writes(timeout=5.0, char_id=cid)`).
   - Call `flush_db_writes(timeout=5.0, char_id=cid)` **at the top of `EnterCharacterRequest`** (before `character_stats` at `line 848`), logging a warning if it returns `False`, and remove the redundant late `flush_db_writes` at `line 740`.
   - Call `discard_pending_db_writes([("pos", cid), ("vitals", cid)])` + `flush_db_writes(timeout=5.0, char_id=cid)` at the top of `leave_world()` before `save_character_exit()`, and `discard_pending_db_writes([("pos", cid)])` + `flush_db_writes(timeout=5.0, char_id=cid)` before `is_logout_flush`'s synchronous `save_character_position()` at `line 908`.
3. **Graceful client-thread drain + DB flush in `stop_listeners()`:**
   - Track active `serve_client` `threading.Thread` objects in `_client_threads` under `_clients_lock` (added in `serve_client` start, discarded in `finally:` after `conn.leave_world()`).
   - In `stop_listeners(listeners, flush_timeout=10.0)`:
     1. Close all listening sockets.
     2. Snapshot and clear `_clients` and `_client_threads` under `_clients_lock`; call `sock.shutdown(socket.SHUT_RDWR)` (ignoring `OSError`) and `sock.close()` on every client socket so blocked `recv()` calls wake immediately and execute `finally: conn.leave_world()`.
     3. Join each captured client thread (excluding `threading.current_thread()`) up to a shared deadline (`flush_timeout`).
     4. Clear `_sessions` and call `world.stop_all()`.
     5. Call `ok = flush_db_writes(timeout=flush_timeout)` and log a clear warning if `not ok`.
4. **Signal-safe CLI shutdown loop (no `os._exit(0)` and no lock/I/O inside signal handler):**
   - In `if __name__ == "__main__":`, create `_shutdown_event = threading.Event()`.
   - Signal handlers (`SIGINT`, `SIGTERM`) and `_stdin_quit_watcher` ONLY call `_shutdown_event.set()`.
   - Replace `while True: time.sleep(0.25)` with `while not _shutdown_event.is_set(): _shutdown_event.wait(0.25)`, followed by `print("\nStopping dev server...", flush=True)`, `stop_listeners(listeners, flush_timeout=10.0)`, and normal process exit (falling off main / `sys.exit(0)`).

### Changes

| File | Change |
| --- | --- |
| `shaiya-mobile/tools/DevServer/dev_server.py` | Add `_get_char_lock(cid)` (`RLock`), `discard_pending_db_writes(keys)`, and `_client_threads` tracking; move `flush_db_writes(timeout=5.0, char_id=cid)` to the start of `EnterCharacterRequest` under `_get_char_lock(cid)`; discard superseded `pos`/`vitals` and flush in-flight writes before `leave_world()` (under `_get_char_lock(cid)`) and `is_logout_flush`; update `stop_listeners()` to shutdown/close clients, join `_client_threads`, and `flush_db_writes()` with warning on timeout; replace `_instant_shutdown` / `os._exit(0)` with a signal-safe `_shutdown_event` main loop calling `stop_listeners()`. |
| `shaiya-mobile/tools/DevServer/test_dev_server.py` | Add unit/regression tests for (1) `EnterCharacterRequest` flushing queued writes before reading stats/inventory/place, (2) `leave_world()` not being overwritten by older queued `("pos", cid)` / `("vitals", cid)` writes, (3) concurrent `leave_world()` serializing ahead of reconnecting `EnterCharacterRequest`, and (4) `stop_listeners()` joining active `serve_client` teardown and flushing `_db_worker_loop` before returning. |

### Why This Approach

- Fixes every single link in all four cause chains with zero schema changes, zero protocol changes, and zero changes required in `skill_book.py`, `world.py`, or `dev_server_gui.py`.
- Reuses `enqueue_db_write`, `flush_db_writes`, `_db_queue_cond`, `_clients_lock`, and `stop_listeners` already present in `dev_server.py`.
- Unifying client-thread teardown and DB flush inside `stop_listeners()` fixes both CLI shutdown and `dev_server_gui.py` Stop/window-close from one single code path.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Remove `_db_worker_loop` entirely and make every DB write synchronous on TCP handler threads | Every periodic 8 s position save, gold pickup, and vitals tick would stall the player's TCP receive loop for 150–400 ms (`sqlcmd` process spawn), causing noticeable movement/combat freezes. |
| Route `leave_world()` writes back onto `_db_worker_loop` and only flush on shutdown | Still fails REPRO 1 (late flush in `enter_world()`), REPRO 3 (a second socket reconnecting while `leave_world()` hasn't enqueued yet), and REPRO 4 (`_instant_shutdown` never closing `_clients` or calling `leave_world()`). |
| Switch `dev_server.py` to `pyodbc` / persistent connection pooling | Large dependency/packaging change (`build_exe.py` / Windows standalone `.exe`) out of scope for fixing the concurrency and lifecycle ordering bug. |

### Data Correction

Not needed — no schema corruption or invalid persisted rows; affected records only experienced transient session-state rollback and self-heal on normal play.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Per-character `RLock` is scoped strictly to `cid` (never held across different characters or across `_db_worker_loop` callbacks, so `_db_worker_loop` cannot deadlock against `_get_char_lock(cid)`). Verify with `test_dev_server.py`, `test_skills.py`, and `test_world.py`. |
| Data / migration | Low | No schema or SQL changes; only changes ordering of existing DB reads/writes and shutdown draining. |
| Deployment | Low | Stopping the CLI or GUI server with active players will take ~0.3–2.0 s instead of instant `os._exit(0)` while `leave_world()` and queued DB writes flush; bounded by `flush_timeout=10.0` so a hung DB never hangs shutdown indefinitely. |
| Rollback | Low | Isolated to `dev_server.py` (and new unit tests in `test_dev_server.py`); reverting the single commit restores previous behavior cleanly. |

---

## 7. Fix Plan

- [x] Add `_get_char_lock(cid)` (`RLock`), `discard_pending_db_writes(keys)`, and `_client_threads` tracking (registered/unregistered in `serve_client()`) — `shaiya-mobile/tools/DevServer/dev_server.py`
- [x] Wrap `EnterCharacterRequest` (`line 846`) with `_get_char_lock(cid)` and call `flush_db_writes(timeout=5.0, char_id=cid)` **before** `character_stats` / `character_inventory` / `enter_world()`, logging a warning on timeout — `shaiya-mobile/tools/DevServer/dev_server.py`
- [x] Wrap `leave_world()` (`line 779`) with `_get_char_lock(cid)` and discard superseded queued `("pos", cid)` / `("vitals", cid)` writes + flush in-flight writes for `cid` before `save_character_exit()` (and similarly before `is_logout_flush` at `line 906`) — `shaiya-mobile/tools/DevServer/dev_server.py`
- [x] Update `stop_listeners(listeners, flush_timeout=10.0)` to shutdown/close all `_clients`, join `_client_threads` up to deadline, stop worlds, and call `flush_db_writes(timeout=flush_timeout)` with timeout warning; replace `_instant_shutdown` / `os._exit(0)` with a signal-safe `_shutdown_event` main loop calling `stop_listeners()` — `shaiya-mobile/tools/DevServer/dev_server.py`
- [x] Add regression tests covering all four reproduced races (pre-read flush on `EnterCharacterRequest`, exit-vs-queued overwrite prevention, concurrent `leave_world()` vs reconnect serialization, and `stop_listeners()` client-join + DB flush) — `shaiya-mobile/tools/DevServer/test_dev_server.py`

**Effort:** small (two files: `dev_server.py` + `test_dev_server.py`)

### Verification Checklist

- [x] `python3 -m unittest shaiya-mobile/tools/DevServer/test_dev_server.py shaiya-mobile/tools/DevServer/test_skills.py shaiya-mobile/tools/DevServer/test_world.py` (`50/50` in `test_dev_server.py` including `3/3` `StartAndStop` loopback tests + `88/88` in `test_skills.py` and `test_world.py`)
- [x] All four reproduction cases from §2 (stale read on reconnect, exit overwrite by older queued `pos`/`vitals`, concurrent `leave_world()` vs `EnterCharacterRequest`, and `stop_listeners()` / CLI shutdown drain) failed before the fix and pass now
- [x] Verified `dev_server_gui.py` compiles cleanly (`py_compile`) and its `ds.stop_listeners(listeners)` call sites remain fully signature-compatible

---

## 8. Other Findings

- `dev_server.py:225-229` (`find_account`) and several other helper queries in `dev_server.py` (`character_stats`, `character_place`, `save_character_exit`, `save_character_position`, `save_character_gold`, `guild_rows` at `line 746`) still interpolate validated integers/strings into raw SQL strings rather than `EXEC sys.sp_executesql` — `shaiya-mobile/tools/DevServer/dev_server.py:228,384-440,746` — separate ticket recommended.

---

## 9. Resolution

Fixed on branch `T00021` (2026-12-07, fix pass v3.1):
- **Per-character serialization & queue discard (`dev_server.py`):** Added `_get_char_lock(cid)` (`RLock`), `discard_pending_db_writes(keys)`, and `_client_threads` registration in `serve_client()`.
- **Pre-read flush & disconnect ordering (`dev_server.py`):** Wrapped `EnterCharacterRequest` under `_get_char_lock(cid)` and moved `flush_db_writes(timeout=5.0, char_id=cid)` before `character_stats` / `character_inventory` / `enter_world()` (removing the redundant late flush in `enter_world()`); wrapped `leave_world()` and `is_logout_flush` under `_get_char_lock(cid)` with `discard_pending_db_writes` + `flush_db_writes` before synchronous `save_character_exit()` / `save_character_position()`.
- **Graceful client-drain & signal-safe shutdown (`dev_server.py`):** Updated `stop_listeners(listeners, flush_timeout=10.0)` to shutdown/close client sockets, join active `_client_threads`, stop worlds, and flush queued DB writes with timeout warnings; replaced `_instant_shutdown` (`os._exit(0)` in signal handler) with a signal-safe `_shutdown_event` main loop calling `stop_listeners()`.
- **Regression tests (`test_dev_server.py`):** Added 4 deterministic regression tests covering all four failure modes (all 4 failed before the fix and pass now).
- **Verification runs:**
  - `python3 -m py_compile` on `dev_server.py`, `dev_server_gui.py`, `test_dev_server.py` → **OK**.
  - `test_dev_server.py` → **50/50 passed** (47/47 non-socket + 3/3 `StartAndStop` loopback socket tests).
  - `test_skills.py` + `test_world.py` → **88/88 passed**.

<!-- Run history -->
- v1 — 2026-12-06 — initial Shaiya Core vs Mobile skill parity investigation — ✅ ROOT CAUSE CONFIRMED
- v1.1 — 2026-12-06 — fix pass by /webkit-fix (all 9 Core skill parity steps applied & verified on T00021) — ✅ ROOT CAUSE CONFIRMED
- v2 — 2026-12-06 — Out of range bug after Town Portal / Charge / PvP Black Hole — ✅ ROOT CAUSE CONFIRMED
- v2.1 — 2026-12-06 — fix pass by /webkit-fix (all 5 Out-of-range movement sequence steps applied & verified on T00021) — ✅ ROOT CAUSE CONFIRMED
- v3 — 2026-12-07 — follow-up investigation of T00021 code-review Finding #5 (`dev_server.py` persistence & shutdown races) — ✅ ROOT CAUSE CONFIRMED
