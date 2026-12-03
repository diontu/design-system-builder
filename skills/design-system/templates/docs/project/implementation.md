# Implementation

How to build with {{=NAME}} in a codebase. The rule: **use the libraries {{=NAME}} is built with, or build the component once in the repo and reuse it.** A screen never gets its own copy of a component, and never brings in a second library for a job {{=NAME}} already covers.

## What each component is built on

| Component | Built on | Package | Add it to a repo |
|---|---|---|---|
| NavBar | shadcn/ui Navigation Menu | `@radix-ui/react-navigation-menu` | `npx shadcn@latest add navigation-menu`, then compose `nav-bar.tsx` |
| Tooltip | shadcn/ui Tooltip | `@radix-ui/react-tooltip` | `npx shadcn@latest add tooltip` |
| Drawer | shadcn/ui Drawer | `vaul` | `npx shadcn@latest add drawer` |
| Table | shadcn/ui Table + Data Table pattern | `@tanstack/react-table` v8 | `npx shadcn@latest add table checkbox` and `npm install @tanstack/react-table@8` |
| IconButton | {{=NAME}}, with the Tooltip above | | build `icon-button.tsx`; it wraps the shadcn Tooltip |
| Every other component | {{=NAME}}'s own | React only | build `<name>.tsx` once (below) |

The exact versions this system was built and checked with are in `components/lib/` (each file's header). Stay on the same major versions. TanStack Table stays on v8, because shadcn's Data Table is written for it.

## Where components live

- One shared UI folder per repo: shadcn's `ui` alias from `components.json`, usually `src/components/ui/`. With no shadcn yet, use `src/components/ui/` and run `npx shadcn@latest init` the first time you add one of the components above.
- One file per component, kebab-case like shadcn's: `button.tsx`, `icon-button.tsx`, `nav-bar.tsx`, `data-table.tsx`, `empty-state.tsx`.
- Before building anything, look in that folder. If the component is there, import it. If it isn't, build it there, not inside the page that needs it.
- Pages pass props; they don't restyle. If a page needs a look the component doesn't have, add a variant to the component (and to this system), not a className override at the call site.

## Building one of {{=NAME}}'s own components

1. Read its README in this system (when to use it, props, states, accessibility, content) and its props in `components/index.d.ts`.
2. Port the behavior from `components/bundle.js` (search for `function <Name>`): keyboard handling, ARIA attributes, controlled/uncontrolled state.
3. Style it with {{=NAME}} tokens only. Either port the `.{{=PFX}}-<name>` rules from `components/bundle.css` or write them as Tailwind classes on the tokens. Pick one approach per repo, not both.
4. Keep every state the README lists: hover, focus-visible (`focus-ring`), disabled, error, selected.

## Tokens in a shadcn repo

Load {{=NAME}}'s `tokens.css` (tokens.json compiled) once, globally. Then:

1. **Delete the color block `shadcn init` writes** to your global CSS (`--background`, `--primary`, `--secondary`, `--accent`, `--border`…). {{=NAME}}'s tokens use some of the same names with different meanings, and the later block would win.
2. **Expose {{=NAME}} tokens to Tailwind** with the same names, for example in Tailwind v4:

```css
@theme inline {
  --color-bg: var(--bg);
  --color-surface: var(--surface);
  --color-surface-raised: var(--surface-raised);
  --color-surface-sunken: var(--surface-sunken);
  --color-surface-inverse: var(--surface-inverse);
  --color-text: var(--text);
  --color-text-muted: var(--text-muted);
  --color-text-inverse: var(--text-inverse);
  --color-border: var(--border);
  --color-border-strong: var(--border-strong);
  --color-primary: var(--primary);
  --color-on-primary: var(--on-primary);
  --color-primary-soft: var(--primary-soft);
  --color-primary-text: var(--primary-text);
  --color-danger: var(--danger);
  --color-on-danger: var(--on-danger);
}
```

   Tailwind's `rounded-sm`, `rounded-md` and `rounded-lg` read `--radius-sm`, `--radius-md` and `--radius-lg`, which `tokens.css` already defines. Load `tokens.css` outside any `@layer` so its values win over Tailwind's defaults, and don't redeclare them.

3. **Rewrite the shadcn classes in each component you add.** shadcn copies the source into your repo so you can do this:

| shadcn class | {{=NAME}} class | Why |
|---|---|---|
| `bg-background` · `text-foreground` | `bg-bg` · `text-text` | page ground and body text |
| `bg-popover text-popover-foreground` | `bg-surface-raised text-text shadow-md` | menus, panels, the Navigation Menu viewport |
| `bg-primary text-primary-foreground` | `bg-primary text-on-primary` | the one main action |
| `bg-secondary text-secondary-foreground` | `bg-surface-sunken text-text` | shadcn's secondary is a quiet gray; here `secondary` is a brand color |
| `bg-accent text-accent-foreground` (hover, focus, open) | `bg-surface-sunken text-text` | shadcn's accent is a hover gray; here `accent` is a sparing brand highlight that never goes on controls |
| `bg-muted` · `text-muted-foreground` | `bg-surface-sunken` · `text-text-muted` | wells, helper text |
| `bg-destructive text-white` | `bg-danger text-on-danger` | destructive buttons |
| `border-input` | `border-border-strong` | control edges need 3:1 |
| `focus-visible:ring-ring/50` and friends | `focus-visible:shadow-[var(--focus-ring)]` | the system's focus ring |
| `rounded-md` on controls · `rounded-lg` on containers | `rounded-md` · `rounded-lg` | the system's radius scale |

4. **{{=NAME}}'s defaults beat shadcn's defaults:**
   - **Tooltip:** `surface-inverse` with `text-inverse`, not `primary`. 13px text, `radius-sm`, `sideOffset={6}`. Wrap the app once in `TooltipProvider delayDuration={300}`.
   - **Drawer:** `direction="right"` (420px wide) for forms on desktop; the bottom sheet is for phones only. Use `duration-slow` with no overshoot.
   - **Navigation Menu:** the current section gets `primary-soft` with `primary-text`. Panels list 2–6 destinations, each with one line of description.
   - **Data Table:** borders at rest, `surface-sunken` header row, `primary-soft` for selected rows, and numbers right-aligned with tabular figures.

## Changing the system

If a repo needs something {{=NAME}} doesn't have (a new component, another library, a different default), change the system first, then build from it. The system and the code should never disagree.
