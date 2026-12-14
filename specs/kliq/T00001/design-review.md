# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Branch | `T00001` in `webapp/` (base `5868cf5`), working tree incl. uncommitted 2026-10-28 work |
| Project | kliq: React 19 + Tailwind CSS 4 (`react`, `react-dom`, `react-router-dom`, `@tailwindcss/vite` in `webapp/package.json`); the (React) rule set applies (spec A-02) |
| Portal | N/A: the project has no portals (`ui-design.md` §3–§4 not applied) |
| Scope | Visual files in the branch diff, 15 files: `index.html`, `src/index.css`, `src/components/ui/{Button,Input,Alert}.tsx`, `src/module/auth/guards/LoadingScreen.tsx`, `src/module/auth/pages/{LoginPage,RegisterPage}.tsx`, `src/module/home/pages/HomePage.tsx`, `src/module/home/components/{Home,Explore,Messages,Parties,Settings}View.tsx`, `src/module/home/components/ProfileFooter.tsx` (new since v1) |
| Design Sources Read | `.agents/rules/conditional/ui-design.md` §1; `.agents/rules/conditional/frontend-react.md` §2; `webapp/src/index.css:1-54` (`light-dark()` tokens at :11-23, accent text tokens at :25-27, `color-scheme` at :35-41, `@layer base` at :44-54); the `src/components/ui/` barrel; `.agents/workspace/guides/kliq/assets/logos/BRAND_GUIDELINES.md:25-31`; Tailwind 4 palette values from `node_modules/tailwindcss/theme.css`; `refactor.md` v1 |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-10-28 |
| Review Run | v2.1 — fix pass 2026-10-28 by /webkit-fix: Finding #8 fixed; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED WITH COMMENTS (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-10-28): Finding #8 fixed by /webkit-fix and confirmed by its own scenario (regression test plus the Chrome AA audit). MEDIUM #9 stays open; it was not named.

The shell now fits the system:

- one `light-dark()` token per value;
- accent text on its own tokens;
- motion that respects reduced-motion settings;
- no AA failure anywhere except one label.

That label is the amber "Host 👑" chip in Messages and Parties, at 4.15:1 in light mode (HIGH). It is the one AA failure left, and the only thing blocking. The six small chips and badges written with `py-0.2` get no vertical padding, because Tailwind v4 has no such step (MEDIUM). All seven v1 fixes still hold. The browser floor that `light-dark()` introduces needs a spec decision (INFO).

---

## Fit Review

### CRITICAL

None.

### HIGH

#### Finding #8

- **Finding:** Contrast: the amber "Host 👑" chip misses AA in light mode
- **File:** [`webapp/src/module/home/components/MessagesView.tsx`](../../../../webapp/src/module/home/components/MessagesView.tsx#L74)
- **Line:** `MessagesView.tsx:74`, `PartiesView.tsx:273`
- **Issue:** `text-amber-700` on `bg-amber-500/20` over the chat surface measures 4.15:1 for 10 px bold text (needs 4.5:1). The `dark:text-amber-300` half measures 9.13:1. v1 #4 moved the other status chips on tints to the 800 shade; this chip was not part of that finding.
- **What the User Sees:** Light mode only, in the Messages chat and the Parties chat: the "Host" label on the host's message is faint orange on pale amber.
- **Authority:** WCAG 2.x AA 1.4.3; measured in Chrome with the same compositing as the v1 audit (`THRESHOLD=AA`: this is the only failure across 14 page and view states in both schemes)
- **Recommended Fix:** `text-amber-700 dark:text-amber-300` → `text-amber-800 dark:text-amber-300` in both files (5.85:1 light, measured; dark unchanged at 9.13:1). Apply this together with Finding #9, which touches the same class strings.
- **Resolution:** ✅ FIXED — 2026-10-28, /webkit-fix: `text-amber-700` → `text-amber-800` on the chip (`MessagesView.tsx:74`, `PartiesView.tsx:273`); dark `amber-300` unchanged. Test: `webapp/src/module/home/components/designFit.test.ts` "v2 #8 amber chip text on its tint" (failed before on both files, passes now). Chrome AA audit (`THRESHOLD=AA`): 0 failures in all 14 page and view states, both schemes; the chip measures 5.85:1 light, 9.13:1 dark.

### MEDIUM

#### Finding #9

- **Finding:** Spacing: `py-0.2` is not a Tailwind v4 step and generates no CSS
- **File:** [`webapp/src/module/home/components/ProfileFooter.tsx`](../../../../webapp/src/module/home/components/ProfileFooter.tsx#L37)
- **Line:** 6 uses:
  - `ProfileFooter.tsx:37` (Admin badge)
  - `HomePage.tsx:373` (unread count)
  - `MessagesView.tsx:74, 79` (Host and Staff chips)
  - `PartiesView.tsx:273, 278` (Host and Staff chips)
- **Issue:** Tailwind v4 spacing utilities take multiples of 0.25, so `py-0.2` matches nothing. Chrome computes `padding-top/bottom: 0px` on these elements, while sibling chips using `py-0.5` get 2 px (measured on Messages).
- **What the User Sees:** All modes and widths. The "ADMIN" badge in the profile footer, the "6" unread pill, and the "Host 👑" and "Staff" chips are 13 px tall with their text touching the top and bottom border, tighter than the neighbouring chips.
- **Authority:** the spacing scale `py-0.5` used by the sibling chips: `ExploreView.tsx` ×2, `HomeView.tsx` ×6, `MessagesView.tsx` ×1, `PartiesView.tsx` ×2, `SettingsView.tsx` ×2 (inferred from 5 sibling files); `ui-design.md` §1 ("Never invent a styling pattern")
- **Recommendation:** `py-0.2` → `py-0.5` at all six lines.
- **Resolution:** Open

### LOW

None.

### INFO

- **Specification clarification required: browser floor.** `index.css:11-27` hold every neutral and accent-text token as `light-dark()`, which needs Chrome 123+, Safari 17.5+ or Firefox 120+. Tailwind v4 itself runs on Chrome 111+ and Safari/iOS 16.4+, and its build step leaves `light-dark()` inside custom properties unchanged (`refactor.md` §5). In Chrome 111–122 and Safari/iOS 16.4–17.4 every token is invalid: transparent backgrounds and black default text, so the dark art panels show dark text on dark (CRITICAL there, if those browsers are supported). The spec names no supported browsers, so whether this is a defect is a requirement decision for `/webkit-specify`. If the floor stays at Tailwind's, Idea #3 below is the smallest remedy.
- **Observation:** `color-scheme: light dark` (`index.css:35-37`) also makes browser-drawn parts (Firefox scrollbars, autofill, the insides of native controls) follow dark mode. The shell has no native `select`, checkbox, radio, range or date control. Chrome's scrollbars use the custom `::-webkit-scrollbar` styles (`index.css:56-69`). Not checked in Firefox or Safari (harness is Chrome only).
- **Observation:** v1 fixes re-checked. #1: light muted `#475569` at `index.css:17`, theme test passes. #2–#5, #7: `designFit.test.ts` passes, AA audit 0 failures for those elements in either scheme. #3's classes are now the `kliq-accent-*` tokens (refactor v1). #6: `<main>` 305 px at 375 px and 458 px at 768 px on Messages and Parties, both asides hidden at 375 px, Log out visible at every width.
- **Observation:** Reduced motion, rendered: with `prefers-reduced-motion: reduce`, the LIVE pulse and ping, the floating reactions, the sync-toast bounce and the hover and press scaling all stop. `animate-spin` stays. Without the preference every computed style matches the pre-refactor baseline (`refactor.md` §5).
- **Observation:** `HomePage.tsx:581` sets `text-amber-600 dark:text-amber-400` on a span holding only 👑. Emoji render in their own colours, so the classes have no visible effect.
- **Observation:** `HomePage.tsx:686` `animate-in fade-in`: no installed plugin defines these, so the admin dialog appears without the intended fade. There is no visible defect, only an absent effect.
- **Pre-existing (carried from v1):** the mock views' `<div role="presentation" tabIndex={0} onClick>` controls (spec v1.1 §4 defers their keyboard pass); three justified inline `style={{…}}` values (`HomePage.tsx:564`, `PartiesView.tsx:148, 174`); room grids on the rule's `grid-cols-1 md:grid-cols-2 lg:grid-cols-3` shape.
- **Not reviewed:** `src/App.css` (Vite scaffold, imported nowhere). The contrast audit skips emoji-only text and text on images, and estimates gradient backgrounds as the mean of their stops.

---

## What's Already Working

- `src/index.css:11-23`: each neutral token is declared once as `light-dark(<light>, <dark>)` and resolved by `color-scheme`. `.kliq-dark-scope` (`:39-41`) is a single `color-scheme: dark`, and the dark art panels stay dark in light mode with readable text (audit: 0 failures, both schemes).
- `src/index.css:25-27`: violet text has two tokens, `--color-kliq-accent-text` (on surfaces) and `--color-kliq-accent-on-tint` (on `kliq-violet/20`), holding the brand's `#7C3AED` / `#A78BFA` and Tailwind's `violet-700`. All 10 uses read from them.
- `src/components/ui/Button.tsx:19`: the house micro-transition is kept as `motion-safe:hover:scale-[1.01]`. A disabled button stays still (`disabled:hover:scale-100`, measured scale 1).
- `src/module/home/components/ProfileFooter.tsx:15`: the new footer is built from tokens (`bg-kliq-base`, `border-kliq-border`, `text-kliq-muted`) and the `ui` `Button`, and is reused in the sidebar and below `md`.
- `src/module/auth/pages/LoginPage.tsx`, `RegisterPage.tsx`, `src/components/ui/{Input,Alert}.tsx`: tokens and the `ui` barrel only, with 0 AA failures in either scheme.
- `src/module/auth/guards/LoadingScreen.tsx`: reused as every lazy page's `Suspense` fallback.

---

## Design-System Drift

- `.agents/workspace/guides/kliq/assets/logos/BRAND_GUIDELINES.md:25, 29` (Electric Violet `#7C3AED` for primary accents; Midnight Slate `#080A12` background) vs `webapp/src/index.css:15, 28` (`--color-kliq-violet` and `--color-brand` at `#8B5CF6`) and `:10` (dark base `#0F1117`). Accent text now uses the brand values (`index.css:26-27`); the fill tokens and the base do not. One owner decision: move the tokens to the brand values, or update the brand document.
- `.agents/rules/conditional/ui-design.md:11` ("every color class has its `dark:` counterpart") vs `webapp/src/index.css:11-27, 35-41`. The token utilities switch through `light-dark()` and `color-scheme`, so they need no `dark:` partner. The rule's wording should accept a scheme-aware token as the counterpart.
- `.agents/rules/conditional/ui-design.md:12` (`transition duration-200 hover:scale-[1.01]`) vs `webapp/src/components/ui/Button.tsx:19` (`motion-safe:hover:scale-[1.01]`). It is the same micro-transition for every user who has not asked for reduced motion. The rule should name the `motion-safe:` form.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-28.
  - Today's searches: "semantic status color tokens badge on tint WCAG AA light-dark() design tokens 2026" and "CSS light-dark() browser support fallback older Safari custom properties @supports".
  - Idea #1 is carried from v1 and its searches (same date).
  - Sources are mostly design-system documentation and practitioner posts; medium confidence:
    - [MDN: light-dark()](https://developer.mozilla.org/docs/Web/CSS/color_value/light-dark)
    - [Dave Rupert: light-dark() experiment](https://daverupert.com/2024/05/light-dark-experiment/)
    - [Kumo colors](https://1792668d-kumo-docs.design-engineering.workers.dev/colors)
    - [Web Awesome color tokens](https://govfresh.com/assets/web-awesome/skills/webawesome/references/tokens/color.html)
    - [Atlassian color system](https://Atlassian.design/foundations/color-new)
    - [Zen colour palette](https://learn.aguidetocloud.com/zen-system/colours/)
    - [modern-css: dark mode colors without duplicating values](https://modern-css.com/dark-mode-colors-without-duplicating-values)
- **Design concept read as:** a night-mode social watch-party space. The stage (player and chat) leads, presence and status labels sit beside it, and small live-status text must stay legible.
- **v1 ideas:** #1 (`light-dark()`) and #4 (reduced motion) are applied. #3 is applied as two exact-value tokens rather than OKLCH notation (`refactor.md` §7). #2 was deferred by the user and is carried as Idea #1.

### Idea #1: Rail → drawer app shell (carried from v1 #2)

- **Why:** below `md` the channel list is hidden, not reachable. A slide-out drawer keeps the stage primary and the channels one tap away.
- **Sketch:** `<aside className="fixed inset-y-0 left-[70px] z-30 w-60 -translate-x-full motion-safe:transition-transform duration-200 data-[open=true]:translate-x-0 md:static md:translate-x-0">`, with the rail's Home icon toggling `data-open`
- **Migration Cost:** 1 file (`HomePage.tsx`) plus one state flag; incremental.

### Idea #2: Status "on-tint" tokens beside the accent ones

- **Why:** Finding #8 is the third time a status chip has needed its shade patched by hand (v1 #4). Design systems that pair each tint with a tested "on-tint" text token make AA the default for the next chip, as the accent tokens already do.
- **Sketch:** `@theme { --color-kliq-warning-on-tint: light-dark(var(--color-amber-800), var(--color-amber-300)); --color-kliq-success-on-tint: light-dark(var(--color-emerald-800), var(--color-emerald-300)); --color-kliq-danger-on-tint: light-dark(var(--color-rose-800), var(--color-rose-300)); }`, used as `bg-amber-500/20 text-kliq-warning-on-tint`. Inside `.kliq-dark-scope` these resolve to the dark value; none of today's chips sit there.
- **Migration Cost:** `index.css` plus 5 class strings (`MessagesView.tsx:74`, `PartiesView.tsx:38, 273`, `SettingsView.tsx:86`, `HomePage.tsx:373`); additive; incremental.

### Idea #3: A dark-only fallback for browsers without `light-dark()`

- **Why:** this is the cheapest answer if the spec keeps Tailwind's browser floor (see INFO). Browsers without `light-dark()` get one value per token, the dark theme, instead of no colours at all. Newer browsers keep both schemes.
- **Sketch:** `@supports not (color: light-dark(#000, #fff)) { :root { --color-kliq-base: #0F1117; --color-kliq-surface: #161922; /* … one dark value per token */ } }`
- **Migration Cost:** 1 file (`index.css`), about 15 lines; additive; one step.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings open (Finding #8 closed in fix pass v2.1). Optional: MEDIUM #9 (`py-0.2` → `py-0.5`).

<!-- Run history -->
- v1 — 2026-10-28 — initial: 6 HIGH, 1 MEDIUM; 2 drift notes; 4 enhancement ideas — CHANGES REQUIRED
- v1.1 — 2026-10-28 — fix pass by /webkit-fix: Findings #1–#7 fixed — APPROVED (after fix pass v1.1)
- v2 — 2026-10-28 — full re-review after refactor v1: 1 HIGH (#8), 1 MEDIUM (#9); 3 drift notes; 3 enhancement ideas — CHANGES REQUIRED
