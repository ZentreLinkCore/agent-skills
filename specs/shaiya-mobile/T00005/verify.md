# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Branch | `T00005` (base `902516d`, 1 commit `8079acb`, 142 files committed + 19 uncommitted working-tree entries, all of them T00005's own) |
| Specification File | [spec.md](./spec.md) — version 1.2, status **In Review** |
| Verification Date | 2026-11-01 |
| Verification Run | v4 — full run, the merge gate. Supersedes the scoped v3/v3.1: AC-01–AC-29, AC-31 and AC-32 were last graded in v2.1 and are re-graded here against the current code, including the twice-changed `LoginClient.cs` guard |

**Implementation Scope**

- **Frontend:** `Assets/Scripts/UI/Screens/{LoginScreen,CharacterSelectScreen,NetworkSessionManager,ScreenUi,AssemblyInfo}.cs`, `UI.Screens.asmdef`, `Assets/Scenes/{Login,CharacterSelect}.unity`, `Assets/Resources/UI/Login/*.png` (18 files).
- **Backend:** `Assets/Scripts/Network/` — `AsyncSocketClient`, `MainThreadDispatcher`, `PacketReader`, `PacketWriter`, `PacketSerializer`, `IPacketCipher`, `OpcodeTable`, `NetworkConfig` (+ `BuildMode`), `SessionStore`, `PlatformSecureStorage`, `ReconnectPolicy`, `LoginClient`, `GameClient`, `State/{PlayerState,WorldState,ServerPlayerStateProvider}.cs`, `Network.asmdef`, `Assets/Plugins/iOS/ShaiyaKeychain.m`.
- **Database:** None — the client never connects to MSSQL (§8 Database). Verified: no migration, no connection string, no SQL anywhere under `Assets/Scripts/`.
- **Other:** `Assets/Resources/Network/opcodes.json`; `Assets/Tests/Shared/` + 15 test files under `Assets/Tests/{EditMode,PlayMode}/Network/`; `CHANGELOG.md`; `ProjectSettings/{EditorBuildSettings,ProjectSettings}.asset`. One deliberate non-T00005 entry: the TMP fallback asset upgrade awaiting its own commit ([investigation.md](./investigation.md) §9).

---

## 1. Verification Summary

### Overall Status

✅ PASS (1 AC pending manual check)

### Summary

The implementation matches spec v1.2. All nine functional requirements have enforcement at a cited `file:line`, all seven edge cases have real handling, every §13 security rule holds, and 36 of 37 acceptance criteria are met by tests reproduced in this run — **EditMode 184/184, PlayMode 99/99, 283 tests, 0 failures**. AC-10 remains the single UNVERIFIED criterion: its device half needs an IL2CPP build that this machine cannot produce. All four findings from earlier runs were re-tested from scratch rather than trusted, and all four hold. No new finding of any severity.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Every §4 Included component exists at its §8 path (all 15 `Network/` files checked individually). Nothing in Not Included was built: a negative grep for Item Mall purchase, combat/entity sync, chat, party, guild, trade, mail, gateway, registration and password reset returns nothing. |
| User Flow | PASS | Flow 1 steps 1–5 and all six failure paths; Flow 2's two steps plus unknown-opcode and oversize-frame paths; Flow 3's three steps and three failure paths; Flow 4's five steps and three failure paths. Each is covered by a PlayMode test (`LoginFlowTests`, `ReconnectTests`, `StateBridgeTests`, `HostModalTests`), all green. |
| Functional Requirements | PASS | FR-01 `AsyncSocketClient.cs:291` (dispose-once via `Interlocked.Exchange`) · FR-02 `PacketReader.cs:74` · FR-03 zero reflection/emit/LINQ under `Network/` (negative grep + `PacketSerializerTests` static scan) · FR-04 `IPacketCipher.cs:37` · FR-05 all three rejection messages in `LoginClient`/`GameClient` · FR-06 `SessionStore` has no password API · FR-07 `ReconnectPolicy.cs:13-14` · FR-08 `ServerPlayerStateProvider.cs:29` · FR-09 `NetworkConfig.cs:132`. |
| Non-functional Requirements | PASS | NFR-01 (no plaintext credential path; bounds-checked lengths) · NFR-02 (`Int32BitsToSingle` at `PacketSerializer.cs:138`; 0.5 ms drain budget at `AsyncSocketClient.cs:26`, both proven by `ReceiveAllocationTests` at zero tolerance and `DrainBudgetTests`) · NFR-03 (`FramingDescriptor`, 65,535 cap) · NFR-04 (opcodes in one JSON, cipher behind one interface, host/ports in `NetworkConfig`) · NFR-05 (`GameClient.cs:224`). |
| Technical Design | PASS | All 15 §8 `Network/` components, both scenes, both screens and `FakeShaiyaServer` exist at their specified paths. The Reused row holds: `Assets/Scripts/UI/State/IPlayerStateProvider.cs` is implemented, not copied. Both new scenes are registered in `EditorBuildSettings`. |
| Acceptance Criteria | PASS | **36/37 met.** Only AC-10 is UNVERIFIED — its IL2CPP device half (§6 MT-04); its static half is proven. Manual device checks remain for AC-18/AC-19 (MT-05) and AC-33/AC-36/AC-37 (MT-06, MT-07), but each of those has passing automated coverage per §12. |
| Edge Cases | PASS | EC-01 `PacketReader.cs:8` + `IPacketCipher.cs:39` · EC-02 `LoginClient.cs:140` + `CharacterSelectScreen.cs:22,185` · EC-03 `GameClient.cs:22,273` + `LoginScreen.cs:184` · EC-04 `GameClient.cs:19,92` + `AsyncSocketClient.cs:85` · EC-05 `GameClient.cs:277,282` · EC-06 `NetworkConfig.cs:112` → `LoginScreen.cs:265` · EC-07 `NetworkConfig.cs:102` → `NetworkSessionManager.cs:101`. |
| Security Requirements | PASS | Every §13 rule re-checked this run; see §4. |

---

## 3. Findings

**No new finding of any severity.** All four findings below were closed in earlier runs; this full run re-tested each
from scratch rather than trusting its `✅ FIXED` line, and all four hold:

| Finding | Re-test in run v4 | Result |
| --- | --- | --- |
| #1 — `UI.Screens` did not compile | Both suites built and ran (283 tests); `Tests.EditMode` and `Tests.PlayMode` both reference `UI.Screens`, so neither could run if it were broken | Holds |
| #2 — unspecified host override | `grep -rn 'Config\.Host\s*=\s*"[0-9]' Assets/Scripts/` → nothing; `CompositionRoot_AssignsNoHardcodedHostAddress` green; the feature is authorised by spec v1.2 §4/§8/FR-09 | Holds |
| #3 — prefab `fileID` churn | `git status --short -- Assets/Prefabs Assets/Scenes/Bootstrap.unity` → empty, after ten Unity runs across this session | Holds |
| #4 — widening not compiled out | `NetworkConfig.cs:132` carries `#if DEVELOPMENT_BUILD || UNITY_EDITOR`; neither `Debug.isDebugBuild` nor `Application.isEditor` appears in `BuildMode`; `BuildMode_IsCompiledOut_NotDecidedAtRuntime` green | Holds |


### BLOCKER

#### Finding #1

- **Category:** BLOCKER
- **Location:** `shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs:72, 193, 194, 217, 219, 222`
- **Specification Reference:** §6 FR-05 Login and character select flow; §10 Acceptance Criteria — AC-13, AC-14, AC-15, AC-16, AC-17, AC-30, AC-31
- **Problem:** `LoginScreen` reads a field named `_sessionManager` in six statements (nine references). No such field, property or local is declared anywhere in the class, the file, or the project — the class is `public sealed class LoginScreen : MonoBehaviour` at line 15, not `partial`, and `grep -rn "_sessionManager" Assets/Scripts/` returns only these six use sites and no declaration. The `UI.Screens` assembly therefore fails to compile, and with it the login screen, the character-select screen, the composition root, and every PlayMode test.
- **Expected Behavior:** FR-05 requires `LoginScreen` to bind the login form to `LoginClient` and `CharacterSelectScreen` to bind the server and character lists to `GameClient`; AC-13 to AC-17 each require that flow to run against the fake server.
- **Actual Behavior:** Compiled this run with the project's own Roslyn invocation — `dotnet csc.dll @Library/Bee/artifacts/1900b0aE.dag/UI.Screens.rsp` (481 lines, the exact reference set Unity uses) — producing nine errors:
  `LoginScreen.cs(72,30): error CS0103: The name '_sessionManager' does not exist in the current context`, repeated at `(72,56)`, `(193,34)`, `(193,60)`, `(194,31)`, `(194,57)`, `(217,25)`, `(219,25)`, `(222,29)`.
  `Library/ScriptAssemblies/UI.Screens.dll` is stale: built `2026-11-01 15:51:10`, while `LoginScreen.cs` was last written `2026-11-01 16:11:59`. The same Roslyn invocation on `Network.rsp`, `Tests.Shared.rsp` and `Tests.EditMode.rsp` produces **zero** errors, so the defect is confined to this one file. `Tests.PlayMode.rsp:445` carries `-r:".../UI.Screens.ref.dll"`, so the whole PlayMode suite fails to build as a consequence.
- **Impact:** The feature does not run at all. A player build cannot be produced; the Login and CharacterSelect scenes have no working component; AC-13 to AC-17, AC-30 and AC-31 cannot pass; and the 94-test PlayMode suite that proves AC-01 to AC-03 and AC-21 to AC-28 cannot be compiled, let alone run. Every manual scenario (MT-01 to MT-05) is blocked behind it.
- **Required Action:** In `Assets/Scripts/UI/Screens/LoginScreen.cs`, declare the field the six sites expect and populate it. Add `private NetworkSessionManager? _sessionManager;` beside `_client` and `_session` (line 17-19), and assign it in `Start()` where the manager is already resolved — `var mgr = NetworkSessionManager.EnsureInstance(); _sessionManager = mgr;` at line 40 — and in `Initialize(...)` if that path must also reach it. Note that `BuildUi()` runs from `OnEnable()` (line 29-33), which fires **before** `Start()`, so line 72's read happens while the field is still null; the existing `_sessionManager != null ? … : "Shaiya Core"` ternaries already handle that, but the server badge will then show the fallback text rather than the host. Either resolve the manager inside `BuildUi()` instead, or re-run the badge update from `Start()`. Then recompile and re-run both suites.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: declared `_sessionManager` and `_serverBadgeText`, resolved the manager in `Start()` after `Initialize` and restated the badge through a new `RefreshServerBadge(host)` (`LoginScreen.cs:17-30, 40-46, 174-181`). The manager is deliberately **not** resolved in `BuildUi()`: `OnEnable` fires on `AddComponent`, so doing so would stand up a real `NetworkSessionManager` inside every PlayMode test that builds this screen with its own client. Test: the compile itself is the scenario — `dotnet csc.dll @Library/Bee/artifacts/1900b0aE.dag/UI.Screens.rsp` went from 9 × `error CS0103` to 0 errors, and `Tests.PlayMode` builds again. Full suites, previously impossible to run: EditMode **175/175**, PlayMode **95/95**, both 0 failed.

### REQUIRED FIX

#### Finding #2

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs:79-89`; `shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs:75-79, 174-238`
- **Specification Reference:** §14 Implementation Notes — Config / environment; §15 D-04; §7 NFR-04; §8 Frontend (Login scene responsibility); §4 Not Included
- **Problem:** An unspecified server-host configuration feature was added. `NetworkSessionManager.Init()` overwrites `Config.Host` from `PlayerPrefs.GetString("Shaiya_ServerHost")` and, failing that, hardcodes `Config.Host = "192.168.1.20"` on any mobile platform whose config host is loopback. `LoginScreen` adds a gear button and a "SERVER CONNECTION" modal that writes that preference and mutates `Config.Host` and `Config.LoginPort` at runtime.
- **Expected:** §14 Config/environment: "`NetworkConfig` holds host, ports and the framing descriptor, defaulting to `127.0.0.1`, login `30800`, game `30810`". D-04 puts the endpoint in configuration "so that discovery stays out of the source". NFR-04 requires protocol details isolated so a wire change touches one layer. §8 Frontend gives the Login scene exactly "Account and password entry, connection status" — no host editor. No FR, AC or plan task describes a player-editable host.
- **Actual:** `NetworkSessionManager.cs:88` — `Config.Host = "192.168.1.20";` — a private LAN address compiled into the composition root, applied to **every** mobile build that ships with the default config. Two consequences follow. First, the endpoint now lives in code again, which is the exact state D-04 was written to prevent. Second, because `Cipher` is `PassThroughCipher` (`NetworkSessionManager.cs:92`) and `192.168.1.20` is not loopback, `LoginClient.cs:105-106` refuses before the socket opens and the player sees "Secure connection unavailable" — so on a real device login can never succeed, and the message names no cause. The modal at `LoginScreen.cs:212-235` lets the player type any host and reach the same dead end.
- **Required Action:** Remove the hardcoded fallback at `NetworkSessionManager.cs:85-89` and let `Assets/Resources/Network/NetworkConfig` carry the host, per D-04. If a device-time host override is genuinely wanted, it is a requirement change and belongs in the spec first (`/webkit-specify`) — it is not an implementation detail, because §13 Transport Confidentiality and D-10 both reason about which host the client may reach. Either delete the `PlayerPrefs` path and `LoginScreen.ShowServerConfigModal` (lines 174-238) together with the gear button (lines 75-79), or stop and specify them. If they are kept in any form, the "Secure connection unavailable" path must explain that no cipher is configured, so the dead end is legible.
- **Resolution:** ✅ FIXED — **re-tested and closed by verify run v3, 2026-11-01.** The finding had two halves. The code half was applied on 2026-11-01 (`Config.Host = "192.168.1.20"` removed; default back in the `NetworkConfig` asset per D-04 and §14), re-confirmed this run: `grep -rn 'Config\.Host\s*=\s*"[0-9]' Assets/Scripts/` returns nothing, and `NetworkConfigTests.CompositionRoot_AssignsNoHardcodedHostAddress` passes (EditMode 183/183). The spec half closed on 2026-11-01 when `/webkit-specify` raised the spec to **v1.2**, adding FR-09, Flow 4, AC-33–AC-37, EC-06, EC-07 and D-14/D-15, so the `Shaiya_ServerHost` override and the Login-screen host modal are now authorised by §4 and §8 Frontend rather than unspecified. The deviation this finding named no longer exists. Note that the mechanism §13 requires for the build gating is a **separate, still-open** issue — Finding #4.
#### Finding #3

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Prefabs/UI/Cards/{CharacterSheetCard,ItemMallCard}.prefab`, `Assets/Prefabs/UI/{CombatActionWheel,HUDCanvas,VirtualJoystick}.prefab`, `Assets/Prefabs/UI/Hud/{QuickPotionBar,SideUtilityBar,StatusHud}.prefab`, `Assets/Scenes/Bootstrap.unity`, `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset`
- **Specification Reference:** §8 Technical Design — Frontend, `StatusHud` row ("Reused — unchanged by this ticket"); §14 Implementation Notes — Do not change (`Assets/Scripts/UI/Cards/**` and `Hud/**`, T00003)
- **Problem:** Finding #12 of run v1 has regressed. The same `fileID` re-serialisation churn that fix pass v1.2 reverted on 2026-11-01 is back in the working tree, uncommitted.
- **Expected:** §8 marks the HUD and card assets as reused and unchanged by this ticket; §14 lists T00003's card and HUD layer under Do not change. T00005's deliverable is the network layer plus two new screens, and nothing else.
- **Actual:** `git diff --stat` over those paths: 10 files, **4,094 insertions, 4,078 deletions**. The content is pure identity churn, not design work — e.g. `Assets/Prefabs/UI/Hud/StatusHud.prefab` lines 144-151 replace `m_Children: {fileID: 103267748644687175, 7257391569496306310, 6020877404010775329}` with three freshly generated ids, and lines 166-170 re-point `fillImage`/`valueLabel` to new ids for the same objects. The cause is outside T00005: `Assets/Editor/{CardUIPrefabBuilder,HudStyleBuilder,ScaffoldBuilder}.cs` regenerate these prefabs with new ids whenever they are run, and none of those files is changed by this branch.
- **Required Action:** Revert the ten paths to `origin/main` as fix pass v1.2 did — `git checkout origin/main -- Assets/Prefabs/UI Assets/Scenes/Bootstrap.unity "Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset"` — after confirming with the owner that no intentional prefab change is among them. Because this is the second recurrence, also stop re-running the `Assets/Editor` prefab builders while on this branch; they are T00003's tooling, not T00005's.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix, on the owner's approval: `git checkout origin/main --` on the eight prefabs and `Bootstrap.unity`, removing 4,094/4,078 lines of `fileID` churn. Test: none possible — reverting generated assets has no code path; the check is `git status --short`, which now reports only T00005's own files. Confirmed repeatedly: **four** consecutive full suite runs (EditMode 175/175, PlayMode 95/95 ×3) left `Assets/Prefabs/UI/**` and `Bootstrap.unity` untouched.
  **One of the ten paths is deliberately excluded and is modified on purpose.** `Assets/TextMesh Pro/.../LiberationSans SDF - Fallback.asset` was reverted with the rest, then intentionally restored to its upgraded form by `/webkit-fix T00005 --investigation`. [investigation.md](./investigation.md) §3 proves this file is a *different mechanism*: it sits at `serializedVersion: 6` while Unity 6000.6.7f1 writes `8`, so reverting it is a symptom fix that returns on the next Editor session — reproduced. Its upgrade is idempotent (two PlayMode runs, identical md5) and is now staged in the working tree awaiting one commit. Do **not** revert it again.

#### Finding #4

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Scripts/Network/NetworkConfig.cs` — `BuildMode.IsDevelopment`; its three call sites `LoginClient.cs:108`, `NetworkSessionManager.cs:98,101`, `LoginScreen.cs:94`
- **Specification Reference:** §13 Security Considerations — Transport Confidentiality, "Build-dependent scope of the guard (D-14)"
- **Problem:** §13 states that the development-only widening of the D-10 credential guard "is **compiled out of the shipped binary** rather than being a runtime flag someone can set." It is not compiled out. `BuildMode.IsDevelopment` is `Debug.isDebugBuild || Application.isEditor` — two runtime property reads. Every branch the spec says should be absent from a release build is therefore present in it: the private-range acceptance inside `IsPermittedUnderNonConfidentialCipher`, the `PlayerPrefs` read in `NetworkSessionManager.Init()`, and the gear-button block in `LoginScreen.BuildUi()`.
- **Expected Behavior:** The widening and the host editor are removed at compile time, so a release binary does not contain the code paths at all. `grep -rn "DEVELOPMENT_BUILD" Assets/Scripts/` should find the conditional that does it.
- **Actual Behavior:** `grep -rn "DEVELOPMENT_BUILD" Assets/Scripts/` returns **nothing**. `NetworkConfig.cs` defines `public static bool IsDevelopment => Debug.isDebugBuild || Application.isEditor;` with no preprocessor guard, and all three call sites branch on it at runtime.
- **Impact:** Release **behaviour** is correct — `Debug.isDebugBuild` is false in a release build, so the guard permits loopback only and no gear button is drawn. Nothing is exploitable through normal use, which is why this is a REQUIRED FIX and not a BLOCKER. What is lost is the defence §13 deliberately specified: in a tampered or patched binary, or under any future code path that sets the predicate differently, a single runtime boolean stands between a cleartext password and a private-LAN address. Compile-time removal makes that structurally impossible instead of conditionally false.
- **Required Action:** In `Assets/Scripts/Network/NetworkConfig.cs`, replace the body of `BuildMode` with a preprocessor conditional so the value is a compile-time constant:
  ```csharp
  public static class BuildMode
  {
  #if DEVELOPMENT_BUILD || UNITY_EDITOR
      public static bool IsDevelopment => true;
  #else
      public static bool IsDevelopment => false;
  #endif
  }
  ```
  `DEVELOPMENT_BUILD` is Unity's own symbol for a development player and `UNITY_EDITOR` for the Editor, which is exactly the pair D-14 names. No call site changes: with a constant, the IL2CPP build strips the dead branches. Re-run both suites — `HostOverrideTests` is unaffected because it passes the build mode as a parameter rather than reading the predicate.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `BuildMode.IsDevelopment` now selects its value with `#if DEVELOPMENT_BUILD || UNITY_EDITOR` and no longer reads `Debug.isDebugBuild` or `Application.isEditor` (`NetworkConfig.cs:138-145`). Applied exactly as the Required Action specified; no call site changed, and `using UnityEngine;` is still needed for `ScriptableObject`/`CreateAssetMenu`/`Tooltip`, so no import cleanup. Test: `Assets/Tests/EditMode/Network/HostOverrideTests.cs:84-114` `BuildMode_IsCompiledOut_NotDecidedAtRuntime` — asserts the compile-time guard is present and that neither runtime read remains. **Failed before the fix** (`Expected: String containing "#if DEVELOPMENT_BUILD || UNITY_EDITOR" / But was: "…Debug.isDebugBuild || Application.isEditor…"`), passes now. Suites after: EditMode **184/184**, PlayMode **99/99**, both 0 failed.

### IMPROVEMENT

#### Improvement #1

- **Area:** Build size — `shaiya-mobile/Assets/Resources/UI/Login/`
- **Current Situation:** 18 PNGs totalling 4.3 MB sit under `Assets/Resources/`, led by `TA_2D_LoginBG.png` (2.6 MB) and `TA_2D_character_selectBG.png` (1.1 MB). Everything under `Resources/` is packed into every build and can never be stripped, even though these textures are used by two screens shown once per session.
- **Suggestion:** Move them to Addressables (already a project dependency) or `StreamingAssets`, and load them through the existing `ScreenUi` sprite seam, which already has a single lookup point.
- **Reason:** `mobile-game.md` §2 routes bundled content through `StreamingAssets` or Addressables, and 4.3 MB of unstrippable login art is a meaningful share of a mobile download for two screens.
- **Resolution:** ❌ NOT FIXED — deferred on the user's explicit decision, 2026-11-01: moving 4.3 MB of art rewrites the sprite-loading path for both new screens, and the screens' rendering could not be proven this session (the Unity Editor held the project lock when the decision was taken). Carries to a later pass.

#### Improvement #2

- **Area:** Test doubles — `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs:183-346`
- **Current Situation:** `EmbeddedDemoServer`, now a ~165-line scripted loopback responder, lives inside a production source file behind `#if UNITY_EDITOR`. It duplicates `Assets/Tests/Shared/FakeShaiyaServer.cs`, and this run's uncommitted edit grew it further: it now carries a hardcoded credential table (`admin1`…`normal5`, `acct`/`pw`) at lines 185-198 and its own `ValidateCredentials` at lines 316-323.
- **Suggestion:** Delete it and have the Editor path start `FakeShaiyaServer` from `Tests.Shared`, or move it to an Editor-only assembly that references that type.
- **Reason:** Two independent fake servers drift apart, and the drift has now widened — the embedded one authenticates, the shared one does not. D-06 makes `FakeShaiyaServer` the first-class deliverable for exactly this role.
- **Resolution:** ❌ NOT FIXED — not applicable as written. `Assets/Tests/Shared/Tests.Shared.asmdef` declares `"defineConstraints": ["UNITY_INCLUDE_TESTS"]`, so `FakeShaiyaServer` does not exist in a player build; a reference to it from `UI.Screens` would break every non-test build. The second route (an Editor-only assembly) cannot be invoked from runtime code, which is where `NetworkSessionManager` needs it. Moving `EmbeddedDemoServer` to its own file would shrink the composition root but not address the stated reason (two fake servers drifting), so it is not an equivalent change and was not substituted.

#### Improvement #3

- **Area:** Provisional wire data — `shaiya-mobile/Assets/Resources/Network/opcodes.json`
- **Current Situation:** The file ships 13 concrete opcode values (513, 514, 769, …) with nothing marking them as placeholders. D-01 forbids inventing wire values and D-09 moves them to data precisely so the real capture is a config edit; the file itself does not say which it is.
- **Suggestion:** Add a sibling field the loader ignores — for example `"_note": "Provisional values (spec D-09). Replace from a live capture; no recompile needed."` — mirroring the caveat already in `NetworkConfig.cs:223-226`.
- **Reason:** The next reader cannot tell a captured value from a placeholder, which is the failure mode D-01 exists to prevent.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `opcodes.json` gains `_note` (values are PROVISIONAL per D-01/D-09, replaceable from a capture with no recompile) and an empty `_confirmed` list for values a capture later confirms. `JsonUtility` ignores both. Test: `OpcodeTableTests.ShippedAsset_ContainsEveryRequiredName` still loads and resolves all 13 names (EditMode 175/175), proving the added keys do not break parsing.

#### Improvement #4

- **Area:** Suspended-state send guard — `shaiya-mobile/Assets/Scripts/Network/GameClient.cs:165-184`, `:190`
- **Current Situation:** FR-07 says the client "marks the session suspended and stops sending", and AC-21 asserts no send is attempted. `Suspend()` sets the state, but `SendAndWait` has no check against it, and `OnPacket` line 190 still holds an empty `if (State == ConnectionState.Suspended) { }` block. The rule holds because nothing calls a send during the suspended window, not because the code prevents it.
- **Suggestion:** Return `false` early from `SendAndWait` when `State == ConnectionState.Suspended`, and delete the empty `if`.
- **Reason:** A future caller — a heartbeat, a queued action retry — would break AC-21 silently.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `SendAndWait` returns `false` when `State == ConnectionState.Suspended` (`GameClient.cs:169-172`), and the empty `if (State == ConnectionState.Suspended) { }` in `OnPacket` is replaced by a comment stating that inbound packets are still applied while suspended — only sending stops (`:189-190`). Test: `ClientRobustnessTests.cs:79-116` `SuspendedSendGuardTests.SuspendedSession_RefusesToSend_AndResumesAfterwards` — asserts `Server.ReceivedBytes` is unchanged across a send attempted while suspended, that the refusal does not change state, and that sending works again after `Resume()`. PlayMode 95/95 (up from 94 — this is the added test).

#### Improvement #5

- **Area:** Assertion strength in the NFR-02 tests
- **Current Situation:** `ReceiveAllocationTests.cs` accepts a tolerance against a 0 B target and `SocketClientTests.cs` asserts a second-scale bound against a 1 ms target. Both carry comments explaining the relaxation.
- **Suggestion:** Tighten both now that Findings #5 and #6 of run v1 are fixed: assert zero allocating callbacks, and measure drain-frame duration directly rather than connect-window frame time.
- **Reason:** Both tolerances were wide enough to let two genuine NFR-02 defects through in run v1.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix, **two of its three parts were already closed by an earlier fix pass and this report described them stalely.** `ReceiveAllocationTests.cs:62-75` already asserts `AreEqual(0, nonZero)` with no tolerance, over both `ResourceUpdate` and `EntityUpdate`; `DrainBudgetTests.cs:53-78` already times the drain frames themselves against the 0.5 ms budget, which is the "measure drain-frame duration directly" half. Only the connect-window assertion was still loose: `SocketClientTests.cs:30-38` tightened from `worstFrame < 1.0f` s to `< 0.25f` s with a message, and a comment recording that AC-01's 1 ms budget is proven by `DrainBudgetTests`, not by this test — a hard 1 ms here would measure editor frame time, not the client. PlayMode 95/95 with the tighter bound.

#### Improvement #6

- **Area:** String allocation on the receive path — `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs:140-148`
- **Current Situation:** `PacketSpanReader.ReadFixedString` calls `_data.Slice(...).ToArray()` and then `Encoding.ASCII.GetString`, so it allocates twice per string field. Only `LoginResponsePacket` and `CharacterListResponsePacket` use it, and both are one-shot handshake packets, so AC-28's 1,000-packet steady-state measurement is unaffected and NFR-02 is not violated.
- **Suggestion:** Use the `Encoding.ASCII.GetString(ReadOnlySpan<byte>)` overload, which removes the intermediate array.
- **Reason:** One-line change that removes half the allocation and keeps the no-allocation discipline uniform across the reader, so a later steady-state packet carrying a string does not quietly regress NFR-02.
- **Resolution:** ✅ FIXED — 2026-11-01, /webkit-fix: `PacketSpanReader.ReadFixedString` now calls `Encoding.ASCII.GetString(ReadOnlySpan<byte>)` directly instead of `_data.Slice(...).ToArray()` first, removing one allocation per string field (`PacketSerializer.cs:140-149`). Test: the existing round-trip coverage is the scenario — `PacketSerializerTests` round-trips every registered type including the fixed-width string fields of `LoginRequest`, `LoginResponse`, `GameAuthRequest` and `CharacterListResponse` (EditMode 175/175), so a decoding regression would fail there.

#### Improvement #7

- **Area:** Test reliability — `shaiya-mobile/Assets/Tests/PlayMode/Network/DrainBudgetTests.cs:77`
- **Current Situation:** `LargeBurst_IsSpreadAcrossFrames_AndNoFrameExceedsTheBudget` asserts `worstMs < 2.0` against a 0.5 ms drain budget. In this verification it **failed at 2.4882 ms**, then passed when re-run in isolation. The drain path (`AsyncSocketClient`, `PacketReader`) is byte-identical across all five runs today — four green, one red — so this is the assertion reacting to machine load, not a regression. The run that failed was competing with repeated Unity batch invocations and a graph rebuild.
- **Suggestion:** Make the measurement load-insensitive rather than widening the bound again: assert the *distribution* (for example, that no single frame drains more than a fixed share of the burst, which `busiest` already measures) and keep the wall-clock assertion as a loose sanity ceiling, or run the timing assertion only when a quiescence check passes.
- **Reason:** A release-gating criterion that goes red once in five runs on unchanged code trains people to re-run until green, which is how a real NFR-02 regression would eventually be waved through. This is the same tolerance family as Improvement #5, failing from the opposite direction.
- **Resolution:** Open

#### Improvement #8

- **Area:** Coverage of AC-33 — `shaiya-mobile/Assets/Tests/PlayMode/Network/HostModalTests.cs`
- **Current Situation:** AC-33 requires four things after a save; the test asserts three (the stored value, the active host, the ports untouched, plus modal closure). The fourth — "the badge reads `Server: 192.168.1.20`" — is not asserted by any test. It is correct by inspection (`LoginScreen.cs:287` calls `RefreshServerBadge(Config.Host)`, which writes `_serverBadgeText` captured at `:88`), but nothing would catch it breaking.
- **Suggestion:** Assert `screen`'s badge label contains the new host in `SavingAHost_PersistsIt_AndLeavesBothPortsAlone`; the field is already reachable through the existing internal seam.
- **Reason:** The badge is the only feedback the user gets that the override took effect, and it is the clause most likely to be silently lost in a UI refactor.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Capture the live wire format from `ps_login.exe` / `sdev.dll` and replace the provisional framing widths, opcode values and pass-through cipher.
- **Reason Not Included:** D-09 and D-10 deliberately moved all three out of code, so supplying them is a data and configuration task (`opcodes.json`, `NetworkConfig.Framing`, one `IPacketCipher` implementation), not a change to this ticket's deliverable. Plan §9 already assigns it to the user.
- **Future Consideration:** Before TASK-25 and before any non-loopback host; the D-10 guard blocks the unsafe path until then. Finding #2 makes this materially more urgent, because the uncommitted host override points the mobile build at a non-loopback address where that guard now fires on every login.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS |
| Authorization | PASS |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | PASS |
| Transport Confidentiality (§13) | PASS |

**Issues:** No security issues found. Each §13 rule was re-checked against source in this run, not carried forward:

- **Password** — `SessionStore` exposes no API for it; a grep for a password reaching `Debug.Log`, `PlayerPrefs` or any writer returns only parameter passing and validation calls. The only `PlayerPrefs` key written anywhere is the non-secret `Shaiya_ServerHost` (`LoginScreen.cs:274,280`).
- **Transport confidentiality** — credentials are refused under a non-confidential cipher unless the host is permitted (`LoginClient.cs:108`). Loopback always; RFC 1918 only in a development build, and that widening is now **compiled out** of a release binary (`NetworkConfig.cs:132`, Finding #4). A public address is refused in both build modes, including the 172.15 / 172.32 addresses either side of `172.16/12`.
- **Untrusted input** — the declared frame length is bounds-checked *before* it sizes or slices anything (`PacketReader.cs:70-87`: read `declared` → compute `total` → compare against `_maxFrameSize` → only then `new ArraySegment`). Order verified by reading, not assumed.
- **Mass assignment** — every reader populates only its declared fields; list lengths are capped at `MaxListEntries` 64 (`PacketSerializer.cs:238,270`), inventory slots at 1024 (`PlayerState.cs:38`), entities at 4096 (`WorldState.cs:15`).
- **Dispatch** — only registered opcodes reach a handler; an unknown one is skipped and logged once (`GameClient.cs:224`).
- **No fabricated session in a player build** — `EDITOR-SESSION-TOKEN` and the demo server sit inside `#if UNITY_EDITOR` (`NetworkSessionManager.cs:175-359`), confirmed by locating the guard boundaries rather than trusting the name.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — the client issues no database query (§8 Database), re-confirmed by a negative search for any SQL or connection string under `Assets/Scripts/` |
| API Performance | PASS |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** None open against the implementation. NFR-02's two targets were re-measured in this run: `ReceiveAllocationTests` (zero tolerance, both packet shapes) and `DrainBudgetTests` both passed. Improvement #7 (that drain assertion's sensitivity to machine load) and Improvement #1 (4.3 MB of login art under `Resources/`) remain open as optional work.

---

## 6. Testing Review

### Existing Tests

- **Status:** **Passing — reproduced in this run, not carried from any earlier report.** `Unity.exe -runTests -batchmode -nographics -projectPath shaiya-mobile -testPlatform EditMode` → **184/184 passed, 0 failed**. `-testPlatform PlayMode` → **99/99 passed, 0 failed**. 283 tests, zero failures.
- **Implemented:** YES — 15 test files under `Assets/Tests/{EditMode,PlayMode}/Network/` plus `FakeShaiyaServer` and `TestNetwork` in `Tests.Shared`.
- **Coverage:** Every FR has at least one test, and the adversarial cases are real rather than nominal: framing is driven by split reads, two-in-one-read, zero-length bodies, a byte-at-a-time drip and an oversize frame with an allocation-delta assertion, plus a second framing descriptor (4-byte big-endian) proving AC-29's no-code-change claim; AC-09's registry guard (`PacketSerializerTests.cs:127-138`) fails the suite if a registered type gains no round-trip case; AC-26 is enforced by a filesystem scan; the D-10 guard is tested in both build modes and on both sides of the `172.16/12` boundary. The one structural limit is build mode: the Editor is always a development build, so AC-37's release branches in `NetworkSessionManager.Init()` and `LoginScreen.BuildUi()` cannot execute here and are proven by the pure `ResolveHost` plus inspection — MT-07 is what closes them.

### Manual Verification

> **Still outstanding after closure.** T00005 closed on 2026-11-01 with TASK-24 and TASK-25 **retired, not completed** — neither was ever attempted (no iOS build module, no elevated shell). Every "Not run" row below therefore remains outstanding, and **this table is where they are tracked**. AC-10 stays UNVERIFIED until MT-04 runs.

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| Full EditMode suite | All pass | 184/184 passed, 0 failed | PASS |
| Full PlayMode suite | All pass | 99/99 passed, 0 failed | PASS |
| AC-10 / MT-04: iOS IL2CPP device build, log in and play briefly | Serialisation works; no AOT or JIT exception | Static half proven and re-checked: no `System.Reflection`, `Activator.`, `Reflection.Emit` or LINQ anywhere under `Assets/Scripts/Network/`, enforced by `PacketSerializerTests.SerialisationPath_ReferencesNoReflectionEmitOrLinq`. The device half has never been built — `task.md` records that only WebGL and Windows Standalone modules are installed on this machine, and MT-04 names an iOS build. | Not run — needs iOS hardware and the iOS build module (plan TASK-24) |
| MT-01: real-server login | Reaches character select against the real server | Not attempted. Needs the `Database/*.bak` restores and the six `ps_*` services started from an elevated shell (D-13), plus the still-unobserved framing, opcodes and cipher. | Not run — needs the restored server stack (plan TASK-25) |
| MT-02 / MT-03: aeroplane mode 3 s; background 30 s | Reconnect within 5 s; resume without re-entering credentials | Both covered in the Editor by `ReconnectTests`, green this run. Radio and OS behaviour unverified. | Not run — needs a phone |
| MT-05: inspect `PlayerPrefs` and app storage after login | No password or token in plaintext | Re-verified statically this run: the only key written is the non-secret `Shaiya_ServerHost`; there is no `File.Write*` or `persistentDataPath` write path. The Android Keystore and iOS Keychain code compiles and is traced but has never executed. | Not run — needs a device |
| MT-06: development build on a phone, enter the dev PC's private address, save, log in | Badge updates; the D-10 guard permits it; character select is reached | Not attempted. The guard decision is proven both ways by `HostOverrideTests` and the save path by `HostModalTests`. AC-33's literal `30800`/`30810` cannot be observed in the Editor at all, because `NetworkSessionManager.Init()` starts `EmbeddedDemoServer` and overwrites both ports with its random port; `HostModalTests` therefore asserts the ports are *unchanged*, which proves D-15's rule but not the literal values. | Not run — needs a phone and a LAN server |
| MT-07: release build whose `PlayerPrefs` already holds `Shaiya_ServerHost` | No gear button; the asset's host is used | Not attempted, and now the **only** check of the release build's behaviour: Finding #4 moved the gating to `#if DEVELOPMENT_BUILD || UNITY_EDITOR`, which by construction cannot be exercised from the Editor. The source-level guarantee is asserted by `BuildMode_IsCompiledOut_NotDecidedAtRuntime`. | Not run — needs a release device build |

---

## 7. Specification Impact Decision

### NO SPEC CHANGE REQUIRED

**Reason:** Every requirement in v1.2 is implementable as written and is implemented. The spec was re-checked for Case 1 errors in this run and none remains: v3's contradiction between D-14 and §13 was corrected in that run's Phase 7, and D-14 now names the compile-time symbols the implementation uses. No requirement changed here; spec v1.2, plan revision 3 and the ticket's Metadata are untouched by run v4.

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes

All four findings raised across runs v1–v3 are closed and were re-tested here rather than trusted. 36/37 acceptance criteria are met; both suites are green at 283 tests, 0 failures.

**Three things to know before merging — none of them a finding:**

1. **The spec is still `In Review`.** v1.2 was a Major change and its Status was never flipped to `Approved`; only `/webkit-specify` may do that. This report certifies conformance to v1.2 as written, which the owner approved verbally for the implement run but not on the document.
2. **The branch's work is uncommitted.** 19 working-tree entries, all T00005's own, plus the deliberate TMP asset upgrade that belongs in its own `chore(unity):` commit (investigation.md §9) and is **not** churn — do not revert it.
3. **"Ready for merge" is not "ticket done."** TASK-24 and TASK-25 are unticked and need hardware, and six manual scenarios (MT-01 to MT-07, minus the two covered) have never run. AC-10 is UNVERIFIED for exactly that reason, and MT-07 is now the only check that a release build really ships no host editor.

Open improvements, none required: #1 (login art in `Resources/`, deferred), #2 (`EmbeddedDemoServer` duplicates `FakeShaiyaServer`, not applicable as written), #7 (`DrainBudgetTests` load sensitivity), #8 (AC-33's badge clause unasserted).

<!-- Run history -->
- v1 — 2026-10-31 — initial adversarial run; 1 BLOCKER, 12 REQUIRED FIX, 5 IMPROVEMENT, 1 OUT OF SCOPE; 25/32 AC met — ❌ FAILED
- v1.1 — 2026-11-01 — fix pass by /webkit-fix: Findings #1–#11 fixed, #12 and #13 open; 31/32 AC met — ⚠ PASS WITH FIXES
- v1.2 — 2026-11-01 — fix pass by /webkit-fix: #12 and #13 reverted on approval; all 13 closed, 31/32 AC met, AC-10 pending MT-04 — ✅ PASS
- v2 — 2026-11-01 — full re-run against the working tree; uncommitted UI/Screens work breaks the `UI.Screens` build (9 × CS0103) and takes the whole PlayMode suite with it; adds an unspecified host override; Finding #12's prefab churn regressed. 1 BLOCKER, 2 REQUIRED FIX, 6 IMPROVEMENT, 1 OUT OF SCOPE; 13/32 AC met — ❌ FAILED
- v2.1 — 2026-11-01 — fix pass by /webkit-fix: Findings #1 and #3 fixed, #2 partially applied and still open; Improvements #3–#6 fixed, #1 deferred, #2 not applicable; both suites run for the first time since the BLOCKER (EditMode 175/175, PlayMode 95/95); 31/32 AC met — ⚠ PASS WITH FIXES
- v3 — 2026-11-01 — scoped (AC-30, AC-33–AC-37 + FR-09, EC-06/07, Flow 4, §13, D-14/15, Finding #2): all six scoped AC met and Finding #2 closed; new Finding #4 — §13's "compiled out" mechanism not implemented; Case 1 spec error corrected in D-14; EditMode 183/183, PlayMode 98/99 (one load-sensitive drain failure, green in isolation) — ⚠ PASS WITH FIXES (scoped)
- v3.1 — 2026-11-01 — fix pass by /webkit-fix: Finding #4 fixed (`BuildMode` now compile-time via `#if DEVELOPMENT_BUILD || UNITY_EDITOR`), confirmed by a test that failed before and passes now; EditMode 184/184, PlayMode 99/99 — ✅ PASS (scoped)
- v4 — 2026-11-01 — full run, the merge gate; all nine FRs, seven ECs, five NFRs and §13 re-checked at source; all four prior findings re-tested and holding; 36/37 AC met (AC-10 pending MT-04); EditMode 184/184, PlayMode 99/99 — ✅ PASS, READY FOR MERGE
