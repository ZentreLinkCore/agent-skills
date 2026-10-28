# Webkit Refactor Record

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq, React 19 web app + Laravel API) |
| Branch | T00001 |
| Refactor Goal | Apply design-review v1 Modern Enhancement Ideas #1 (`light-dark()` single-declaration tokens), #3 (violet accent text as a token pair) and #4 (`motion-safe:` guards), keeping every computed style the same for users without reduced motion |
| Source | User request after `/webkit-fix T00001 --design-review`: "Refactor #1, #3, #4 now"; idea #2 (drawer) deferred to a later ticket |
| Refactor Date | 2026-10-28 |
| Refactor Run | v1 — initial |

---

## 1. Summary

### Refactor Status

⚠ PRESERVED WITH UNVERIFIED AREAS

### Summary

Each neutral theme token is now one `light-dark()` declaration resolved by `color-scheme`. Before, the palette was written three times (dark `:root` values, a light media block, and `.kliq-dark-scope` re-declarations). The two violet text class pairs became two tokens. Decorative motion in the Home shell and `Button` now runs only without `prefers-reduced-motion`. In Chrome every computed colour, border, shadow, gradient, animation and transition is identical before and after, in light and dark, on every page and view. Two things are not covered by that proof, both listed in §5:

- `light-dark()` raises the browser floor, a known change;
- browser-drawn parts in Firefox and Safari were not checked.

---

## 2. Scope

- **In scope:** `webapp/src/index.css` (theme tokens), the violet text and motion classes in `HomePage.tsx` and the five Home views, the hover / press scale in `components/ui/Button.tsx`, and the theme and design-fit tests that pin these.
- **Out of scope:** idea #2 (responsive drawer), the amber "Host 👑" chip contrast (`task.md` §4, for the next design review), backend, routes and API. Details in §7.

---

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `index.css`: dark values in a `:root --kliq-dark-*` block, light values in `@media (prefers-color-scheme: light) { :root {…} }`, and 11 re-declarations in `.kliq-dark-scope` | `index.css:11-23`: one `--color-kliq-<name>: light-dark(<light>, <dark>)` per neutral token; `:root { color-scheme: light dark }` and `.kliq-dark-scope { color-scheme: dark }` (`index.css:35-41`) | design-review v1 Idea #1; one source per value (system-awareness.md §4) |
| `text-[#7C3AED] dark:text-[#A78BFA]` (6 uses: `HomeView.tsx` ×3, `MessagesView.tsx`, `PartiesView.tsx`, `HomePage.tsx`) | `text-kliq-accent-text` → `--color-kliq-accent-text: light-dark(#7C3AED, #A78BFA)` (`index.css:26`) | design-review v1 Idea #3; tokens over raw hex (ui-design.md §1) |
| `text-violet-700 dark:text-[#A78BFA]` on `kliq-violet/20` tints (4 uses: `MessagesView.tsx`, `PartiesView.tsx`, `SettingsView.tsx` ×2) | `text-kliq-accent-on-tint` → `--color-kliq-accent-on-tint: light-dark(var(--color-violet-700), #A78BFA)` (`index.css:27`) | Same; holds Tailwind's own `violet-700` so the light value stays exact |
| Bare `animate-pulse` (9), `animate-ping`, `animate-bounce` (sync toast), `animate-[bounce_2s_ease-out]` (floating reactions), `hover:scale-*` (6), `active:scale-*` (13) in the Home shell and `Button.tsx` | The same classes behind `motion-safe:` | design-review v1 Idea #4 ("a still stage" for reduced-motion users); Tailwind's built-in variant |

---

## 4. Duplication Removed

| Removed Copy | Replaced By | Coverage Check |
| --- | --- | --- |
| The light media block and the 11 `.kliq-dark-scope` token re-declarations in `index.css` | The `light-dark()` pair on each token plus `color-scheme` on `:root` / `.kliq-dark-scope` | Computed-style snapshot in Chrome, light and dark, `/login`, `/register` and the 5 Home views, 14 properties on every element: IDENTICAL to the baseline |
| 10 two-class violet text pairs across 5 files | 2 tokens | Same snapshot: IDENTICAL after the move |

---

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| Webapp tests | `npx vitest run` (in `webapp/`) | PASS 84/84 | PASS 92/92 (see note 1) |
| Typecheck | `npm run typecheck` | PASS | PASS |
| Lint | `npm run lint` | PASS | PASS |
| Changed-file build check | `node ../.agents/scripts/check-changed.mjs <files>` (in `webapp/`) | Not applicable: the script only checks files under `resources/`, and kliq's web app is `webapp/src/` | Not applicable, same reason. Every changed file was compiled by the running Vite dev server during the snapshot runs, and by `tsc -b` |
| Computed styles, no reduced-motion preference | scratchpad `style_snapshot.js` and `style_diff.js` (Chrome; light + dark; `/login`, `/register`, Home, Explore, Messages, Parties, Settings) | Baseline captured, determinism proved by a second identical run | IDENTICAL after Move A, Move B, Move C and the final state |
| Computed styles, `prefers-reduced-motion: reduce` | Same scripts with `MOTION=reduce` | Baseline captured | 38 differences, all `animation-name`: `pulse → none` (36) and `ping → none` (2). Intended (goal #4) |
| Interactions | scratchpad `motion_probe.js`, `disabled_probe.js` | (see the next cell) | No preference: Button hover `scale` 1.01, press 0.98, nav `hover:scale-105` 1.05, reaction hover 1.25; floating reaction, sync toast and LIVE dot animate (`bounce`, `bounce`, `ping`). These are the values of the original classes. Reduce: all `none`. A disabled `Button` that is hovered stays at scale 1 in both modes (`disabled:hover:scale-100` still wins) |
| Shipped CSS | Tailwind's own `optimize()` (Lightning CSS, targets Chrome 111, Safari/iOS 16.4, Firefox 128) run on the served CSS | — | `light-dark()` inside the custom properties is passed through unchanged, with no fallback emitted (see Behavior change 2) |
| Backend tests | `php artisan test` | Not run: no backend file touched | Not run: no backend file touched |

1. `theme.test.ts`: three tests asserted the removed mechanism (the light media block and the `.kliq-dark-scope` re-declarations). They were rewritten to assert the same properties against `light-dark()`: light secondary text at AA on every light surface, a light and dark value for every neutral token, each token declared once, and `color-scheme` on `:root` and `.kliq-dark-scope`. Eight tests were added:
   - one pins the accent token values (`theme.test.ts`);
   - seven, one per file, forbid unguarded motion classes in the shell and `Button` (`designFit.test.ts`).

   `designFit.test.ts` also forbids the old violet text pairs. The proof that behaviour held is the computed-style snapshot, not these source tests.

- **API payloads:** N/A. No endpoint was touched.
- **Behavior change:**
  1. **Reduced-motion users (the goal):** pulse, ping, bounce, floating reactions, and hover and press scaling no longer run. `animate-spin` (loading) is unchanged.
  2. **Raised browser floor (known; not restored):** `light-dark()` needs Chrome 123+, Safari 17.5+ or Firefox 120+. Tailwind v4 itself supports Chrome 111+ and Safari/iOS 16.4+, so Chrome 111–122 and Safari/iOS 16.4–17.4 now lose every neutral and accent-text token (invalid at computed-value time). There, backgrounds fall back to transparent and text to the browser default black, which leaves dark text on the dark art panels.
     - **How it is known:** compatibility data plus the shipped-CSS check above; it was not run in those browsers.
     - **Why it was not restored:** the only fallback is an `@supports not (color: light-dark(#000, #fff))` block that re-declares every token, which brings back the three-way palette Idea #1 removes. Idea #1 states this floor (design-review v1, Idea #1, Migration Cost).
     - **Decision for the user:** keep it and record a browser floor in the spec (it names none today), or revert Moves A and B.
  3. **Browser-drawn parts follow the scheme:** `color-scheme: light dark` on `:root` makes the browser draw its own parts dark in dark mode: Firefox scrollbars, autofill, and the insides of native controls. Before, no `color-scheme` was set, so they stayed light. In Chrome every element's computed colours are identical, and scrollbars use the custom `::-webkit-scrollbar` styles.
- **Unverified areas:**
  - Firefox and Safari were not run (only Chrome is available to the harness), so the browser-drawn parts in point 3 are unchecked there.
  - The sub-floor browsers in point 2 were not run.

---

## 6. Files Changed

- **Modified:**
  - `webapp/src/index.css`;
  - `webapp/src/components/ui/Button.tsx`;
  - `webapp/src/module/home/pages/HomePage.tsx`;
  - the five views in `webapp/src/module/home/components/`: `HomeView.tsx`, `ExploreView.tsx`, `MessagesView.tsx`, `PartiesView.tsx`, `SettingsView.tsx`;
  - `webapp/src/module/home/components/designFit.test.ts`;
  - `webapp/src/test/theme.test.ts`.
- **Added:** None. The probe scripts live in the session scratchpad, not the repo.
- **Deleted:** None.

---

## 7. Deliberately Not Done

- **OKLCH notation for the accent tokens:** the goal named an OKLCH pair. Writing `#7C3AED` / `#A78BFA` as `oklch()` changes the computed value's serialization, and rounding does not reproduce the same sRGB bytes, so the tokens hold the exact current values instead. The on-tint light value is Tailwind's `--color-violet-700`, which is already OKLCH. Reason: it would change behaviour.
- **A fallback for browsers without `light-dark()`:** this needs a decision on the browser floor (§5, Behavior change 2), recorded with `/webkit-specify`.
- **`animate-spin` left unguarded:** it is a loading state, not decoration.
- **`animate-in fade-in` (`HomePage.tsx:686`):** no installed plugin defines these classes, so they generate no CSS. Left as found; out of scope.
- **Idea #2 (responsive drawer):** deferred by the user to a later ticket.
- **The amber "Host 👑" chip at 4.15:1 in light mode** (`MessagesView.tsx:74`, `PartiesView.tsx:273`; `task.md` §4): a contrast fix is a behaviour change. It goes to the next `/webkit-design-review`.
- **`graphify update .` not run:** `graphify-out/` is left unchanged in this session at the user's direction. No class, function or component moved, only CSS tokens and class strings, so the AST graph has nothing new.

<!-- Run history -->
