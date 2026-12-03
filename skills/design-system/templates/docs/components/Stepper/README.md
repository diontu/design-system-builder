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

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/stepper.tsx` from this README, `StepperProps` in `index.d.ts`, `function Stepper` in `bundle.js` and the `.fw-stepper` styles, then import it everywhere. Don't swap in another library's Stepper or build a one-off version in a page.
