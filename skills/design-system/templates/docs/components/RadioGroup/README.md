# RadioGroup
A set of radio buttons for choosing exactly one option, with an optional description under each.

## When to use
- 2–5 mutually exclusive options that benefit from being visible side by side, like where to stay.

## When not to use
- Many options: use `Select` or `Combobox`.
- On/off: use `Switch` or `Checkbox`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| options | Array<{value,label,description,disabled} \| string> | required |  |
| value / defaultValue / onChange | string | none |  |
| orientation | 'vertical' \| 'horizontal' | 'vertical' | Horizontal only for 2–3 short labels. |

## States
unselected · selected · hover · focus-visible · disabled · error

## Accessibility
- A `<fieldset>` with a `<legend>`; arrow keys move between options (native radio behavior).
- Also exports `Radio` for custom layouts.

## Content
- The legend is a question or a noun: "Where should we stay?"
- Put the deciding detail in the description: price, capacity.

## Implementation
- This system's own component (with `Radio`), React only, no other library.
- In a repo: build it once as `components/ui/radio-group.tsx` from this README, `RadioGroupProps` in `index.d.ts`, `function RadioGroup` in `bundle.js` and the `.fw-radio-group` styles, then import it everywhere. Don't swap in another library's RadioGroup or build a one-off version in a page.
