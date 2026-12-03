# Components: the full set and how to build them

The default inventory is the 38 components below. Track it in
`build/inventory.md` (a checklist); build every one; if you must stop,
report exactly which remain (the type's craft rule: never end silently incomplete).
If the person named their own component list, theirs replaces this one.

`scripts/scaffold.py` copies a tested implementation of all 38 into `<dir>/src/`
(from `templates/starter/`). Restyle it for the brand rather than rewriting it;
the conventions below apply to anything you add or change.

## Conventions (every component)

- **Code**: classic JS in `<dir>/src/components/NN-<group>.js`, one file per group;
  no JSX, no `import`; `h()` = `React.createElement`. Helpers in scope from
  `runtime.js`: `h`, `Fragment`, `cx`, `useControlled`, `useEscape`,
  `useClickOutside`, `useFocusTrap`, `Icon`, `NS`. Declare exports with
  `// @export Button, IconButton` and assign `NS.Button = Button;`.
  A helper part documented inside a parent's README (Radio in RadioGroup,
  AvatarGroup in Avatar) is declared `// @export-sub Radio`: it's on the
  namespace but gets no card of its own. Say "Also exports `Radio`" in the parent's README.
- **Focus hand-off**: when an inner element drops its outline because its
  wrapper shows the ring (an `<input>` inside a field box with `:focus-within`),
  say so inside that rule: `/* @focus-ring-on .<p>-text-field__box */`. The linter
  verifies the named selector really paints a ring.
  Use `React.forwardRef` for anything wrapping a native control.
  Spread remaining props (`...rest`) onto the root element so `aria-*`, `id`, `className` work.
- **CSS**: `<dir>/src/styles/NN-<group>.css`. Class names `.<p>-<kebab>`
  (`.fw-button`), modifiers `.<p>-<kebab>--<variant>`, parts `.<p>-<kebab>__<part>`.
  Only tokens: `var(--…)` for every color, space, radius, shadow, font, size.
  No raw palette steps (AP-COLOR-02). States via real pseudo-classes and ARIA
  attributes (`:hover`, `:focus-visible`, `:active`, `:disabled`,
  `[aria-invalid="true"]`, `[aria-checked="true"]`, `[aria-selected="true"]`).
  Transitions only inside `@media (prefers-reduced-motion: no-preference)`.
- **Types**: `<dir>/src/types/NN-<group>.d.ts`: `export interface ButtonProps …`
  and `export declare function Button(props: ButtonProps): React.ReactElement;`
  with a `/** … */` line per prop. These are the docs other agents read.
- **Shared props**: `size?: 'sm' | 'md' | 'lg'` (default md, heights from
  `size-control-*`), `variant` for visual weight, `tone` for status color
  (`'neutral' | 'success' | 'warning' | 'danger' | 'info'`), `disabled`,
  `className`. Controlled + uncontrolled (`value`/`defaultValue`/`onChange`)
  via `useControlled`.
- **Forms**: every field takes `label` (required), `hint`, `error` (string:
  when set, `aria-invalid` + message linked by `aria-describedby` + an
  alert-circle icon), `required` (shows "(required)" or an asterisk with a
  legend, per content.md), `id` auto from `React.useId()`.

## Preview rules (components/<Comp>/preview.html)

The templates in `templates/docs/` already follow these rules; they apply when you
change a template or add a component.

- **Buttons show a state matrix**: Button and IconButton previews are a labelled grid,
  variants down the side (Primary, Secondary, Ghost, Danger) and states across the top
  (Default, Hover, Pressed, Focus, Disabled, Loading), then a Sizes row. Force the
  static states with the preview-only classes `is-hover`, `is-active` and `is-focus`
  (the CSS mirrors each pseudo-class with them) and use the `.<p>-state-matrix`
  helpers. Keep labels short so all columns fit, and set `width=960` on the marker.

- Line 1: `<!-- @dsCard group="<Group>" height=<px> subtitle="<variants shown>" -->`. Height: the content's real height (render_check tells you when it's too small).
- A small document: `<div id="root"></div>` + one `<script>` rendering with `window.<Namespace>`. No `<iframe>`, no external URLs except pinned CDNs/Google Fonts.
- Show the main variants and the states that matter (disabled, error, loading,
  selected), with realistic brand-domain content (AP-COPY-03): a travel brand
  shows trips and dates, not "Option 1".
- Overlays (Dialog, Drawer, Popover, Menu, Tooltip, Toast) render OPEN in the
  preview (`open: true` / `defaultOpen`) so the card shows them; give the card enough height.
- Layout styles in a `<style>` may use only tokens (`var(--space-4)`), no colors except tokens.
- The frame sets `data-theme`; previews must look right in both themes without changes.

## Component README (components/<Comp>/README.md)

First sentence = the summary (shown in the index). Then these headings (lint checks them):

```markdown
# Button
Buttons start an action; one primary button per view marks the main thing the page is for.

## When to use
- …
## When not to use
- Navigation to another page: use `Link`. …
## Props
| prop | type | default | notes |
## States
default · hover · focus-visible (focus-ring) · active · disabled · loading
## Accessibility
- Native <button>; loading sets aria-busy and keeps the label for screen readers. …
## Content
- Verb + object, sentence case: "Save trip", not "Submit". …
```

Add a short **Do / Don't** list where misuse is common.

## The inventory

Group names are the `group` in each preview marker.

### Actions
| Component | Variants / props | States & notes |
|---|---|---|
| **Button** | variant: primary, secondary, ghost, danger; size sm/md/lg; `iconStart`, `iconEnd`; `loading`; `fullWidth` | hover, active, focus-visible, disabled, loading (Spinner + aria-busy, width kept) |
| **IconButton** | `label` (required → aria-label + Tooltip), `icon`, variant ghost/secondary/primary, size | same as Button; hit area ≥ 24px (sm) / 40px (md) |
| **Link** | inline / standalone; `external` (adds external-link icon + "opens in new tab" sr text) | hover, focus-visible, visited optional; always underlined inline |

### Forms
| Component | Variants / props | States & notes |
|---|---|---|
| **TextField** | type text/email/password (show/hide eye)/number/search; `iconStart`; `prefix`/`suffix` | hover, focus, filled, disabled, read-only, error |
| **TextArea** | `rows`, `maxLength` with live counter | as TextField; counter announced politely |
| **Select** | custom trigger + listbox popup, the SAME popup as Combobox (never the OS-native dropdown); `options` with description/disabled, `name` for forms | select-only combobox pattern: ↓/↑/Enter/Space open, Home/End, typeahead, Escape; option active, selected (check), disabled |
| **Combobox** | searchable list, `options`, single select, "No matches" row | listbox pattern: ↑↓ Enter Escape, aria-activedescendant, aria-expanded |
| **Checkbox** | `label`, `description`, `indeterminate` | checked, indeterminate, hover, focus, disabled, error; native input |
| **RadioGroup** (exports **Radio** too) | `options`, horizontal/vertical, `description` per option | checked, focus, disabled, error; fieldset + legend |
| **Switch** | `label`, `description` | on/off, focus, disabled; `role="switch"` + aria-checked; for instant settings only |
| **Slider** | `min`, `max`, `step`, value label, optional range marks | focus, disabled; native range input |
| **DatePicker** | input + calendar popover, `min`/`max`, locale-aware labels | grid navigation with arrows, today marker, selected, disabled days, Escape closes |
| **FileUpload** | drop zone + button, `accept`, `multiple`, file list with remove, progress | drag-over, error (type/size), uploading, done |

### Navigation
| Component | Variants / props | States & notes |
|---|---|---|
| **Tabs** | line / contained; `items`, `value` | line tabs are square; the selected one swaps the 1px track for a 1px `primary` line (no rounded corners, no thicker bar); hover, focus; tablist pattern with arrow keys |
| **Breadcrumbs** | `items`, collapses middle on overflow | current page = aria-current, not a link |
| **Pagination** | `page`, `pageCount`, prev/next, ellipsis | current (aria-current); leave out Previous on the first page and Next on the last (don't show them disabled) |
| **NavBar** | top app bar on shadcn/ui Navigation Menu (Radix): logo/name slot, nav links, panels of destinations (`items`), actions slot | active link (aria-current), responsive collapse to a menu button |
| **SideNav** | sections, items with icons, badge counts, collapsible | active (aria-current), hover, focus |
| **Stepper** | horizontal steps: complete / current / upcoming | current = aria-current="step"; complete shows check icon + text |
| **Menu** | trigger + list of actions, separators, danger item, shortcuts | menu pattern: ↑↓, Enter, Escape, focus returns to trigger |

### Feedback
| Component | Variants / props | States & notes |
|---|---|---|
| **Alert** | tone info/success/warning/danger; title, body, action, dismissible | icon + tone-soft fill + tone-text; role="alert" only for urgent danger, otherwise role="status" |
| **Toast** | tone, message, optional action (Undo), auto-dismiss (not when it has an action) | surface-inverse; aria-live polite; pause on hover/focus (AP-COMP-07) |
| **ProgressBar** | determinate / indeterminate, label, value text | role="progressbar" + aria-valuenow |
| **Spinner** | size sm/md/lg, `label` | role="status" + visually hidden label; reduced motion → slow pulse |
| **Skeleton** | text lines / block / circle | shimmer only under no-preference motion; aria-hidden, parent aria-busy |
| **EmptyState** | icon, title, body, primary action | content per AP-COPY-06 |

### Overlays
| Component | Variants / props | States & notes |
|---|---|---|
| **Dialog** | size sm/md/lg; title, body, footer actions; `onClose`; destructive confirm variant | role="dialog" aria-modal, labelled by title, useFocusTrap, Escape + scrim click close, overlay token |
| **Drawer** | shadcn/ui Drawer (vaul): side right/left/bottom, title, description, body, footer | same as Dialog |
| **Tooltip** | shadcn/ui Tooltip (Radix): `content`, placement top/bottom/left/right (flips at edges), delay | shows on hover AND focus, Escape hides; supplementary text only (AP-A11Y-05) |
| **Popover** | trigger + rich content, placement | click to open, Escape/outside click close, focus moves in |

### Data display
| Component | Variants / props | States & notes |
|---|---|---|
| **Card** | variants outlined/elevated; header, media slot, body, footer; `interactive` (whole card clickable) | interactive: hover, focus-visible; no left-border accents (AP-VIS-04) |
| **Table** | TanStack Table v8 (shadcn Data Table pattern): columns (`sortValue`), rows, sortable headers (aria-sort), row selection with checkboxes, empty row, compact density | hover row, selected row, sorted column |
| **Badge** | tone neutral/primary/success/warning/danger/info; dot variant | static; with status tones pair with text |
| **Tag** | removable (x button labelled "Remove <name>"), selectable | hover, focus, selected |
| **Avatar** | image, initials fallback, size xs–lg, status dot with sr text; AvatarGroup overflow "+3" | broken image → initials |
| **Accordion** | recreates **shadcn/ui's accordion**: `type` single/multiple, `collapsible`, `value`/`defaultValue`/`onValueChange`; items divided by `border`, none after the last; 14px medium titles, hover underline, rotating 16px chevron, height animation | open, closed, hover, focus, disabled; ↓/↑/Home/End between titles (Radix behavior) |
| **Divider** | horizontal / vertical, with label | decorative uses role="separator" only when it separates content |
| **Icon** | the icon set (from runtime.js) | preview shows every icon with its name, in a grid; aria-hidden unless `label` |

## Building order

1. `build.py setup`: the runtime, base CSS (box-sizing, sr-only utility, reduced-motion
   reset; keep `box-sizing: border-box` or bordered controls like radio dots grow past
   their size), every component group, tokens, fonts, icons and the doc templates.
2. Set the brand dials in `src/styles/00-base.css`; restyle beyond them only where needed.
3. Rewrite `build/copy.json` in one pass.
4. `build.py check`, read the screenshots it prints, fix, repeat. It re-renders only what
   changed, so each loop is quick. Finish with `build.py check --full`.

## Things the test run caught (check these every time)

- Disabled Checkbox, Radio and Switch: the label goes `text-disabled` and its cursor
  is `not-allowed`, never a pointer. Put `is-disabled` on the component root (the input
  and the label text aren't siblings, so `:disabled ~` selectors can't reach the label).
- An icon beside error or helper text is aligned with the text's first line
  (16px icon on a 20px line: 2px top offset), never floating above or below it.
- Select vs Menu: Select keeps a chosen value for a form; Menu runs an action and keeps
  nothing. Both popups (and Combobox's) share one look.

- Preview frames are about 720px wide: a component with a breakpoint (NavBar)
  needs `width=960` in its marker to show the desktop layout.
- Tooltips and popovers near the frame's left edge get clipped: give the preview padding.
- Overlays in previews render open; set the marker height to fit the open panel.
- A loading button must keep its variant color (`:disabled:not(.is-loading)`).
- Unchecked disabled checkboxes must not show a faint check (`color: transparent`).
- Functional fills (slider track, progress) use an element, not a gradient.
