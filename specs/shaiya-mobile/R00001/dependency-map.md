# Dependency Map — Combat Action Wheel & HUD Layout Redesign

<!--
TEMPLATE: dependency-map (dependency-map.md — written by /webkit-context; rewritten on every run)
-->

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-27 |

## 1. Chains

```mermaid
flowchart TD
  subgraph Input_Layer ["Input Layer (Assets/Scripts/Input/)"]
    TouchInput["User Touches / UI Pointer Events"] --> Wheel["CombatActionWheel.cs (Dual Arc + Auto + Switcher)"]
    TouchInput --> Stick["VirtualJoystick.cs (Floating Movement)"]
    Wheel --> Manager["MobileInputManager.cs (Façade & Events)"]
    Stick --> Manager
  end

  subgraph UI_Layer ["UI / HUD Layer (Assets/Scripts/UI/)"]
    Safe["SafeAreaAdapter.cs"] --> RootCanvas["Root Canvas (1920x1080)"]
    RootCanvas --> Hud["StatusHud.cs (HP/MP/SP & Portraits)"]
    RootCanvas --> Wheel
    RootCanvas --> Modals["CardModalController.cs (Modals)"]
  end

  subgraph Combat_Bridge ["Future Combat Integration (T00006)"]
    Manager --> Locomotion["Player Locomotion & Targeting"]
    Manager --> CombatEngine["Skill Execution & Auto-Attack Loop"]
  end
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `CombatActionWheel.cs` | `MobileInputManager.cs` | Invokes `TriggerPrimaryAttack()`, `TriggerActionSlot()`, and new Auto/Page events | `shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs:238-251` |
| `VirtualJoystick.cs` | `MobileInputManager.cs` | Updates `MoveInput` (`Vector2`) | `shaiya-mobile/Assets/Scripts/Input/VirtualJoystick.cs:175-182` |
| `CardModalController.cs` | `EventSystem` | Blocks background input raycasts when card modal is visible | `shaiya-mobile/Assets/Scripts/UI/Cards/CardModalController.cs:115-130` |
| `StatusHud.cs` | `ResourceBar.cs` | Updates normalized fill for HP, MP, SP bars | `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:40-62` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `MobileInputManager.cs` | `CombatActionWheel.cs` | `shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs:63` |
| `MobileInputManager.cs` | `VirtualJoystick.cs` | `shaiya-mobile/Assets/Scripts/Input/VirtualJoystick.cs:45` |
| `SafeAreaAdapter.cs` | Root Canvas Panel | `shaiya-mobile/Assets/Scripts/UI/SafeAreaAdapter.cs:38` |
| `CardModalController.cs` | `InventoryCard.cs`, `CharacterSheetCard.cs`, `ItemMallCard.cs` | `shaiya-mobile/Assets/Scripts/UI/Cards/CardModalController.cs:64-75` |
