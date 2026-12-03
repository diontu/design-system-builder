# Spinner
A spinner shows that something is loading when there's no way to show how long it will take.

## When to use
- Short waits inside a small area: a button, a list loading more.

## When not to use
- Whole-page loads: use `Skeleton` in the shape of the content.
- Long tasks with known progress: use `ProgressBar`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| size | 'sm' \| 'md' \| 'lg' | 'md' | 16 / 24 / 32px. |
| label | string | 'Loading' | Screen-reader text; say what's loading. |
| decorative | boolean | false | Inside a control that already announces busy state. |

## States
spinning · reduced motion (slow rotation)

## Accessibility
- `role="status"` with visually hidden label text.
- Takes the current text color, so it works on any fill.

## Content
- Labels name the thing: "{{Loading places}}".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/spinner.tsx` from this README, `SpinnerProps` in `index.d.ts`, `function Spinner` in `bundle.js` and the `.fw-spinner` styles, then import it everywhere. Don't swap in another library's Spinner or build a one-off version in a page.
