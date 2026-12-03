# Stepper
{{A stepper shows progress through a short, ordered task, like setting up a new trip.}}

## When to use
- 3–6 steps that must happen in order.

## When not to use
- Independent sections: use `Tabs`.
- One long form: group fields with headings instead.

## Props
| prop | type | default | notes |
|---|---|---|---|
| steps | Array<{label, description}> | required |  |
| current | number | 0 | Earlier steps show as complete. |
| label | string | 'Progress' |  |

## States
complete (check icon + "Done") · current ("In progress") · upcoming ("Not started")

## Accessibility
- An ordered list; the current step has `aria-current="step"`.
- Each state has a word, not only a color or icon.

## Content
- Labels are nouns for what the step collects: "Dates", "{{Budget}}".
