# Implementation Plan — Toast Notifications for Login and Character Select

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00015 |
| Feature Name | Toast Notifications for Login and Character Select |
| Specification | `.agents/specs/shaiya-mobile/T00015/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-11-04 |
| Plan Status | Draft |

> Plan Status is **Draft** while spec Q-01 (the wording of the two success toasts) is open. Q-01 blocks only TASK-06; TASK-01 – TASK-05 and TASK-07's automated part are executable now, once §9 step 1 has run.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# mobile), resolved by `shaiya-mobile/Assets/` and `ProjectSettings/ProjectSettings.asset` (`core/project-gate.md`) |
| Backend | None — client-only (spec §8 Backend). `Assets/Scripts/Network/**` is read, never edited |
| Frontend | Unity 6000.6.7f1, URP, uGUI + TextMeshPro; assembly `UI.Screens` in `Assets/Scripts/UI/Screens/` (`.cs`); colour tokens in assembly `UI` (`Assets/Scripts/UI/CardPalette.cs`) |
| HTTP client | N/A — TCP clients `LoginClient` / `GameClient` (T00005), unchanged |
| State | Local to `ToastNotification`; `NetworkSessionManager.PendingNotice` carries notices across scenes (spec §8 State) |
| Database conventions | N/A — no data stored |
| Design system | Editor-authored prefabs under `Assets/Prefabs/UI/{Common,Login,CharacterSelect}/` bound through `[SerializeField]` (T00005 D-16); colours from `CardPalette`; sizes in canvas units, 1 dp = 2.625 units (`CanvasMetrics.Dp`) |
| Reference implementation | `Assets/Scripts/UI/Screens/PopupController.cs` on `Assets/Prefabs/UI/Common/Popup.prefab` (authored, nested, inactive panel); fades as in `Assets/Scripts/UI/Screens/ScreenTransition.cs` (unscaled-time coroutine on a `CanvasGroup`) |
| Checks | Compilation through the test runs below (Unity compiles every assembly before running tests); `node .agents/scripts/check-changed.mjs` does not apply (no web frontend) |
| Tests | Unity Test Framework, batch mode, run from the repository root: `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then `-testPlatform PlayMode`; one fixture with `-testFilter <Namespace.Class>`. The Unity Editor must be closed (project lock). PlayMode screen tests mount prefabs with `Assets/Tests/PlayMode/UI/ScreenPrefabs.cs`; network flows use `NetFixture` + `FakeShaiyaServer` (`Assets/Tests/Shared/`). **Pre-existing failures, not this ticket's:** `HudAllocationTests.AC18_SC03_HudAllocation_StaysInsideItsBudget`, `ScreenTouchTargetTests.LoginScreen_EveryControlMeetsTheTouchMinimum`, `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum`; `InputAllocationTests.AC17_*` is intermittent (T00005 `refactor.md` §5) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Toast / transient message component | `grep -rliE "toast\|snackbar\|notification\|banner" Assets/Scripts` | NONE | CREATE `ToastNotification` — nothing transient exists; `PopupController` is modal and has no timer |
| Toast prefab | `Assets/Prefabs/UI/**` | NONE (`Common/` holds `ScreenCanvas`, `GlassCard`, `Popup`, `LoadingOverlay`) | CREATE `Common/ToastNotification.prefab` — named by the 2026-11-04 UI brief |
| Show / hide pattern | `Assets/Scripts/UI/Screens/PopupController.cs` | `Open()` / `Close()` on an authored inactive panel | REUSE the pattern (not the class: a toast is non-modal and timed) |
| Fade with unscaled time | `Assets/Scripts/UI/Screens/ScreenTransition.cs` | `CanvasGroup` alpha coroutine with `Time.unscaledDeltaTime` | REUSE the pattern |
| Toast surface sprite | `Assets/UI/Screens/*.png`; `StatusPanel` in `CharacterSelectionUI.prefab` | `Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f.png` (LoginScrim fill, LoginBorder rim) | REUSE |
| Label contrast check | `Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs`, `CardPalette.LabelBearingSurfaces` | `LoginScrim` is listed; white label measured ≥ 4.5:1 | REUSE; extend with the accent tokens |
| Accent colours | `Assets/Scripts/UI/CardPalette.cs` | `LoginGold` (notice); no bright red or green token (`BarHp` is a resource bar, `SurfaceDanger` a dark surface) | EXTEND `CardPalette` with `ToastError`, `ToastSuccess` |
| Failure / notice strings | `Assets/Scripts/Network/LoginClient.cs` (`LoginMessages`), `GameClient.cs` | All eight existing strings | REUSE unchanged |
| Notice transport | `NetworkSessionManager.PendingNotice`, `HandleNotice` | Exists | REUSE |
| Success strings | `grep -rn "Server set to\|default server" Assets/Scripts` | NONE | CREATE two constants on `ServerConfigPopup` (spec D-09) |
| Refused character enter in tests | `Assets/Tests/Shared/FakeShaiyaServer.cs` | `public bool EnterOk = true` | REUSE (`EnterOk = false`) |
| Prefab mounting in tests | `Assets/Tests/PlayMode/UI/ScreenPrefabs.cs`, `PrefabTestUtility.cs` | `ScreenPrefabs.Mount<T>(path, out root)` | REUSE |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs` | Modify | TASK-01 | FR-01, NFR-06 |
| 2 | `shaiya-mobile/Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs` | Modify | TASK-01 | AC-21, AC-26 |
| 3 | `shaiya-mobile/Assets/Scripts/UI/Screens/ToastNotification.cs` **(new)** | Create | TASK-02 | FR-01 |
| 4 | `shaiya-mobile/Assets/Prefabs/UI/Common/ToastNotification.prefab` **(new)** | Create | TASK-02 | FR-01, FR-02 |
| 5 | `shaiya-mobile/Assets/Tests/PlayMode/UI/ToastNotificationTests.cs` **(new)** | Create | TASK-02, TASK-03 | AC-16 – AC-22, AC-24, AC-25, AC-28 |
| 6 | `shaiya-mobile/Assets/Scripts/UI/Screens/LoginScreen.cs` | Modify | TASK-03, TASK-04, TASK-06 | FR-02, FR-03, FR-04, FR-06 |
| 7 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-03, TASK-05 | FR-02, FR-05 |
| 8 | `shaiya-mobile/Assets/Prefabs/UI/Login/LoginScreen.prefab` | Modify | TASK-03 | FR-02 |
| 9 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | Modify | TASK-03 | FR-02 |
| 10 | `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-03 | AC-23 |
| 11 | `shaiya-mobile/Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | Modify | TASK-04, TASK-05 | AC-01 – AC-06, AC-09 |
| 12 | `shaiya-mobile/Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs` | Modify | TASK-04, TASK-05 | AC-07, AC-08, AC-09, AC-27 |
| 13 | `shaiya-mobile/Assets/Tests/PlayMode/Network/CharacterSelectToastTests.cs` **(new)** | Create | TASK-05 | AC-09 – AC-13 |
| 14 | `shaiya-mobile/Assets/Scripts/UI/Screens/ServerConfigPopup.cs` | Modify | TASK-06 | FR-06 |
| 15 | `shaiya-mobile/Assets/Tests/PlayMode/Network/HostModalTests.cs` | Modify | TASK-06 | AC-14, AC-15 |

Each new `.cs` and `.prefab` ships with its `.meta`.

---

## 4. Phase 1 — Preparation

- **Goal:** the colour tokens the toast's accent uses exist and are tested.
- **Exit check:** `-testPlatform EditMode -testFilter ShaiyaMobile.Tests.EditMode.UI.CardPaletteContrastTests` green.

- [ ] **TASK-01 — Add the toast accent tokens to CardPalette**
  - **Files:** `Assets/Scripts/UI/CardPalette.cs` (Modify); `Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs` (Modify)
  - **Change:** + `public static readonly Color ToastError = new(0.91f, 0.30f, 0.30f, 1f);` and `public static readonly Color ToastSuccess = new(0.36f, 0.82f, 0.45f, 1f);`, each with a one-line doc comment (accent bar only, carries no label, so not in `LabelBearingSurfaces`). The notice accent reuses `LoginGold`.
  - **Test:** `CardPaletteContrastTests` + `ToastAccents_AreDistinct` (`ToastError`, `ToastSuccess`, `LoginGold` pairwise different) and `TheToastSurface_KeepsAReadableWhiteLabel` (`LabelBearingSurfaces` contains `LoginScrim`, and `ContrastWithLabel(LoginScrim)` ≥ `MinLabelContrast`)
  - **Covers:** FR-01, NFR-06, AC-21, AC-26
  - **Depends on:** None (§9 step 1 done)
  - **Done when:** both new tests and the existing contrast tests pass in EditMode

---

## 5. Phase 2 — Backend

- **Goal:** None — the feature is client-side presentation (spec §8 Backend).
- **Exit check:** N/A — no backend task.

None.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** the toast exists as an authored prefab, both screens nest and use it, and every message in spec §8 Message Map takes its specified channel.
- **Exit check:** EditMode and PlayMode suites green, except the pre-existing failures named in §1; `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` green.

- [ ] **TASK-02 — ToastNotification component and its prefab**
  - **Files:** `Assets/Scripts/UI/Screens/ToastNotification.cs` (Create); `Assets/Prefabs/UI/Common/ToastNotification.prefab` (Create); `Assets/Tests/PlayMode/UI/ToastNotificationTests.cs` (Create)
  - **Change:**
    - **Component.** `public enum ToastKind { Error, Notice, Success }` and `public sealed class ToastNotification : MonoBehaviour` with the spec §8 Frontend fields and members.
    - **`Show(string, ToastKind)`** per FR-01:
      - ignore null / whitespace;
      - `gameObject.SetActive(true)`, then `transform.SetAsLastSibling()`;
      - `label.text = message`; `accent.color` = the kind's colour;
      - when hidden: fade in, otherwise alpha 1; restart the visible period.
    - **Timing.** One running coroutine is stopped and restarted on every `Show`, using `Time.unscaledDeltaTime` and `yield return null` (no per-frame allocation, AC-25). At the end: `group.alpha = 0`, `SetActive(false)`.
    - **Dismiss.** `Hide()` and `dismissButton.onClick` start the fade-out. `IsShowing`, `Message`, `Kind` getters. No `Instantiate`, `AddComponent` or `new GameObject`.
    - **Prefab.** Author it exactly as the spec §8 Frontend prefab row describes: plate sprite `Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f`, `label.richText = false`, accents `ToastError` / `LoginGold` / `ToastSuccess`, timings 0.2 / 3.0 / 0.3, root inactive.
    - **Authoring.** Author in the Editor, or with a one-shot batch-mode editor script that is deleted after it runs (spec §14 Known pitfalls).
  - **Test:** `ToastNotificationTests` (PlayMode). Each test instantiates the prefab with `PrefabTestUtility.Instantiate` under the `SafeArea` of a `ScreenCanvas` instance and asserts:
    - authored timings with `Time.timeScale = 0`: showing at 3.0 s, inactive at 3.6 s (AC-16);
    - replace and 50 repeats leave one toast showing the last message (AC-17);
    - a same-message re-show extends to 4.9 s / 5.4 s (AC-18);
    - a button click deactivates it within 0.3 s + 1 frame (AC-19);
    - null / empty / whitespace is ignored (AC-20);
    - the accent colour per kind (AC-21);
    - `richText == false` and the literal text (AC-24);
    - `Is.Not.AllocatingGCMemory()` across 120 frames (AC-25).
  - **Covers:** FR-01, NFR-01, NFR-02, NFR-03, AC-16 – AC-21, AC-24, AC-25
  - **Depends on:** TASK-01
  - **Done when:** `-testFilter ShaiyaMobile.Tests.PlayMode.UI.ToastNotificationTests` green; the authoring script, if one was used, is gone from the tree

- [ ] **TASK-03 — Nest the toast in both screens and wire it**
  - **Files:** `Assets/Prefabs/UI/Login/LoginScreen.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Scripts/UI/Screens/LoginScreen.cs` (Modify); `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify); `Assets/Tests/PlayMode/UI/ToastNotificationTests.cs` (Modify)
  - **Change:**
    - **Scripts.** `LoginScreen` and `CharacterSelectScreen` each gain `[Header("Toast")] [SerializeField] private ToastNotification? toast;` and `internal ToastNotification? Toast => toast;`.
    - **Prefabs.** Each prefab nests one `ToastNotification.prefab` instance as the root's last child, inactive, with the FR-02 geometry, and its `toast` field is wired to it.
  - **Test:**
    - `ScreenPrefabTests` (EditMode): add `ToastNotification.prefab` to `EveryScreenPart_IsAPrefabAsset` and `EveryInspectorReference_IsWired`. New `TheToast_IsNestedOnceInEachScreen`: exactly 1 nested instance whose source is `Common/ToastNotification.prefab`, last child, `activeSelf == false`, and the `toast` field references it.
    - `TheScreenScripts_BuildNoUiInCode` stays green (AC-23).
    - `ToastNotificationTests`: `TheToast_SitsAtTheTop_AndCoversNoControl` mounts each screen with `ScreenPrefabs.Mount` and shows a toast. It asserts a rect inside the safe area, top edge 21 ± 1 units below its top, 760 × 126, at least `CanvasMetrics.Dp(48)` on both sides, and no overlap with another active `Selectable` in the Login, server-list and roster states (AC-22).
    - `ToastNotificationTests`: `TheToast_DrawsAboveTheServerPopup` asserts the toast's sibling index > the popup's after `OpenServerConfigModal()` then `Toast.Show` (AC-28).
  - **Covers:** FR-02, NFR-04, NFR-05, NFR-06, AC-22, AC-23, AC-28
  - **Depends on:** TASK-02
  - **Done when:** the EditMode suite and `ToastNotificationTests` green; `ScreenPrefabRuntimeTests` still green (the toast is authored, so nothing is added at runtime)

- [ ] **TASK-04 — Login failures and session notices as toasts**
  - **Files:** `Assets/Scripts/UI/Screens/LoginScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (Modify); `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs` (Modify)
  - **Change:**
    - **`SubmitAsync`, after the failure branch.** For `InvalidCredentials`, `VersionMismatch`, `Unreachable` and `SecureConnectionUnavailable`: `toast?.Show(outcome.Message, ToastKind.Error)` and `StatusText.text = string.Empty`. For `InvalidInput`: `StatusText.text = outcome.Message`, as today. The password-clearing and LOGIN-button lines stay unchanged.
    - **`Start`.** When `mgr.PendingNotice` is not empty: `toast?.Show(mgr.PendingNotice, ToastKind.Notice)`, `mgr.PendingNotice = string.Empty`, and the status line is not written.
  - **Test:**
    - `LoginFlowTests` (rewritten): `CredentialRejection_*` asserts the toast (AC-01).
    - New `VersionRejection_ShowsAToast_ClearsThePassword` drives the screen with `Server.LoginResult = VersionMismatch` (AC-02).
    - `UnreachableHost_*` asserts the toast and that both fields are kept (AC-03).
    - New `PassThroughCipher_PublicHost_ShowsAToast` with `Config.Host = "192.0.2.50"` (AC-04).
    - New `WhileConnecting_ProgressStaysInline` asserts the status line on the task returned by `SubmitAsync` before it completes (AC-05).
    - New `TypingHints_StayInline` types `acct` into the account field (AC-06).
    - `SessionManagerWiringTests`: new `APendingNotice_IsToastedOnLogin_Once` (AC-07). `RejectedTokenAtServerSelect_*` then mounts the Login prefab and asserts the "Session expired" Notice toast (AC-08).
  - **Covers:** FR-03, FR-04, NFR-01, AC-01 – AC-08
  - **Depends on:** TASK-03
  - **Done when:** `LoginFlowTests` and `SessionManagerWiringTests` green

- [ ] **TASK-05 — Character Select failures as toasts**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/CharacterSelectToastTests.cs` (Create); `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (Modify); `Assets/Tests/PlayMode/Network/SessionManagerWiringTests.cs` (Modify)
  - **Change:**
    - **`SelectServerAsync`, `ServerFull` branch.** After `ShowServers(servers)`: `toast?.Show(GameClient.ServerFullMessage, ToastKind.Error)`. Then, when `NetworkSessionManager.EnsureInstance().PendingNotice == GameClient.ServerFullMessage`, set it to `string.Empty` (spec D-08). The `StatusText.text = …` line goes.
    - **Other non-`Ok` branch (not `InvalidToken`).** `toast?.Show(LoginMessages.Unreachable, ToastKind.Error)` instead of the status write.
    - **`ShowServers`.** With 0 entries: `StatusText.text = string.Empty` and `toast?.Show(LoginMessages.Unreachable, ToastKind.Error)`.
    - **`EnterAsync`.** Store `StatusText.text` in a private field before writing "Entering world..."; on `false`, restore it and `toast?.Show(LoginMessages.Unreachable, ToastKind.Error)`.
    - **Unchanged.** All other status writes.
  - **Test:**
    - `CharacterSelectToastTests` (PlayMode, `NetFixture`, `ScreenPrefabs.Mount<CharacterSelectScreen>`):
      - `ServerFull_*`: toast, panel "Select a server", 1 row (AC-09);
      - `UnreachableGameServer_*` with the game port closed (AC-10);
      - `EmptyServerList_*` (AC-11);
      - `RefusedCharacterEnter_*` with `Server.EnterOk = false` (AC-12);
      - `StateLines_StayInline` (AC-13).
    - `LoginFlowTests.ServerFull_*` asserts the toast instead of the status line.
    - `SessionManagerWiringTests`: new `ServerFull_IsConsumed_AndNotToastedAgainOnLogin` drives the manager's `GameClient` against `_server.GameAuthResult = ServerFull`. It asserts `PendingNotice == ""` (AC-09), then mounts the Login prefab after `HandleReturnToLogin` and asserts `Toast.IsShowing == false` (AC-27).
  - **Covers:** FR-05, AC-09 – AC-13, AC-27
  - **Depends on:** TASK-03
  - **Done when:** `CharacterSelectToastTests`, `LoginFlowTests` and `SessionManagerWiringTests` green

- [ ] **TASK-06 — Development success toasts** — BLOCKED (Q-01)
  - **Files:** `Assets/Scripts/UI/Screens/ServerConfigPopup.cs` (Modify); `Assets/Scripts/UI/Screens/LoginScreen.cs` (Modify); `Assets/Tests/PlayMode/Network/HostModalTests.cs` (Modify)
  - **Change:**
    - **`ServerConfigPopup`.** + `public const string HostSetFormat = "Server set to {0}";` and `public const string HostClearedFormat = "Using the default server ({0})";`, in the wording Q-01 settles. `Open` takes `Action<string, bool> hostChanged`, and `Save` invokes it with `(resolvedHost, overrideCleared)`. Validation, persistence and `Close` are unchanged.
    - **`LoginScreen.OpenServerConfigModal`.** Passes `(host, cleared) => { RefreshServerBadge(host); toast?.Show(string.Format(cleared ? ServerConfigPopup.HostClearedFormat : ServerConfigPopup.HostSetFormat, host), ToastKind.Success); }`.
  - **Test:** `HostModalTests`:
    - new `SavingAHost_ConfirmsWithASuccessToast` (AC-14);
    - new `ClearingTheHost_ConfirmsTheDefaultServer` asserts "Using the default server (127.0.0.1)" against the asset host (AC-15);
    - the existing tests stay green, because persistence is unchanged.
  - **Covers:** FR-06, AC-14, AC-15
  - **Depends on:** TASK-03; Q-01 answered
  - **Done when:** `HostModalTests` green with the approved wording

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task tests already exist (each task's Test line); this phase adds the cross-task tests (an AC that spans several tasks) and runs everything together.
- **Exit check:** EditMode and PlayMode suites green, except the pre-existing failures in §1. MT-01 and MT-02 pass in Editor Play Mode; MT-03 is recorded as pending if no phone is available.

- [ ] **TASK-07 — Full suites and manual checks**
  - **Files:** None — runs and manual checks
  - **Change:**
    - Run both suites.
    - Run spec §12 MT-01 and MT-02 in Editor Play Mode (Login scene; Character Select reached through the Editor demo server).
    - Run MT-03 on a notched phone, or record it as pending with the reason.
  - **Covers:** AC-01 – AC-28 (§8)
  - **Depends on:** TASK-01 – TASK-06
  - **Done when:** both suite commands report no failure beyond §1's pre-existing list; MT-01 and MT-02 recorded passing

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated; Manual | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.LoginFlowTests` · MT-01 | TASK-04 |
| AC-02 | Automated | `LoginFlowTests` | TASK-04 |
| AC-03 | Automated | `LoginFlowTests` | TASK-04 |
| AC-04 | Automated | `LoginFlowTests` | TASK-04 |
| AC-05 | Automated | `LoginFlowTests` | TASK-04 |
| AC-06 | Automated | `LoginFlowTests` | TASK-04 |
| AC-07 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.SessionManagerWiringTests` | TASK-04 |
| AC-08 | Automated | `SessionManagerWiringTests` | TASK-04 |
| AC-09 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.CharacterSelectToastTests` · `SessionManagerWiringTests` | TASK-05 |
| AC-10 | Automated | `CharacterSelectToastTests` | TASK-05 |
| AC-11 | Automated | `CharacterSelectToastTests` | TASK-05 |
| AC-12 | Automated; Manual | `CharacterSelectToastTests` · MT-02 | TASK-05 |
| AC-13 | Automated | `CharacterSelectToastTests` | TASK-05 |
| AC-14 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.Network.HostModalTests` | TASK-06 |
| AC-15 | Automated | `HostModalTests` | TASK-06 |
| AC-16 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.UI.ToastNotificationTests` | TASK-02 |
| AC-17 | Automated | `ToastNotificationTests` | TASK-02 |
| AC-18 | Automated | `ToastNotificationTests` | TASK-02 |
| AC-19 | Automated; Manual | `ToastNotificationTests` · MT-01 | TASK-02 |
| AC-20 | Automated | `ToastNotificationTests` | TASK-02 |
| AC-21 | Automated | `ToastNotificationTests` · `CardPaletteContrastTests` | TASK-01, TASK-02 |
| AC-22 | Automated; Manual | `ToastNotificationTests` · MT-02, MT-03 | TASK-03 |
| AC-23 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` | TASK-03 |
| AC-24 | Automated | `ToastNotificationTests` | TASK-02 |
| AC-25 | Automated | `ToastNotificationTests` | TASK-02 |
| AC-26 | Automated; Manual | `-testFilter ShaiyaMobile.Tests.EditMode.UI.CardPaletteContrastTests` · MT-02 | TASK-01 |
| AC-27 | Automated | `SessionManagerWiringTests` | TASK-05 |
| AC-28 | Automated | `ToastNotificationTests` | TASK-03 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | In `shaiya-mobile/`, on branch `T00005`, commit T00005's editor-first refactor (spec A-01): everything `git status` lists **except** `Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF - Fallback.asset`, with `refactor(ui): author Login and Character Select as editor-first prefabs`. Commit that font asset on its own as `chore(unity): …` (T00005 investigation.md §9) | Before TASK-01 | `git revert <commit>` |
| 2 | Answer spec Q-01 (the two success-message strings), then `/webkit-specify T00015` records the answer | Before TASK-06 | N/A — a decision |
| 3 | Close the Unity Editor before `/webkit-implement` runs the batch-mode tests (project lock) | Before each implement run | N/A |
| 4 | `/webkit-implement T00015` creates branch `T00015` from the current `HEAD`. Run it from `T00005` after step 1 (or from `main` once T00005 is merged), so the new branch carries the prefabs this ticket extends | After steps 1 and 3 | Delete branch `T00015` |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-04 | 1.0 | Created plan | All |
