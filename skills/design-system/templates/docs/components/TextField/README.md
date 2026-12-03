# TextField
A single-line text input with a visible label, optional hint and an error message that says how to fix the problem.

## When to use
- Short free text: {{trip names, emails, amounts, search.}}

## When not to use
- Long text: use `TextArea`.
- Picking from a known list: use `Select` (≤ 7 options) or `Combobox` (many).

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| required | boolean | false | Adds "(required)" to the label. Mark the few required fields, not the many optional ones. |
| type | 'text' \| 'email' \| 'password' \| 'number' \| 'search' \| 'tel' \| 'url' | 'text' | Password adds a show/hide button. |
| iconStart | icon name | none | Only when it clarifies the field (`search`). |
| prefix / suffix | string | none | Units or currency: "$", "nights". |
| size | 'md' \| 'lg' | 'md' | `lg` for the main field on phones. |
| …rest | input attributes |  | `value`, `onChange`, `placeholder`, `autoComplete`, `disabled`, `readOnly`. |

## States
default · hover · focus (focus-ring on the box) · filled · read-only · disabled · error

## Accessibility
- The label is a real `<label for>`; hint and error are linked with `aria-describedby`.
- Errors set `aria-invalid` and show the alert icon, so color is never the only cue.
- Placeholder text is only an example of the format, never the label.

## Content
- Labels are short nouns: "{{Trip name}}", not "{{Enter your trip name here}}".
- Errors: what happened + how to fix: "{{That email is missing its domain, like maya@example.com.}}"

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/text-field.tsx` from this README, `TextFieldProps` in `index.d.ts`, `function TextField` in `bundle.js` and the `.fw-text-field` styles, then import it everywhere. Don't swap in another library's TextField or build a one-off version in a page.
