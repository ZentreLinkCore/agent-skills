# Ticket Context — Combat Action Wheel & HUD Layout Redesign

<!--
TEMPLATE: ticket-context (context.md — written by /webkit-context before the spec; read first by /webkit-specify,
/webkit-implement and the reviews)
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Feature | Combat Action Wheel & HUD Layout Redesign |
| Request | /webkit-context R00001 — Redesign skill side into dual concentric thumb arc, add skill page switcher, auto-attack toggle, and align with authentic Shaiya mobile HUD layout |
| Context Run | v1.0 — 2026-10-27 — initial |
| Graphify | absent · commands: targeted source inspection |

---

## 1. Purpose (as requested)

Redesign the combat touch controls and action wheel on the right thumb area to merge the dual concentric radial arc layout (inner arc for primary combos and consumables, outer arc for secondary skills and buffs), add a dedicated Auto-Attack toggle button, incorporate a Skill Hotbar Page Switcher (`1/3`), and integrate with the authentic Shaiya mobile HUD layout (top-left character portrait with HP/MP/SP bars, bottom-center winged EXP gauge and potion quickbar, and right-side utility shortcuts for Mount, Sprint, Rest, and Target Switch).

## 2. Project Facts That Matter

- Project: `shaiya-mobile` (Unity 6 URP / C# Mobile MMORPG Client) — [.agents/rules/conditional/mobile-game.md:1](file:///c:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L1)
- Input Layer: `CombatActionWheel.cs` ([shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs:12](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs#L12)) and `MobileInputManager.cs` ([shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs:11](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs#L11))
- UI & HUD Layer: `StatusHud.cs` ([shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:11](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs#L11)), `ResourceBar.cs` ([shaiya-mobile/Assets/Scripts/UI/Hud/ResourceBar.cs:10](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/UI/Hud/ResourceBar.cs#L10)), `SafeAreaAdapter.cs` ([shaiya-mobile/Assets/Scripts/UI/SafeAreaAdapter.cs:11](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/UI/SafeAreaAdapter.cs#L11))
- Assembly Structure: `Input.asmdef` references `Core.asmdef`; `UI.asmdef` references `Core.asmdef` and `Input.asmdef` — [shaiya-mobile/Assets/Scripts/UI/UI.asmdef:6-8](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/UI/UI.asmdef#L6-L8)
- Touch Target Standards: Minimum touch target size ≥ 48 dp, primary attack button ≥ 72 dp — [.agents/rules/conditional/mobile-game.md:41](file:///c:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L41)

## 3. Key Findings

- **Entry point:** `CombatActionWheel.cs` manages `m_PrimaryAttackButton` and `m_SlotButtons` (6 slots single arc) — [shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs:25-28](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs#L25-L28)
- Central Event Dispatcher: `MobileInputManager.cs` exposes `MoveInput`, `PrimaryAttack`, `ActionSlot` — [shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs:33-47](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Input/MobileInputManager.cs#L33-L47)
- Dual Arc Geometric Opportunity: Current layout uses a single `m_ArcRadius` (`345f`); redesign requires an inner radius (~180–220f) and an outer radius (~320–360f) with independent angular offsets for natural thumb curvature.
- State Management: `StatusHud.cs` already manages player HP/MP/SP bars and level, ready for binding with classic Shaiya ornate dragon/winged textures — [shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:40-65](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs#L40-L65)
- Multi-Page Support: Currently `CombatActionWheel.cs` assumes static slots 0–5; pagination requires page indexing (`0`, `1`, `2`) mapping to skill indices (`page * slotsPerPage + slot`).

## 4. Rules That Apply

- `.agents/rules/conditional/mobile-game.md` §2.A — Touch-First Controls & Ergonomics (Dual arc thumb reach, Action wheel, Touch raycast blocking).
- `.agents/rules/conditional/mobile-game.md` §2.B — Mobile UI & Responsive Safe Area (≥ 48 dp targets, notch margin).
- `.agents/rules/conditional/mobile-game.md` §2.D — Performance & Mobile Optimization (Zero GC per-frame allocations).
- `.agents/rules/conditional/code-quality.md` — C# coding standards, null-safety, and XML docstrings.

## 5. Risks

- Touch Clutter / Fat-Finger Risk: Positioning dual arcs, an auto-attack button, and a page switcher together must maintain at least 8 dp spacing between buttons to prevent accidental activations.
- Page Switch Cooldown Synchronization: When swapping skill pages (`1/3` to `2/3`), radial cooldown overlays must instantly refresh to display the correct remaining cooldown times for the incoming page's skills.
- Input Raycast Leaks: Newly added buttons must interact properly with `EventSystem.current.IsPointerOverGameObject()` so touches do not pass through open card modals or inventory sheets.

## 6. Open Questions

- Q-01: How many total active slots per page should the dual arc provide (e.g. 7 slots: 3 inner + 4 outer, or 8 slots: 4 inner + 4 outer)?
- Q-02: Should Auto-Attack toggle automatically disengage when the player manually moves the virtual joystick, or stay active until manually toggled off?

<!-- Run history -->
- v1.0 — 2026-10-27 — initial context map — initial
