# Touched Files — Combat Action Wheel & HUD Layout Redesign

<!--
TEMPLATE: touched-files (touched-files.md — written by /webkit-context; rewritten on every run)
-->

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-27 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs` | Class & Arc Layout | Support dual concentric radial arc (inner/outer), Auto-Attack button, and Skill Page Switcher (`1/3`) | `shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs:17-54` |
| `shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs` | Events & Façade | Expose `AutoAttackToggled` and `SkillPageChanged` events alongside existing input streams | `shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs:33-47` |
| `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs` | HUD Layout & Anchors | Align with classic Shaiya character portrait and HP/MP/SP gauge aesthetic | `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:40-65` |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/UI/Hud/QuickPotionBar.cs` | Manages one-tap HP/MP/SP potion drinking buttons and count labels at bottom-center near EXP bar | `grep -ril 'QuickPotion' shaiya-mobile/Assets/Scripts/` → no match |
| `shaiya-mobile/Assets/Scripts/UI/Hud/SideUtilityBar.cs` | Manages right-side utility buttons (Mount, Sprint, Rest, Target Switch) | `grep -ril 'SideUtility' shaiya-mobile/Assets/Scripts/` → no match |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Input/VirtualJoystick.cs` | Floating virtual joystick | Left-thumb movement works as intended and conforms to the user's approved layout |
| `shaiya-mobile/Assets/Scripts/UI/SafeAreaAdapter.cs` | Safe area cutout & notch adapter | Keeps dual arc and HUD elements inside mobile device notch boundaries |
| `shaiya-mobile/Assets/Scripts/UI/TouchScaleFeedback.cs` | Tactile button press feedback | Reused on Auto-Attack and Page Switcher buttons for responsive feel |
| `shaiya-mobile/Assets/Scripts/UI/Hud/ResourceBar.cs` | Normalized fill gauge | Reused for HP, MP, SP, and bottom winged EXP bars |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `shaiya-mobile/Assets/Scripts/Data/**` | Data bridge, SQLite `gamedefs.db`, and Shaiya models (`ItemDef.cs`, `MobDef.cs`, `SkillDef.cs`) are fully verified and must not be altered |
| `shaiya-mobile/Assets/Scripts/UI/Cards/**` | Card modals (`InventoryCard.cs`, `CharacterSheetCard.cs`, `ItemMallCard.cs`) are modular card overlays from T00003 |
| `shaiya-mobile/Assets/Scripts/Core/**` | `GameManager.cs` and frame rate management remain unchanged |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `shaiya-mobile/Assets/Tests/PlayMode/Input/CombatActionWheelTests.cs` | Existing — extend | Dual arc slot resolution, auto-attack toggle state, and page switcher indices |
| `shaiya-mobile/Assets/Tests/PlayMode/Input/TouchTargetTests.cs` | Existing — extend | Verifies all new buttons (Auto, Switcher, Utility) meet ≥ 48 dp touch target rule |
| `shaiya-mobile/Assets/Tests/PlayMode/Input/InputAllocationTests.cs` | Existing — run | Ensures dual arc input generates 0 B GC allocation per frame |
