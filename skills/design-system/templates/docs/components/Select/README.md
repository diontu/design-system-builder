# Select
A dropdown for choosing one option from a short list; its popup matches Combobox and Menu.

## When to use
- 2–7 options people can scan: {{split method, currency, sort order.}}

## When not to use
- More than ~7 options or when typing helps: use `Combobox`.
- 2–3 options that should all be visible: use `RadioGroup`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| required | boolean | false | Adds "(required)" to the label. Mark the few required fields, not the many optional ones. |
| options | Array<{value,label,description,disabled} \| string> | required |  |
| placeholder | string | "Choose an option" | Shown in `text-muted` until something is chosen. |
| value / defaultValue / onChange | string | null | `onChange` receives the value. |
| name | string | none | Adds a hidden input so the value submits with a form. |

## States
closed · open (shared listbox popup, `shadow-md`) · option active (`primary-soft`) · option selected (bold + check) · option disabled · hover · focus · disabled · error

## Accessibility
- WAI-ARIA select-only combobox: the trigger is a `button` with `role="combobox"`, `aria-expanded` and `aria-activedescendant`; options are a `listbox`.
- ↓/↑/Enter/Space open; ↓/↑, Home/End move; Enter/Space choose; Escape closes; typing a letter jumps to the matching option.
- Select vs Menu: Select keeps a chosen value for a form; Menu runs an action and keeps nothing. Use `Menu` for actions.

## Content
- Option labels are parallel and short: "Evenly", "By custom shares".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/select.tsx` from this README, `SelectProps` in `index.d.ts`, `function Select` in `bundle.js` and the `.fw-select` styles, then import it everywhere. Don't swap in another library's Select or build a one-off version in a page.
