# Layout

{{WRITE: one or two sentences naming the main shapes of screen in this product (who, which device, what density).}}

## Grid and breakpoints

| Breakpoint | Width | Columns | Gutter | Page margin |
|---|---|---|---|---|
| phone (default) | < `bp-sm` 640px | 4 | 16px (`space-4`) | 16px (`space-4`) |
| `bp-sm` | 640px | 8 | 16px (`space-4`) | 24px (`space-6`) |
| `bp-md` | 768px | 12 | 24px (`space-6`) | 32px (`space-8`) |
| `bp-lg` | 1024px | 12 | 24px (`space-6`) | 40px (`space-10`) |
| `bp-xl` | 1280px | 12 | 32px (`space-8`) | 40px (`space-10`) |

{{WRITE: content max widths per kind of page, as bullets.}}

## Page structure

{{WRITE: one numbered list per main kind of page (2 at most), built from the components by name: NavBar, SideNav, h1, toolbar, Table, Card grid, Stepper, Drawer for details… Say where the one primary action sits.}}

Section gaps are `space-8`; gaps between related controls are `space-3` or `space-4`.

## Layers

| Layer | z-index token | Elevation | Surface |
|---|---|---|---|
| Page content, cards, tables | none | resting style (`--{{=PFX}}-resting-border`/`-shadow`) | `surface` on `bg` |
| Sticky nav bar, sticky table header | `z-sticky` 1100 | `border` bottom | `surface` |
| Menus, listboxes, date picker, popovers | `z-dropdown` 1000 | `shadow-md` | `surface-raised` |
| Scrim behind dialogs and drawers | `z-overlay` 1300 | none | `overlay` |
| Dialogs, drawers | `z-modal` 1400 | `shadow-lg` | `surface-raised` |
| Toasts | `z-toast` 1500 | `shadow-lg` | `surface-inverse` |
| Tooltips | `z-tooltip` 1600 | none | `surface-inverse` |

In dark mode, elevation shows mostly as lighter surfaces (`neutral-950` → `neutral-900` → `neutral-800`); shadows are darker and tighter.
