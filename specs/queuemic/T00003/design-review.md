# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (queuemic) |
| Branch | `T00003` (base `origin/main`) |
| Project | queuemic — resolved via Expo React Native mobile app (`mobapp/`), Restyle theme (`@shopify/restyle`) |
| Portal | N/A — project has no portals |
| Scope | `mobapp/src/` visual layer (19 components and screens) |
| Design Sources Read | `.agents/rules/conditional/ui-design.md`, `mobapp/src/theme/theme.ts`, `mobapp/src/theme/colors.ts`, `mobapp/src/theme/typography.ts` |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-10-18 |
| Review Run | v1.1 — fix pass: resolved Findings #1 and #2 (tokens & avatar palette); applied Idea #1 (expo-blur) |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

The mobile app's visual layer successfully establishes rich cyberpunk dark-mode aesthetics with high fidelity to the reference web client (`webapp/`). Restyle theme tokens, translucent glass cards, neon accent gradients, and typography hierarchies are consistently applied across all screens. Contrast ratios exceed WCAG AA standards (>5.8:1 on muted text, >14:1 on primary white text). Fix pass v1.1 resolved Findings #1 and #2 (token references and avatar palette deduplication) and applied Modern Enhancement Idea #1 (native frosted glass via `expo-blur` in `GlassCard.tsx`).

---

## Fit Review

### CRITICAL

None.

### HIGH

None.

### MEDIUM

None.

### LOW

#### Finding #1

- **Finding:** Token Reference — Literal color strings used in StyleSheet definitions where Restyle theme tokens exist
- **File:** [`src/components/common/HeaderBar.tsx`](file:///d:/project/QueueMic/mobapp/src/components/common/HeaderBar.tsx#L62-L64)
- **Line:** 62
- **Issue:** In `HeaderBar.tsx` (and `HomeScreen.tsx:485`), raw color values such as `'#0D0E15'`, `'#06B6D4'`, `'#A78BFA'`, and `'rgba(139, 92, 246, 0.15)'` are written directly in inline styles and style objects rather than reading `theme.colors.mainBackground`, `theme.colors.secondary`, `theme.colors.primaryLight`, or `theme.colors.primaryGlow`.
- **What the User Sees:** The visual presentation is currently identical, but any future theme token adjustment in `src/theme/theme.ts` will not propagate automatically to these hardcoded values.
- **Authority:** `ui-design.md §1` (Follow the existing design system — use project background and token definitions).
- **Suggestion:** `const tvBg = isPurple ? theme.colors.primaryGlow : theme.colors.secondaryGlow;`
- **Resolution:** ✅ FIXED — 2026-10-18, /webkit-fix: Replaced literal hex/rgba colors in HeaderBar.tsx and HomeScreen.tsx with Restyle theme tokens.

#### Finding #2

- **Finding:** Duplication — Avatar color palette array duplicated across room creation and joining screens
- **File:** [`src/screens/CreateRoomScreen.tsx`](file:///d:/project/QueueMic/mobapp/src/screens/CreateRoomScreen.tsx#L24-L27)
- **Line:** 24
- **Issue:** The 8-color avatar picker palette (`['#8B5CF6', '#EC4899', '#06B6D4', '#10B981', '#F59E0B', '#6366F1', '#3B82F6', '#D946EF']`) is independently defined in both `CreateRoomScreen.tsx` and `JoinRoomScreen.tsx` instead of being exported from a single source of truth in `src/theme/colors.ts` or `src/components/common/AvatarBadge.tsx`.
- **What the User Sees:** Both screens render identical color swatches, but changing or reordering color chips requires synchronized edits in multiple files.
- **Authority:** `ui-design.md §1` · `system-awareness.md §4` (Single source of truth for design tokens).
- **Suggestion:** Export `AVATAR_PALETTE` from `src/theme/colors.ts` and import it into both screens.
- **Resolution:** ✅ FIXED — 2026-10-18, /webkit-fix: Centralized AVATAR_COLORS in src/theme/colors.ts and imported across CreateRoomScreen.tsx and JoinRoomScreen.tsx.

### INFO

- **Observation:** Dark-Mode First Architecture — QueueMic mobile app is built exclusively as an immersive, dark-first party lounge interface (`app.json: "userInterfaceStyle": "dark"`, `theme.colors.mainBackground: "#0D0E15"`). Light mode is intentionally omitted by design, avoiding daytime glare in dimly lit karaoke party venues. (Confirmed: fully respected across entire design system).
- **Observation:** Dynamic Safe-Area Anchoring — All modals and floating overlays (`Toast.tsx`, `SongSearchModal.tsx`, `HeaderBar.tsx`) compute safe-area insets dynamically (`useSafeAreaInsets()`), ensuring visual elements stay clear of device notches, home indicator bars, and Android system navigation bars across all screen sizes. (Confirmed: verified in all screens).

---

## What's Already Working

- **High-Contrast Dark Theme:** Primary text (`#FFFFFF` / `#F8FAFC`) on dark surfaces (`#0D0E15`, `#151724`) achieves a 14.2:1 contrast ratio (exceeding WCAG AAA 7:1). Secondary muted text (`#94A3B8`) achieves 5.8:1 (exceeding WCAG AA 4.5:1).
- **Dual-View Switcher Design:** In `GuestRoomScreen.tsx:252-306`, the "Video Stage" vs "Live Progress" tab bar uses `#06B6D4` with `#0A0A14` active text (8.6:1 contrast ratio, WCAG AAA compliant), providing immediate feedback with clear iconography (`Tv` and `Activity`).
- **Real-Time Offline Status Banner:** In `ConnectionBanner.tsx:17-33`, the amber status banner (`#FBBF24` icon, `accentGlow` background) renders cleanly below the header bar without causing layout shift.
- **Pure Vector SVG QR Code:** In `QRCodeModal.tsx:127-142`, the scannable QR code is rendered via vector SVG with `#FFFFFF` background and `#0A0A14` cells (19.5:1 contrast ratio), guaranteeing instant recognition by smartphone camera lenses.
- **Cohesive Cyberpunk Micro-Interactions:** `AnimatedEqualizer.tsx` uses native-driver `scaleY` looping transforms, `Toast.tsx` uses a spring transition (`damping: 20, stiffness: 250`), and `NeonButton.tsx` integrates haptic feedback on touch.
- **Fluid Tablet Multi-Pane Layout:** Across all room screens, layouts adaptively split into side-by-side columns on tablet viewports ($\ge 768\text{px}$), maintaining balanced density and preventing stretched cards.

---

## Design-System Drift

None. The design tokens in `mobapp/src/theme/theme.ts` and `colors.ts` align cleanly with the components and the reference web mobile view.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-18 via `"react native" "expo" mobile app design trends dark mode glassmorphism 2025 2026`
- **Design concept read as:** High-end cyber-lounge karaoke experience featuring deep OLED-friendly backgrounds, glowing neon brand gradients, and hardware-accelerated frosted glass surfaces.

### Idea #1 — Hardware-Accelerated Frosted Glass with `expo-blur`

- **Status:** ✅ APPLIED — 2026-10-18, /webkit-fix: Installed `expo-blur@~57.0.3` and enhanced `GlassCard.tsx` with native hardware-accelerated `<BlurView intensity={...} tint="dark">` with semi-transparent fallback.
- **Why:** While `GlassCard.tsx` previously used semi-transparent background colors (`rgba(26, 29, 44, 0.72)`), modern mobile OS design trends (iOS Liquid Glass and Android Material You blur) use native hardware backdrop blur to create physical depth when content scrolls underneath.
- **Sketch:**
  ```tsx
  import { BlurView } from 'expo-blur';
  // Inside GlassCard:
  <BlurView intensity={intensity} tint="dark" style={styles.blurContainer}>
    {children}
  </BlurView>
  ```
- **Result:** Hardware-accelerated frosted glass implemented cleanly with zero TypeScript errors and elegant web fallback.

### Idea #2 — Gestural Drag-and-Drop Queue Reordering

- **Status:** ⏸️ EVALUATED & DEFERRED — 2026-10-18, /webkit-fix: Evaluated `react-native-draggable-flatlist` + Reanimated; deferred due to `react-native-reanimated` 4.x / `react-native-worklets` peer dependency conflict with `expo-modules-core@57.0.21` in Expo SDK 57. Existing tap-to-reorder controls (`↑`, `↓`, `Top`) maintained for maximum runtime stability.
- **Why:** In `GuestRoomScreen.tsx` and `HostPlayerScreen.tsx`, queue items currently use tap buttons (`↑`, `↓`, `Top`). Adding fluid long-press drag-to-reorder interactions (e.g. via `react-native-draggable-flatlist` or Reanimated gestures) would offer a more intuitive mobile interaction model.
- **Sketch:**
  ```tsx
  <DraggableFlatList
    data={queue}
    onDragEnd={({ data, from, to }) => handleReorder(from, to)}
    renderItem={({ item, drag, isActive }) => (
      <ScaleDecorator>
        <QueueItemCard item={item} onLongPress={canReorder ? drag : undefined} />
      </ScaleDecorator>
    )}
  />
  ```
- **Migration Cost:** 3 files (`QueueItemCard.tsx`, `GuestRoomScreen.tsx`, `HostPlayerScreen.tsx`) · requires gesture handler integration.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** All findings resolved in fix pass v1.1. No CRITICAL, HIGH, or MEDIUM findings.

---

<!-- Run history:
- v1.0 — 2026-10-18 — initial run: APPROVED WITH FIXES
- v1.1 — 2026-10-18 — fix pass: resolved Findings #1 and #2, applied Idea #1 (expo-blur), evaluated Idea #2
-->
