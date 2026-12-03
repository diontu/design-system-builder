# Accessibility

{{=NAME}} targets WCAG 2.2 AA in both themes. {{WRITE: one or two sentences on who uses it and on what (devices, vision, setting), and where this brand goes past the minimum.}}

## Contrast floors and how the tokens meet them

Every pair is checked in light and dark on every surface it lands on (`bg`, `surface`, `surface-raised`, `surface-sunken`). Ratios below are measured from the tokens.

{{=CONTRAST_TABLE}}

- {{WRITE: how the brand hexes are kept exact yet readable: which brand colors are too light for text, which step `*-text` uses instead, and what `on-primary` is in each theme.}}
- `text-disabled` is exempt from contrast, and is used only for disabled controls, never for information people need.
- Placeholder and helper text use `text-muted`, which meets 4.5:1 everywhere.

## Focus

- Every interactive element shows `focus-ring` on `:focus-visible`: a 2px gap in the page color, then a 2px ring in `focus`. It follows the element's radius.
- Fields wrapped in a box (TextField, Select, Combobox) show the ring on the box when the inner input is focused.
- Dialogs and drawers move focus to their first focusable element, trap Tab inside, close on Escape and return focus to the button that opened them. The Drawer gets this from vaul and Radix Dialog; keep that behavior when you restyle it.

## Keyboard support by family

| Family | Keys |
|---|---|
| Actions (Button, IconButton, Link) | Tab to reach; Enter and Space activate buttons; Enter follows links |
| Text inputs (TextField, TextArea) | Native editing; error messages are linked with `aria-describedby` |
| Select, Combobox | ↓/↑ open and move, Enter/Space choose, Home/End, typeahead (Select), Escape closes and keeps the old value |
| Checkbox, Switch, RadioGroup | Space toggles; arrow keys move between radios in a group |
| Slider | Arrow keys by one step, Page Up/Down by a larger step, Home/End to the limits |
| DatePicker | Arrow keys move by day (←/→) and week (↑/↓), Enter picks, Escape closes; the previous and next month buttons are in the Tab order |
| Tabs | ←/→ between tabs, Home/End; Tab moves into the panel |
| Menu | Enter/Space/↓ open; ↑/↓ move; Enter runs; Escape closes and returns focus to the trigger |
| Accordion | Enter/Space toggle; ↓/↑/Home/End move between titles |
| Dialog, Drawer, Popover | Focus moves in; Escape closes; focus returns to the trigger |
| Tooltip | Radix Tooltip: shows on hover (300ms) and at once on focus; Escape hides; flips side near an edge |
| NavBar | Radix Navigation Menu: arrow keys move between sections; Enter or Space opens a panel; Escape closes it and returns focus to its trigger |
| Table | TanStack Table state; sortable headers are buttons with `aria-sort`; row checkboxes are native inputs |

## Motion

- Every transition and animation sits inside `@media (prefers-reduced-motion: no-preference)`. Under `reduce`, layers appear without movement, the skeleton stops shimmering and the spinner becomes a slow pulse.
- Nothing moves on its own except loading indicators. No parallax, no autoplay.

## Target sizes

- Every target is at least 24×24 CSS px (WCAG 2.2 AA). Small icon buttons keep their 32px hit area with padding.
- Touch controls on phones are at least `size-touch` (44px); radio and checkbox labels are part of the hit area.
- {{WRITE: where this product needs larger or allows denser targets (which screens, which controls).}}

## Color is never the only signal

- Status badges always carry an icon and a word ({{WRITE: two real examples from this product, with their icons}}).
- Field errors add the `circle-alert` icon and a message, not only a red border.
- The selected date and the active tab add weight or a line, not only color. Status dots on avatars come with screen-reader text.

## Screen readers

- Icon-only buttons require a `label` (→ `aria-label` and a Tooltip).
- Toasts announce politely (`aria-live="polite"`); only urgent `danger` alerts use `role="alert"`.
- Spinners and progress bars have a visible or visually hidden label ("{{WRITE: a real loading label, e.g. Loading schedule}}").
