# Combobox
A searchable list for choosing one option from many: people type to filter and pick with mouse or keyboard.

## When to use
- {{Destinations, people, places: lists too long to scan.}}

## When not to use
- Short lists: use `Select`.
- Free text that doesn't need to match a list: use `TextField`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| required | boolean | false | Adds "(required)" to the label. Mark the few required fields, not the many optional ones. |
| options | Array<{value,label,description} \| string> | required | `description` shows right-aligned in `text-muted`. |
| value / defaultValue / onChange | string | null | Controlled or uncontrolled. |
| emptyText | string | "No matches. Try another name." | Say what to do next. |

## States
closed · open · option active (keyboard) · option selected (check icon) · no matches · disabled · error

## Accessibility
- WAI-ARIA combobox pattern: `role="combobox"`, `aria-expanded`, `aria-controls`, `aria-activedescendant`.
- ↓/↑ move, Enter picks, Escape closes; focus stays in the input.

## Content
- Placeholder hints at what to type: "{{Search cities}}".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/combobox.tsx` from this README, `ComboboxProps` in `index.d.ts`, `function Combobox` in `bundle.js` and the `.fw-combobox` styles, then import it everywhere. Don't swap in another library's Combobox or build a one-off version in a page.
