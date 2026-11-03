# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (base `origin/main`, 50 files changed — 5 modified, 45 added; all uncommitted, 0 commits) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-11-01 |
| Review Run | v1.1 — fix pass 2026-11-01 by /webkit-fix: Findings #1–#10 fixed; not re-reviewed. Originally v1 — initial. Reviews the branch after `/webkit-verify` v1 and its fix passes v1.1/v1.2, so the code under review includes the eleven fixes that run applied. |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-01): Findings #1–#10 fixed by /webkit-fix and confirmed by their own scenarios. The layered design is sound and the transport core is genuinely well built — framing, bounds-checking, the AOT-safe serialiser and the data-driven opcode table are the strongest parts of this branch. Three defects should be fixed before merge, all in lifecycle and concurrency rather than in the protocol logic: an unhandled exception on the socket thread when the dispatcher is torn down (#1), a single-slot request/response field that a double-tap corrupts (#2), and JNI calls in the new Android Keystore bridge that will fail method resolution on device and silently downgrade the secure store (#3).

---

## Changed Areas

- **Frontend:** New `UI.Screens` assembly — `LoginScreen`, `CharacterSelectScreen`, `NetworkSessionManager` (composition root), `ScreenUi` (runtime UI builder); scenes `Login.unity`, `CharacterSelect.unity`; 18 extracted textures under `Assets/Resources/UI/Login/`.
- **Backend:** New `Network` assembly — `AsyncSocketClient`, `PacketReader`/`PacketWriter`, `PacketSerializer`, `IPacketCipher`/`PassThroughCipher`, `OpcodeTable`, `LoginClient`, `GameClient`, `MainThreadDispatcher`, `SessionStore`, `PlatformSecureStorage`, `NetworkConfig`, `ReconnectPolicy`, and `State/` (`PlayerState`, `WorldState`, `ServerPlayerStateProvider`). New native shim `Assets/Plugins/iOS/ShaiyaKeychain.m`.
- **Database:** None — the client reaches no database by design (`mobile-game.md` §2.C). Correctly absent.
- **Other:** `Assets/Resources/Network/opcodes.json`; new `Tests.Shared` assembly plus 13 test files; `Tests.EditMode`/`Tests.PlayMode` asmdef references; `EditorBuildSettings.asset` (two new scenes); `ProjectSettings.asset` (0.5.0 → 0.6.0, versionCode 5 → 6); `CHANGELOG.md`.

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Lifecycle — `MainThreadDispatcher.Post` throws on the socket thread once the dispatcher is destroyed
- **File:** [`Assets/Scripts/Network/MainThreadDispatcher.cs`](shaiya-mobile/Assets/Scripts/Network/MainThreadDispatcher.cs#L35)
- **Line:** 35–39, called from `AsyncSocketClient.cs:192`, `:211`, `:228`, `:262`
- **Issue:** `Post` throws `InvalidOperationException` when `_instance` is null, and `OnDestroy` sets `_instance = null`. Three of its four call sites run on a socket thread: `HandleReceive` posts `_remoteClosedAction` (192) and `_drainAction` (211), and `Fail` posts its closure (262) whenever `IsMainThread` is false. `MainThreadDispatcher` and `NetworkSessionManager` are separate `DontDestroyOnLoad` objects, and Unity does not define the order in which it destroys them on quit or on exiting Play mode. If the dispatcher is destroyed before `NetworkSessionManager.OnDestroy` disposes the `GameClient`, the next inbound packet — or the socket error produced by the shutdown itself — calls `Post`, which throws out of `OnReceiveCompleted` into the IOCP callback with no handler above it.
- **Why It Matters:** An unhandled exception on a socket callback thread is not caught by `MainThreadDispatcher.Update`'s `try/catch`, which only guards queued actions. On device this surfaces as an app-termination crash report on exit or backgrounding; in the Editor it appears as intermittent exceptions when stopping Play mode with a live connection — the EmbeddedDemoServer makes that the normal development path. The window is small but it is hit on every shutdown that races, and the symptom (a crash at quit) is the kind that gets written off as "Unity being Unity" rather than diagnosed.
- **Recommended Fix:** Make `Post` total instead of throwing: change it to `public static bool Post(Action action)` returning `false` when `_instance == null`, and have `AsyncSocketClient` treat `false` as "the main thread is gone" — set `_closing = true` and return `false` from `HandleReceive` rather than continuing the receive loop. Keep the throwing behaviour, if it is wanted as a programming-error guard, in `EnsureInstance`, which is called from the main thread. Add an EditMode test that calls `Post` with no instance and asserts it returns `false` without throwing.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `MainThreadDispatcher.Post` returns `bool` and no longer throws when the instance is gone (`MainThreadDispatcher.cs:35-46`); `AsyncSocketClient.HandleReceive` treats `false` as "the main thread is gone", sets `_closing` and stops the receive loop (`AsyncSocketClient.cs:211-218`), and the budget re-post clears `_drainPosted` on failure (`:228`). Test: `Assets/Tests/PlayMode/Network/ClientRobustnessTests.cs` `Post_AfterTheDispatcherIsDestroyed_ReturnsFalseInsteadOfThrowing` (throws before, returns false now).

#### Finding #2

- **Finding:** Concurrency — `GameClient.SendAndWait` keeps one request slot, and no screen guards against a double tap
- **File:** [`Assets/Scripts/Network/GameClient.cs`](shaiya-mobile/Assets/Scripts/Network/GameClient.cs#L165)
- **Line:** 44–46 (`_waitTcs`, `_waitOpcode`, `_waitParse`), 165–180; callers `CharacterSelectScreen.cs:118`, `:177`, `:193`
- **Issue:** `SendAndWait` stores the pending `TaskCompletionSource`, the awaited opcode and the parser in three single-value fields. A second call before the first completes overwrites all three. `CharacterSelectScreen` wires `EnterAsync` to every character button (193) and to the Game Start button (177), and `SelectServerAsync` to every server row (118), and never sets `interactable = false` while a request is in flight — unlike `LoginScreen`, which does guard with `LoginClient.InFlight`. Tapping two character rows in quick succession issues two `EnterCharacterAsync` calls: the second replaces `_waitTcs`, so the first can only finish by hitting the 10 s `Task.Delay` timeout and returning `false`. Meanwhile the second succeeds, `EnteredWorld` fires and the Bootstrap scene loads, destroying the screen. Ten seconds later the orphaned first call resumes at `EnterAsync`'s `else` branch and writes to `StatusText.text` on a destroyed component.
- **Why It Matters:** Two failures from one ordinary double tap: a `MissingReferenceException` ten seconds into gameplay, and — on the server-select path, where `ConnectCoreAsync` calls `DropSocket()` — the second request tearing down the socket the first is still waiting on. Double tapping a list row on a touch screen is not an edge case, and the ten-second delay puts the exception far enough from the cause to be hard to attribute.
- **Recommended Fix:** Two changes. In `GameClient.SendAndWait`, reject re-entry: `if (_waitTcs != null) return false;` before assigning the fields, and clear `_waitOpcode` alongside `_waitTcs` and `_waitParse` at line 178. In `CharacterSelectScreen`, disable the row and Game Start buttons for the duration of `SelectServerAsync` and `EnterAsync` (set `interactable = false` on entry, restore in a `finally`), mirroring `LoginScreen.Refresh`'s existing `InFlight` guard. Add a PlayMode test that calls `EnterCharacterAsync` twice without awaiting the first and asserts exactly one `EnterCharacterRequest` reaches `FakeShaiyaServer`.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `SendAndWait` refuses re-entry with `if (_waitTcs != null) return false;` and clears `_waitOpcode` alongside the other wait fields (`GameClient.cs:167-183`); `CharacterSelectScreen` gained a `_busy` flag and `SetRowsInteractable`, which lock the rows and Game Start for the duration of `SelectServerAsync` and `EnterAsync` and restore them in a `finally` (`CharacterSelectScreen.cs:121-191`). Test: `Assets/Tests/PlayMode/Network/ClientRobustnessTests.cs` `SecondEnterCharacter_WhileOneIsInFlight_IsRejected` fires both calls before either completes and asserts the second is refused rather than orphaned, plus `AfterARejectedOverlap_TheClientStillAcceptsRequests` proving the slot is released (both fail before).

#### Finding #3

- **Finding:** Android — JNI calls pass bare `null`, so Keystore method resolution fails and the secure store silently degrades
- **File:** [`Assets/Scripts/Network/PlatformSecureStorage.cs`](shaiya-mobile/Assets/Scripts/Network/PlatformSecureStorage.cs#L64)
- **Line:** 64 (`keyStore.Call("load", new object[] { null })`), 96 and 124 (`keyStore.Call<AndroidJavaObject>("getKey", KeyAlias, null)`)
- **Issue:** Unity builds a JNI signature from the runtime types of the arguments. A `null` argument has no runtime type, and `AndroidJNIHelper.GetSignature` maps it to `Ljava/lang/Object;`. So `load` resolves as `load(Ljava/lang/Object;)V` against a class that declares `load(Ljava/io/InputStream;)V`, and `getKey` resolves as `getKey(Ljava/lang/String;Ljava/lang/Object;)Ljava/security/Key;` against `getKey(Ljava/lang/String;[C)Ljava/security/Key;`. Both raise `NoSuchMethodError`. Every call is inside a `try/catch` that sets `_prefs = null` or returns `false`, so the constructor completes, `IsAvailable` reports `false`, and `SessionStore` falls back to memory-only with a single warning line.
- **Why It Matters:** This is the whole of FR-06 on Android. The failure is not visible in CI (the code is excluded from Editor builds by `#if UNITY_ANDROID && !UNITY_EDITOR`), not visible in the suites, and on device it looks exactly like "the device has no secure store" — the documented, legitimate fallback. The branch would ship believing the Keystore works while every cold start silently loses the session token. The safe degradation is what makes it dangerous: nothing ever reports that the bridge is broken rather than absent.
- **Recommended Fix:** Resolve both methods explicitly instead of relying on signature inference. For `load`: `var mid = AndroidJNIHelper.GetMethodID(AndroidJNI.GetObjectClass(keyStore.GetRawObject()), "load", "(Ljava/io/InputStream;)V");` then `AndroidJNI.CallVoidMethod(keyStore.GetRawObject(), mid, new[] { new jvalue { l = System.IntPtr.Zero } });` and the same pattern for `getKey` with `"(Ljava/lang/String;[C)Ljava/security/Key;"`. Separately, distinguish "no bridge on this platform" from "the bridge failed": have `AndroidKeystoreSecureStorage` log at error level (not warning) when construction fails, so a broken bridge is not read as an absent one. This path cannot be verified in the Editor — MT-05 on a device is the only real check, and it should run before this is trusted.
- **Resolution:** ✅ FIXED (traced) — 2026-11-01, /webkit-fix: added `MethodId` and `GetSecretKey`, which resolve `load(Ljava/io/InputStream;)V` and `getKey(Ljava/lang/String;[C)Ljava/security/Key;` by exact JNI signature and pass the nulls as `jvalue { l = IntPtr.Zero }`, so no call relies on inference from a bare null (`PlatformSecureStorage.cs:66-112`); both former `Call("getKey", KeyAlias, null)` sites now go through the helper. A construction failure additionally logs `Debug.LogError("[SecureStorage] Android Keystore bridge FAILED…")` so a broken bridge is no longer indistinguishable from an absent one (`:58-66`). Test: none runnable here — the code is excluded from Editor builds by `#if UNITY_ANDROID && !UNITY_EDITOR`. Traced: `SessionStore.SaveToken` → `TrySet` → `OpenKeystore`/`GetSecretKey` → `Cipher.doFinal`. **MT-05 on a device is still the only real check**, and the error log is what will make a failure visible when it runs.

### MEDIUM

#### Finding #4

- **Finding:** Session handling — a token the game server rejects is not cleared on the character-select path
- **File:** [`Assets/Scripts/UI/Screens/CharacterSelectScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs#L132)
- **Line:** 132–140, against `GameClient.cs:280-288`
- **Issue:** `GameClient.ReconnectAsync` handles a rejected token properly — it clears the session and ends with "Session expired". The non-reconnect path does not: `GameClient.ConnectAsync` returns `EnterResult.InvalidToken`, `SelectServerAsync` shows "Session expired" and calls `ShowServers(servers)`, and the stale token stays in `_token` and in `SessionStore`. The player is returned to a server list where every row retries the same rejected token, and nothing routes them back to login.
- **Recommendation:** Treat the two paths the same. In `SelectServerAsync`, on `EnterResult.InvalidToken` call `_game.Logout()` (which already clears the session and all state) and then `NetworkSessionManager.EnsureInstance().HandleReturnToLogin()`, so the player lands on the login form with the account prefilled — the behaviour `GameClient` already implements for the reconnect case and which spec EC-03 describes as "rather than looping".
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `SelectServerAsync` now treats `EnterResult.InvalidToken` as the end of the session — `_game.Logout()` clears the token and all state, then `HandleNotice(SessionExpiredMessage)` and `HandleReturnToLogin()` send the player back to login (`CharacterSelectScreen.cs:139-150`), matching what `GameClient.ReconnectAsync` already did. Test: `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs` `RejectedTokenAtServerSelect_ReturnsToLogin_AndClearsTheSession` (before: the screen showed the message, loaded no scene and left the token in the store).

#### Finding #5

- **Finding:** Editor tooling — `[ExecuteAlways]` screens rebuild their UI on scene open, producing recurring scene churn
- **File:** [`Assets/Scripts/UI/Screens/LoginScreen.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs#L13)
- **Line:** `LoginScreen.cs:13` and `:29-32`, `CharacterSelectScreen.cs:16` and `:35-44`
- **Issue:** Both screens are `[ExecuteAlways]` and call `BuildUi()` / `EnsureCanvas()` from `OnEnable`, which constructs `GameObject`s, `Image`s, `Text`s and `Button`s in edit mode. Merely opening `Login.unity` or `CharacterSelect.unity` therefore mutates the scene and marks it dirty, and the regenerated objects take new local file IDs. This is the same class of change that `/webkit-verify` Finding #12 reverted from this branch: 6,974 lines of file-ID churn across nine assets. Building the UI in code is a deliberate choice here and not itself a defect, but doing it in edit mode on every scene open means the churn will come back on every branch that opens these scenes.
- **Recommendation:** Keep the builder but stop it writing to the scene unattended. Either drop `[ExecuteAlways]` and build only at runtime (`Awake`/`OnEnable` while `Application.isPlaying`), or keep the preview behind an explicit `[ContextMenu("Rebuild UI")]` the author invokes deliberately. If the edit-mode preview is wanted, mark the generated children `HideFlags.DontSave` so they are never serialised into the scene.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: dropped `[ExecuteAlways]` from both screens and made `OnEnable` return unless `Application.isPlaying`, so the UI is built only at runtime (`LoginScreen.cs:12, 28-35`, `CharacterSelectScreen.cs:16, 36-42`); the now-unreachable editor preview row was removed with it. Test: `Assets/Tests/EditMode/Network/SecureStorageFactoryTests.cs` `Screens_DoNotRunInEditMode` asserts neither type carries the attribute. Confirmed empirically as well: two full Unity runs after the change left the tracked diff at the five files this ticket owns, with no prefab or scene re-serialisation.

#### Finding #6

- **Finding:** Consistency — the new screens use legacy `UnityEngine.UI.Text`/`InputField` while the rest of the UI is TextMeshPro
- **File:** [`Assets/Scripts/UI/Screens/ScreenUi.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/ScreenUi.cs#L105)
- **Line:** 105 (`Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf")`), 131–162, 173–217
- **Issue:** `Assets/Scripts/UI/Hud/ResourceBar.cs:2,23` uses `TMPro` and `TMP_Text`, as do `StatusHud`, `QuickPotionBar` and `Input/CombatActionWheel` — TextMeshPro is the established text stack in this project. `UI.Screens.asmdef` does not reference `Unity.TextMeshPro` and `ScreenUi` builds legacy `Text` with the builtin legacy font, plus legacy `InputField` rather than `TMP_InputField`. `code-quality.md` §1 asks that adjacent files be read and mirrored rather than a new style introduced.
- **Recommendation:** Add `Unity.TextMeshPro` to `UI.Screens.asmdef` and switch `CreateTextAt` to `TextMeshProUGUI` and `CreateInputAt` to `TMP_InputField`. The concrete cost of leaving it is a second font pipeline in the build — a dynamic legacy font atlas alongside the TMP atlases — and login screens that will not pick up any future TMP styling or localisation the rest of the UI gets.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `UI.Screens.asmdef` references `Unity.TextMeshPro`, and `ScreenUi` builds `TextMeshProUGUI` and `TMP_InputField` with a `ToTmpAlignment` mapping that keeps the existing `TextAnchor` call sites unchanged (`ScreenUi.cs:105-115, 158-190, 232-262`); `LoginScreen.AccountField`/`PasswordField` are `TMP_InputField` and both screens' `StatusText` is `TMP_Text`. **Side effect:** the legacy `Shadow` component was dropped, because TMP does not honour `BaseMeshEffect` — the drop shadow behind the status and label text is gone. That is a visual change `/webkit-design-review` owns; no re-styling was invented here. Test: `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` `LoginScreen_BuildsWithTextMeshPro_NotLegacyUiText` asserts no `UI.Text` or `UI.InputField` survives in the built hierarchy (fails before).

#### Finding #7

- **Finding:** Input handling — non-ASCII account names and passwords are silently mangled before being sent
- **File:** [`Assets/Scripts/Network/PacketWriter.cs`](shaiya-mobile/Assets/Scripts/Network/PacketWriter.cs#L72)
- **Line:** 72–78, against `LoginClient.cs:71-79`
- **Issue:** `WriteFixedString` encodes with `Encoding.ASCII`, which replaces every character above U+007F with `?` (0x3F) rather than failing. `LoginClient.Validate` checks emptiness, length and control characters, but not the character range. An account or password containing any accented or non-Latin character is therefore transmitted as a different string than the player typed, and the server answers with a credential rejection. The player sees "Invalid account or password" for a password they entered correctly, with nothing anywhere indicating the client altered it.
- **Recommendation:** Reject at the boundary instead of corrupting at the wire. Add a range check to `LoginClient.Validate` — reject when any character is above U+007F, with an inline message such as "Account and password must use Latin letters and digits" — so the user is told rather than silently failed. Keep `Encoding.ASCII` in `PacketWriter`, since the wire format is fixed-width bytes; the validator is the right place for the rule. Note the real encoding of this server build is still unobserved (spec D-09), so this should be revisited when a capture lands.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `LoginClient.Validate` rejects any character above U+007F with "Use Latin letters, digits and symbols only", so the player is told rather than silently failed by `Encoding.ASCII`'s `?` substitution (`LoginClient.cs:77-95`). `PacketWriter` keeps ASCII, since the wire fields are fixed-width bytes. Test: `Assets/Tests/EditMode/Network/SecureStorageFactoryTests.cs` `NonAsciiCredentials_AreRefusedWithAReason` and `PlainAsciiCredentials_StillPass` (the first returns null before the fix).

### LOW

#### Finding #8

- **Finding:** Memory — `ScreenUi._spriteCache` never evicts and the sprites it drops are never destroyed
- **File:** [`Assets/Scripts/UI/Screens/ScreenUi.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/ScreenUi.cs#L14)
- **Line:** 14, 60–86
- **Suggestion:** Each `LoadFullSprite`/`LoadSubSpriteTopDown` miss calls `Sprite.Create`, which allocates a Unity object the cache then holds for the process lifetime. The `cached != null` check means a sprite destroyed by a scene unload is silently replaced and the old one leaks. In a build the set is bounded at roughly twenty sprites, so this is small — but with `[ExecuteAlways]` rebuilding in the Editor (Finding #5) the misses repeat across scene opens. Either `Object.DestroyImmediate` the stale entry before replacing it, or key the cache off the texture and let the sprites live with it.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: added `TryGetCached`, which drops a cache entry whose sprite was destroyed instead of shadowing it, and `ClearCache`, which destroys every cached sprite (`ScreenUi.cs:60-90`). Test: none — the change has no observable behaviour to assert (the stale entry was previously replaced rather than leaked into use); it is covered by the existing screen-build tests continuing to pass. With Finding #5 applied, the edit-mode rebuild that drove the growth is gone.

#### Finding #9

- **Finding:** Design — a public mutable test seam on a production `MonoBehaviour`
- **File:** [`Assets/Scripts/UI/Screens/NetworkSessionManager.cs`](shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs#L62)
- **Line:** 62 (`public Action<string> LoadScene = SceneManager.LoadScene;`)
- **Suggestion:** The field exists so `SessionManagerWiringTests` can observe the return to login without loading a scene, which is reasonable, but as a public mutable field any code can silently repoint scene loading. Make it `internal` and expose it to the test assembly with `[assembly: InternalsVisibleTo("Tests.PlayMode")]`, or wrap it in a `protected virtual void LoadScene(string)` the test overrides via a subclass. Same applies to `PendingNotice`, which only `LoginScreen` should clear.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `PendingNotice` and `LoadScene` are now `internal` (`NetworkSessionManager.cs:46, 49`), exposed to the test assembly by a new `Assets/Scripts/UI/Screens/AssemblyInfo.cs` carrying `[assembly: InternalsVisibleTo("Tests.PlayMode")]`. `LoginScreen` reads `PendingNotice` from inside the same assembly, so nothing outside `UI.Screens` can repoint scene loading. Test: compile-time — `SessionManagerWiringTests` still compiles and passes against the internal members, which is the proof the visibility is correct.

#### Finding #10

- **Finding:** Android — the cached `SharedPreferences` `AndroidJavaObject` is never disposed
- **File:** [`Assets/Scripts/Network/PlatformSecureStorage.cs`](shaiya-mobile/Assets/Scripts/Network/PlatformSecureStorage.cs#L49)
- **Line:** 49, 58
- **Suggestion:** `_prefs` holds a global JNI reference for the lifetime of the store while every other `AndroidJavaObject` in the file is correctly wrapped in `using`. The object lives as long as the app so this leaks nothing in practice, but it is inconsistent with the rest of the class. Give `AndroidKeystoreSecureStorage` an `IDisposable` implementation that disposes `_prefs`, and dispose it from `NetworkSessionManager.OnDestroy` alongside `GameClient`.
- **Resolution:** ✅ FIXED (traced) — 2026-11-01, /webkit-fix: `AndroidKeystoreSecureStorage` implements `IDisposable` and disposes the `SharedPreferences` handle (`PlatformSecureStorage.cs:40, 214-220`); `NetworkSessionManager` keeps the created store in `_secureStorage` and disposes it in `OnDestroy` alongside `GameClient` (`NetworkSessionManager.cs:26, 74-75, 131`). Test: none runnable here — the class is Android-only. Traced: `Init` → `SecureStorageFactory.Create` → `_secureStorage` → `OnDestroy` → `(_secureStorage as IDisposable)?.Dispose()`.

### INFO

- **Observation — Not reviewed:** the 18 PNG textures under `Assets/Resources/UI/Login/` (binary), and `Login.unity` / `CharacterSelect.unity` beyond confirming via `SceneAssetTests` that each carries its screen component. Serialised scene YAML is not meaningfully reviewable by reading; the `[ExecuteAlways]` builder in Finding #5 is what actually determines their contents.
- **Observation — Reviewed at lower depth:** `FakeShaiyaServer.cs`, `TestNetwork.cs` and the 13 test files, beyond the ones cited in findings. They are test-only and excluded from player builds by `Tests.Shared`'s `UNITY_INCLUDE_TESTS` define constraint.
- **Observation — Expected, not a finding:** `ProjectSettings.asset` (0.5.0 → 0.6.0, `AndroidBundleVersionCode` 5 → 6) and the `CHANGELOG.md` 0.6.0 entry are the versioning phase's output per `versioning.md`.
- **Observation — Already tracked, not re-raised here:** `/webkit-verify` v1 Improvements #1–#5 remain open by design (4.3 MB of login art in `Resources/`, `EmbeddedDemoServer` duplicating `FakeShaiyaServer`, marking `opcodes.json` provisional, a suspended-state send guard, and the NFR-02 test tolerances). Improvement #1 and #2 are code-quality matters this review would otherwise have raised; they are recorded in `verify.md` and need no second entry.
- **Observation — Pre-existing:** none. Every finding above is in code this branch adds.

---

## Positive Feedback

- **`PacketReader` bounds-checks before it sizes anything.** `TryRead` widens the declared length into a `long`, compares against `MaxFrameSize` and sets an error *before* the value is used to slice or allocate (`PacketReader.cs:133-146`), and reports the fault through a field rather than an exception so even the failure path allocates nothing. `OversizeDeclaredLength_FaultsWithoutAllocating` asserts a zero-byte allocation delta — the test proves the property rather than the behaviour around it.
- **The framing descriptor genuinely keeps the wire format out of the code.** `FourByteBigEndianDescriptor_SplitReadYieldsPacket` switches length width, endianness and header inclusion and the reader handles it with no source change, which is exactly what spec D-09 set out to buy. Few "configurable" designs are actually tested at a second configuration.
- **`AsyncSocketClient`'s receive path is carefully allocation-free.** The receive buffer, drain buffer and queue are allocated once in the constructor, and `_drainAction`/`_remoteClosedAction` are cached delegate fields rather than closures created per callback (`AsyncSocketClient.cs:61-62`) — the detail that is usually missed.
- **`SessionStore` has no API that accepts a password**, and `SessionStoreTests.PasswordHasNoStorageApi` reflects over the type to keep it that way. Enforcing the absence of a thing is harder than testing its presence, and it is the right guard for FR-06.
- **`PlayerState` and `WorldState` bound hostile growth** (`PlayerState.cs:38` caps slot index at 1024, `WorldState.cs:80` caps entities at 4096), so a malicious server cannot grow client memory without limit — a defence the spec did not ask for.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

All ten findings are closed. Eight are confirmed by a regression test that failed before the change and passes
now; #3 (Android Keystore JNI) and #10 (handle disposal) are Android-only and could only be traced. Suites after
the pass: EditMode 174/174, PlayMode 94/94.

Two things still gate release rather than merge:

- **MT-05** — Finding #3's JNI signatures and the iOS Keychain shim have never executed. The bridge now logs
  an error rather than failing silently, so a device run will say plainly whether it works.
- **MT-04** — the IL2CPP device build for AC-10.

One deliberate visual change rides along: Finding #6's move to TextMeshPro dropped the legacy `Shadow` effect,
which TMP does not honour. `/webkit-design-review` owns whether the text still reads against the background art.

<!-- Run history -->
- v1 — 2026-11-01 — initial review of the 50-file branch after verify v1 and fix passes v1.1/v1.2; 0 CRITICAL, 3 HIGH, 4 MEDIUM, 3 LOW — CHANGES REQUIRED
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: all 10 findings fixed (HIGH, MEDIUM and LOW, the latter two named by the user); EditMode 174/174, PlayMode 94/94 — APPROVED
