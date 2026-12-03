# TextArea
A multi-line text input for notes and messages, with an optional live character counter.

## When to use
- Notes, descriptions and messages longer than one line.

## When not to use
- One-line answers: use `TextField`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| required | boolean | false | Adds "(required)" to the label. Mark the few required fields, not the many optional ones. |
| maxLength | number | none | Shows "n / max"; announced politely to screen readers. |
| rows | number | 4 | Starting height; people can resize vertically. |

## States
default · hover · focus · filled · disabled · error

## Accessibility
- Counter uses `aria-live="polite"` so it doesn't interrupt typing.
- Same label and error wiring as `TextField`.

## Content
- Hints explain where the text will appear: "{{Shown at the top of Day 2.}}"
