# Alert
An alert is an inline message about the page or a task, with an icon and color that match its tone.

## When to use
- Page- or section-level information that stays until it's resolved: {{closing votes, a failed payment.}}

## When not to use
- Confirming something just happened: use `Toast`.
- A problem with one field: use the field's `error`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| tone | 'info' \| 'success' \| 'warning' \| 'danger' | 'info' |  |
| title | ReactNode | none | The point in a few words. |
| children | ReactNode | none | One or two sentences. |
| action | ReactNode | none | One `Button` or `Link`. |
| onDismiss | () => void | none | Don't make danger alerts dismissible. |
| urgent | boolean | false | `role="alert"` interrupts screen readers; only for urgent problems. |

## States
info · success · warning · danger · with action · dismissible

## Accessibility
- Tone shows in icon + `*-soft` fill + title, never color alone.
- Default `role="status"`; `urgent` uses `role="alert"`.

## Content
- Title says what happened; body says what to do next.
- No "Oops", no exclamation marks; never manufacture urgency (AP-BRAND-02).

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/alert.tsx` from this README, `AlertProps` in `index.d.ts`, `function Alert` in `bundle.js` and the `.fw-alert` styles, then import it everywhere. Don't swap in another library's Alert or build a one-off version in a page.
