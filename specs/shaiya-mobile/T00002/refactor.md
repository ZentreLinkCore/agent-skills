# Webkit Refactor Record

<!--
TEMPLATE: refactor-report (used by /webkit-refactor)
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Branch | `T00002` |
| Refactor Goal | Prevent VirtualJoystick drag cancellation on boundary exit and add robust OS focus loss handling |
| Source | [code-review.md Finding #1](./code-review.md#finding-1) |
| Refactor Date | 2026-10-25 |
| Refactor Run | v1 — initial |

---

## 1. Summary

### Refactor Status

✅ BEHAVIOR PRESERVED

### Summary

Guarded `VirtualJoystick.OnPointerExit` against resetting movement while an active touch drag is in progress, allowing uninterrupted dragging outside the 300×300 px touch rect. Added `OnDisable` and `OnApplicationFocus(false)` handlers for OS-level interruptions, accompanied by 2 new PlayMode automated tests.

---

## 2. Scope

- **In scope:** [`Assets/Scripts/Input/VirtualJoystick.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/VirtualJoystick.cs), [`Assets/Tests/PlayMode/Input/TouchFlowTests.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Tests/PlayMode/Input/TouchFlowTests.cs)
- **Out of scope:** Finding #2 (`CombatActionWheel` listener caching) and Finding #3 (`SafeAreaAdapter` resolution check ordering) — left as optional cleanups per user request targeting Finding #1.

---

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `VirtualJoystick.cs:156-164` unconditional `ResetJoystick()` on pointer exit | Guarded with `if (m_ActivePointerId != -1) return;` | Active drags continue across the screen until `OnPointerUp` is delivered ([code-review.md Finding #1](./code-review.md#finding-1)) |
| No OS interruption / focus loss handler | Added `OnApplicationFocus(bool hasFocus)` and `OnDisable()` invoking `ResetJoystick()` | Robust cancellation on OS interruptions (incoming call, home gesture) per EC-04 |
| `private void ResetJoystick()` | `public void ResetJoystick()` | Expose clean recenter method for state transitions and external test control |

---

## 4. Duplication Removed

None.

---

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| .NET DataBridge tests | `dotnet test shaiya-mobile/tests/DataBridge.Tests/DataBridge.Tests.csproj` | 6/6 passed | 6/6 passed |
| Unity EditMode tests | `Unity.exe -batchmode -runTests -testPlatform EditMode` | 19/19 passed | 19/19 passed |
| Unity PlayMode tests | `Unity.exe -batchmode -runTests -testPlatform PlayMode` | 9/9 passed | 11/11 passed (100% pass) |

- **API payloads:** N/A — no endpoint touched
- **Behavior change:** None — movement vector calculation, clamping, deadzone, multi-touch filtering, and pointer-up recentering function identically, with drag continuity preserved when crossing the touch panel boundary.
- **Unverified areas:** None

---

## 6. Files Changed

- **Modified:**
  - [`Assets/Scripts/Input/VirtualJoystick.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/VirtualJoystick.cs)
  - [`Assets/Tests/PlayMode/Input/TouchFlowTests.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Tests/PlayMode/Input/TouchFlowTests.cs)
  - [`.agents/specs/shaiya-mobile/T00002/code-review.md`](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/code-review.md)
  - [`.agents/specs/shaiya-mobile/T00002/task.md`](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/task.md)
- **Added:**
  - [`.agents/specs/shaiya-mobile/T00002/refactor.md`](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/refactor.md)
- **Deleted:** None

---

## 7. Deliberately Not Done

- Finding #2 (`CombatActionWheel` listener caching) — minor maintainability polish; user scoped this refactor to Finding #1.
- Finding #3 (`SafeAreaAdapter` resolution check ordering) — minor native query optimization; out of scope for Finding #1.
