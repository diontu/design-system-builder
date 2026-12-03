# ProgressBar
A progress bar shows how far along a task or a total is.

## When to use
- {{Uploads, budgets used, votes collected, multi-second waits.}}

## When not to use
- Under 1 second: show nothing.
- Unknown duration in a tiny space: use `Spinner`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | string | required | Visible unless `hideLabel`. |
| value / max | number | none / 100 | Omit `value` for indeterminate. |
| valueText | string | percent | "$620 of $850". |
| size | 'sm' \| 'md' | 'md' |  |
| tone | 'success' \| 'danger' | primary |  |

## States
determinate · indeterminate (moving bar; static under reduced motion) · success · danger

## Accessibility
- `role="progressbar"` with `aria-valuenow` and `aria-valuetext`.
- The value is always written out, not only drawn.

## Content
- Label what's progressing: "{{Budget used}}", "{{Finding flights}}".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/progress-bar.tsx` from this README, `ProgressBarProps` in `index.d.ts`, `function ProgressBar` in `bundle.js` and the `.fw-progress-bar` styles, then import it everywhere. Don't swap in another library's ProgressBar or build a one-off version in a page.
