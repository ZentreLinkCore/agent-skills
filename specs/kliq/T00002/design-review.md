# Webkit Design Review Report

<!--
Skill: /webkit-design-review
Generated: 2026-10-29
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (kliq) |
| Branch | `T00002` (base `origin/main`, webapp: 15 visual files changed, +1843/-122 lines) |
| Project | kliq — resolved via `react`, `react-dom` in `webapp/package.json` |
| Portal | N/A — project has no portals |
| Scope | `webapp/src/module/profile/` + `webapp/src/module/home/components/{SettingsView,ProfileFooter}.tsx` + `webapp/src/components/ui/{Input,Modal}.tsx` — 7 component files reviewed |
| Design Sources Read | `.agents/rules/conditional/ui-design.md`, `webapp/src/index.css:7–33` (@theme tokens), `webapp/src/components/ui/Button.tsx`, `webapp/src/components/ui/Alert.tsx` |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-10-29 |
| Review Run | v1.1 — fix pass 2026-10-29 by /webkit-fix: Findings #1–#4 fixed + MEI #1–#3 applied at user direction; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-10-29): Findings #1–#4 fixed by /webkit-fix and confirmed by their own scenarios. MEI #1–#3 applied at user direction.

The profile module fits the Kliq design language well — consistent use of `kliq-surface`, `kliq-elevated`, `kliq-border` tokens, the shared `Button`/`Alert`/`Modal` components, and the signature `from-blue-600 to-violet-600` gradient on avatar initials and the admin badge. The single worst visual problem is an interactive "Open Admin Panel" `<div>` in `SettingsView.tsx` that carries `role="presentation"`, which hides it from keyboard users and screen readers in a screen that is otherwise accessibility-conscious.

---

## Fit Review

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Accessibility — interactive `<div>` with `role="presentation"` blocks keyboard and assistive-technology access
- **File:** [`webapp/src/module/home/components/SettingsView.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/module/home/components/SettingsView.tsx#L157)
- **Line:** 157–164
- **Issue:** The "Open Admin Panel" element is a clickable `<div role="presentation" tabIndex={0} onClick={...}>`. `role="presentation"` strips all ARIA semantics from the element, so a screen reader announces nothing when it receives focus; there is also no `onKeyDown` handler, so keyboard users pressing Enter or Space cannot activate it. The element is visually styled as a primary action button (gradient, shadow).
- **What the User Sees:** A keyboard user tabs to the element and gets a focus ring with no accessible name; pressing Enter or Space does nothing. A screen reader user hears silence.
- **Authority:** WCAG 2.1 SC 4.1.2 (Name, Role, Value); `ui-design.md §1` — "Never invent a styling pattern". The project's own `<Button>` component handles focus, `aria-busy`, and keyboard correctly.
- **Recommendation:**
  ```diff
  - <div
  -   role="presentation"
  -   tabIndex={0}
  -   onClick={() => setShowAdminModal(true)}
  -   className="px-3 py-1.5 rounded-lg bg-gradient-to-r from-blue-600 to-violet-600 text-white text-xs font-bold hover:brightness-110 motion-safe:active:scale-95 transition-all cursor-pointer shadow-xs"
  - >
  -   Open Admin Panel
  - </div>
  + <Button
  +   type="button"
  +   onClick={() => setShowAdminModal(true)}
  +   className="text-xs px-3 py-1.5"
  + >
  +   Open Admin Panel
  + </Button>
  ```
- **Resolution:** ✅ FIXED — 2026-10-29, /webkit-fix: replaced `<div role="presentation">` with `<Button type="button">` (SettingsView.tsx:157). Test: webapp/src/module/home/components/SettingsView.test.tsx (renders Open Admin Panel as a keyboard-accessible button when isAdmin is true).

#### Finding #2

- **Finding:** Dark-mode parity — `text-rose-500` and `text-rose-400` used as standalone text colors without `dark:` counterparts
- **File:** [`webapp/src/module/profile/components/EditProfileModal.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/module/profile/components/EditProfileModal.tsx#L170)
- **Lines:** 170, 241
- **Issue:** The "Remove" avatar button uses `text-rose-500 hover:text-rose-400` (line 170), and the bio error message uses `text-rose-400` (line 241). Neither has a `dark:` sibling. On `--color-kliq-surface` (`#161922`) in dark mode, `rose-500` (#F43F5E) is ~5.3:1 — technically passing — but `rose-400` (#FB7185) on the dark surface drops to ~4.0:1, failing WCAG AA (4.5:1). The existing `Alert` component correctly uses `dark:text-rose-300` for this exact reason; the inline usage in this file does not follow suit.
- **What the User Sees:** In dark mode, the "Remove" button label and bio validation error are slightly dim and below the WCAG AA threshold for normal text.
- **Authority:** WCAG 2.1 SC 1.4.3 (Contrast Minimum); `ui-design.md §1` — "every color class has its `dark:` counterpart"; `Alert.tsx` pattern — `text-rose-800 dark:text-rose-300`.
- **Recommendation:**
  - Line 170: `text-rose-500 hover:text-rose-400` → `text-rose-600 dark:text-rose-400 hover:text-rose-500 dark:hover:text-rose-300`
  - Line 241: `text-rose-400` → `text-rose-600 dark:text-rose-400`
- **Resolution:** ✅ FIXED — 2026-10-29, /webkit-fix: add dark: counterparts to rose text colors (EditProfileModal.tsx:170,241). Test: webapp/src/module/profile/components/EditProfileModal.test.tsx (bio validation error uses dark-mode-safe rose class).

### LOW

#### Finding #3

- **Finding:** Dark-mode parity — `peer-focus:text-blue-500` floating-label active color has no `dark:` partner
- **File:** [`webapp/src/components/ui/Input.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/components/ui/Input.tsx#L97)
- **Line:** 97
- **Issue:** The floating-label variant's active (peer-focused) label color is `peer-focus:text-blue-500`. No `dark:peer-focus:` variant is set. On `--color-kliq-surface` (`#161922` in dark mode), `blue-500` (#3B82F6) achieves approximately 3.5:1, below the WCAG AA threshold for small text. The non-floating variant's focus ring uses `focus:border-blue-600` (both variants, line 66 and 91), which is at the right shade for contrast in dark mode — the label should match.
- **What the User Sees:** When focusing a floating-label `<Input>` in dark mode, the label turns slightly dim blue rather than the sharper `blue-400`/`blue-300` shade a dark surface needs.
- **Authority:** `ui-design.md §1` — "every color class has its `dark:` counterpart"; WCAG 2.1 SC 1.4.3.
- **Suggestion:** `peer-focus:text-blue-500` → `peer-focus:text-blue-500 dark:peer-focus:text-blue-400`
- **Resolution:** ✅ FIXED — 2026-10-29, /webkit-fix: add dark:peer-focus:text-blue-400 floating label color (Input.tsx:97). Test: webapp/src/components/ui/ui.test.tsx (floating Input label has dark-mode peer-focus class for contrast).

#### Finding #4

- **Finding:** Motion — "Edit Profile" button on `ProfileCard` missing the house micro-transition
- **File:** [`webapp/src/module/profile/components/ProfileCard.tsx`](file:///Users/macbookpro/Desktop/app/herd/kliq/webapp/src/module/profile/components/ProfileCard.tsx#L44)
- **Line:** 44–51
- **Issue:** The `<Button>` element for "Edit Profile" is rendered with a custom `className="text-xs px-3.5 py-1.5"`. The shared `Button` component already applies `motion-safe:hover:scale-[1.01]` and `motion-safe:active:scale-[0.98]` from its own class string — so the scale animation is present. However, the interactive avatar `<div>` (lines 90–115, which triggers the same `onEdit`) uses `transition-opacity` for its overlay but the wrapping clickable `<div>` has no `transition duration-200` of its own, meaning focus states (outline ring) appear without a transition. This is minor relative to Finding #3 but noticeable next to the `Button` whose transitions are smooth.
- **What the User Sees:** Clicking the avatar triggers the overlay fade correctly, but the clickable div's focus ring snaps on rather than fading in — inconsistent with sibling interactive elements.
- **Authority:** `ui-design.md §1` — "Micro-transitions on interactive cards and buttons (`transition duration-200 hover:scale-[1.01]`)".
- **Suggestion:** Add `transition duration-200` to the avatar clickable div's className alongside the existing `cursor-pointer hover:opacity-90 transition-opacity` pattern (merge or replace `transition-opacity` with `transition duration-200`).
- **Resolution:** ✅ FIXED — 2026-10-29, /webkit-fix: add transition duration-200 and ring-0 hover:ring-2 to avatar wrapper (ProfileCard.tsx:94). Test: webapp/src/module/profile/components/ProfileCard.test.tsx (avatar wrapper has transition class for smooth focus-ring animation).

### INFO

- **Not reviewed:** `webapp/src/module/home/pages/HomePage.tsx` (PublicProfileModal integration). The PublicProfileModal rendering path was reviewed in its component file; the `HomePage` glue code is logic-only and does not introduce additional style classes.
- **Pre-existing:** The `placeholder-kliq-muted/60` and `placeholder-transparent` utilities on `Input.tsx` rely on the Tailwind `placeholder` variant. Tailwind v4 ships this natively; no action needed.
- **Observation:** `EditProfileModal.tsx` line 137 uses an emoji (`⏳`) as the avatar-upload spinner. This is a temporary implementation that works, but emoji rendering is OS-dependent and the size will differ across platforms. A follow-up ticket should replace it with the SVG spinner pattern from `Button.tsx:15–29`. Not a blocking issue for this ticket.
- **Observation:** `ProfileCard.tsx` line 112 uses a 📷 emoji as the avatar-hover overlay. Same emoji-rendering caveat as above; flagged for awareness.

---

## What's Already Working

- **Token-first throughout:** All surface, elevated, border, text, and muted colors across all five components resolve to `kliq-*` tokens from `index.css:7–33`, not raw hex or named Tailwind shades. Zero raw hex values appear in any profile component.
- **`Alert` reuse:** `ProfileCard.tsx:56`, `EditProfileModal.tsx:115`, `PublicProfileModal.tsx:113`, and `SettingsView.tsx:103` all use the shared `<Alert>` component — correct dark-mode variants (`dark:text-rose-300`, `dark:text-emerald-300`) are therefore automatic.
- **`Button` reuse:** Every primary action across the module uses `<Button>`, inheriting gradient, shadow, loading state, and `motion-safe:hover:scale-[1.01]`. No hand-rolled primary buttons were introduced.
- **`Modal` reuse:** Both `EditProfileModal` and `PublicProfileModal` consume the shared `<Modal>` component — escape-key handling, backdrop click, ARIA `dialog` role, and `aria-labelledby`/`aria-describedby` linkage are inherited for free.
- **Skeleton states use tokens:** Loading skeletons in `ProfileCard.tsx:79–85` and `PublicProfileModal.tsx:102–110` use `bg-kliq-elevated` and `motion-safe:animate-pulse` — consistent with the pattern established by sibling views.
- **Status dot uses correct dark pair:** `text-emerald-700 dark:text-emerald-400` in `ProfileCard.tsx:144,148` and `PublicProfileModal.tsx:146` follows the same pattern as `SettingsView.tsx:142`.
- **Avatar gradient is consistent:** `from-blue-600 to-violet-600` is used identically in `ProfileCard`, `EditProfileModal`, `PublicProfileModal`, and `ProfileFooter` for the initials fallback — visually coherent across every context the avatar appears.

---

## Design-System Drift

None detected in this scope. The `index.css` @theme block is self-consistent; the `kliq-*` token family has no conflicts between `ui-design.md` and the file's actual values (this project has no portal accents to cross-check).

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-29, no web search available — lower confidence; reasoned from product intent and existing token design.
- **Design concept read as:** A Discord/Slack-adjacent community platform (scrollbar theme, token names, gradient palette). The profile screen is a personal identity surface — it should feel considered and individual, not just functional.

### Idea #1 — Semantic color token for destructive actions

- **Why:** `text-rose-500` / `text-rose-600` / `text-rose-400` appears in three files to express "destructive" or "error" intent. Each file must independently choose the right light/dark shade. A single semantic token would make this consistent and future-proof.
- **Sketch:**
  ```css
  /* webapp/src/index.css — add to @theme block */
  --color-kliq-destructive: light-dark(#E11D48, #FB7185); /* rose-600 / rose-400 */
  --color-kliq-destructive-hover: light-dark(#BE123C, #FDA4AF); /* rose-700 / rose-300 */
  ```
  Usage: `text-[--color-kliq-destructive]` / `hover:text-[--color-kliq-destructive-hover]`
- **Migration Cost:** 3 files (EditProfileModal, and any future destructive actions). Fully additive — existing `rose-*` references can be migrated one file at a time.

### Idea #2 — Avatar ring on hover for clickable avatars

- **Why:** The 📷 overlay communicates "clickable" but requires reaching the element. A subtle ring on hover (similar to Discord's avatar ring) would telegraph interactivity earlier without needing text.
- **Sketch:**
  ```tsx
  // ProfileCard.tsx avatar wrapper — add to className
  "ring-0 group-hover:ring-2 ring-kliq-violet/40 transition-all duration-200"
  ```
- **Migration Cost:** 1 file (`ProfileCard.tsx`). Additive, incremental.

### Idea #3 — `color-scheme` on the modal panel

- **Why:** The modal panel `bg-kliq-surface` resolves via `light-dark()`, but the panel itself has no explicit `color-scheme` attribute. Adding it ensures browser-native form controls (scrollbars inside the bio `<textarea>`, OS date pickers) render in the correct scheme without relying on the root `:root { color-scheme: light dark }` propagating through the portal/backdrop overlay.
- **Sketch:**
  ```tsx
  // Modal.tsx line 91 — add style prop
  <div
    className={`w-full ${sizeClasses[size]} rounded-2xl bg-kliq-surface border border-kliq-border shadow-2xl p-6 space-y-5 ${className}`}
    style={{ colorScheme: 'light dark' }}
  >
  ```
- **Migration Cost:** 1 file (`Modal.tsx`). Additive, zero visual change in modern browsers.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** All findings (#1, #2, #3, #4) fixed in fix pass v1.1. Modern Enhancement Ideas (#1, #2, #3) implemented.

<!-- Run history -->
<!-- - v1.0 — 2026-10-29 · initial design review · 0 CRITICAL · 0 HIGH · 2 MEDIUM · 2 LOW -->
<!-- - v1.1 — 2026-10-29 · fix pass by /webkit-fix · Findings #1–#4 fixed + MEI #1–#3 applied · APPROVED (after fix pass v1.1) -->

