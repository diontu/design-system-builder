# Checkbox
A checkbox for turning one option on or off within a form, or for choosing several items from a list.

## When to use
- Choosing any number of items: {{who's coming, what to pack.}}
- A single opt-in in a form that's submitted later.

## When not to use
- Settings that apply immediately: use `Switch`.
- Exactly one choice from a set: use `RadioGroup`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Clicking it toggles the box. |
| description | ReactNode | none | Secondary line in `text-muted`. |
| indeterminate | boolean | false | For a parent checkbox when some children are checked. |
| error | string | none |  |
| …rest | input attributes |  | `checked`, `defaultChecked`, `onChange`, `disabled`. |

## States
unchecked · checked · indeterminate · hover · focus-visible · disabled · error

## Accessibility
- Native `<input type="checkbox">` with a 44×44px hit area over the 20px box.
- The check is an icon on a `primary` fill, plus the native checked state.

## Content
- Labels state the option positively: "Notify me", not "Don't not notify me".
