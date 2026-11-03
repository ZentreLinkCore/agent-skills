# Dependency Map — Unity Project Scaffold & Touch Controls

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

## 1. Chains

Solid edges exist on disk today and are evidenced in §2. Dashed edges are the chain this ticket will create; no code node in them exists yet (every path checked → `ABSENT`), so they carry no evidence and are drawn only to show where the new nodes attach.

```mermaid
flowchart LR
  roadmap["ROADMAP.md T00002 row"] --> ctx["T00002/context.md"]
  cfgini["Shaiya Core Client/CONFIG.INI [OPTION] KEY0-KEY19"] --> ctx
  cfgini2["Shaiya Core Client/CONFIG.INI [INTERFACE_1920X1200]"] --> ctx
  rules["rules/conditional/mobile-game.md"] --> ctx
  yml[".agents/config/shaiya-mobile.yml"] --> ps["ProjectSettings/ProjectSettings.asset"]

  touch(["device touch"]) -.-> mim["MobileInputManager.cs"]
  mim -.-> joy["VirtualJoystick.cs"]
  mim -.-> wheel["CombatActionWheel.cs"]
  joy -.-> move["MoveInput event"]
  wheel -.-> act["ActionInput event"]
  canvas["HUDCanvas.prefab"] -.-> safe["SafeAreaAdapter.cs"]
  canvas -.-> joy
  canvas -.-> wheel
  boot["Bootstrap.unity"] -.-> gm["GameManager.cs targetFrameRate=60"]
  boot -.-> canvas
  pkg["Packages/manifest.json URP + Input System"] -.-> urp["Assets/Settings/URP-Mobile.asset"]
  urp -.-> ps

  ps -.- t1["T00001 Assets/Scripts/Data/ (not built)"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `ROADMAP.md` T00002 row | this ticket's scope | defines | [.agents/specs/shaiya-mobile/ROADMAP.md:26](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L26) |
| `mobile-game.md` §1 layout table | `Assets/Scripts/Input/`, `Assets/Scripts/UI/`, `Assets/Scripts/Core/` | prescribes | [.agents/rules/conditional/mobile-game.md:12-18](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L12-L18) |
| `mobile-game.md` §2.A | joystick + action wheel + 72×72 dp attack button | prescribes | [.agents/rules/conditional/mobile-game.md:26-30](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L26-L30) |
| `mobile-game.md` §2.B | `SafeAreaAdapter` on the root canvas | prescribes | [.agents/rules/conditional/mobile-game.md:38](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L38) |
| `mobile-game.md` §2.D | `Application.targetFrameRate = 60` | prescribes | [.agents/rules/conditional/mobile-game.md:51](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L51) |
| `CONFIG.INI` `[OPTION]` `KEY0`–`ADD_KEY9` | action wheel slot candidates | source of truth for the action set | [Shaiya Core Client/CONFIG.INI:68-98](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L68-L98) |
| `CONFIG.INI` `[INTERFACE_1920X1200]` | desktop HUD element inventory the mobile layout replaces | source of truth for what exists on screen today | [Shaiya Core Client/CONFIG.INI:116-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L116-L168) |
| `.agents/config/shaiya-mobile.yml` | `ProjectSettings/ProjectSettings.asset` `bundleVersion`, `Android:bundleVersionCode` | version step writes | [.agents/config/shaiya-mobile.yml:19-21](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L19-L21) |
| T00001 `touched-files.md` | `Assets/Scripts/Data/`, `Assets/StreamingAssets/` | claims paths in the tree this ticket creates | [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22) |

No runtime code edge can be evidenced: `graphify explain "VirtualJoystick" --all` found no node, and the graph contains 0 C#/Unity nodes — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json).

## 3. Callers That Must Keep Working

None found. No C# or Unity node exists in the repository, so nothing can call the code this ticket creates: `graphify affected` has no node to run against, and every target path checked (`Assets/`, `Packages/`, `ProjectSettings/`, `shaiya-mobile/`) is `ABSENT`. The nearest thing to a downstream consumer is T00001, which is specified but unimplemented (0/5 tasks) and will compile inside the assembly layout this ticket defines — [.agents/specs/shaiya-mobile/T00001/task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31).
