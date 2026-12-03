# Toast
A toast briefly confirms that something happened, with an optional Undo.

## When to use
- Confirmations after an action: "{{Trip archived · Undo}}", "Invite sent".

## When not to use
- Errors that need action, or anything people must read: use `Alert` or an inline error.
- More than one sentence.

## Props
| prop | type | default | notes |
|---|---|---|---|
| children | ReactNode | required | Past tense, one short sentence. |
| tone | 'neutral' \| 'success' \| … | 'neutral' | Most toasts are neutral. |
| action / onAction | string / fn | none | Usually "Undo". With an action it never auto-dismisses. |
| duration | ms | none | Paused on hover and focus; 5000+ recommended. |
| onClose | fn | none | Adds a Dismiss button. |

## States
neutral · success · with action · hover/focus (timer paused)

## Accessibility
- `role="status"` + `aria-live="polite"`.
- Place toasts in a fixed region at the bottom center (phones) or bottom left (desktop), `z-toast`.

## Content
- "{{Trip archived}}", not "{{Your trip has been successfully archived!}}"

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/toast.tsx` from this README, `ToastProps` in `index.d.ts`, `function Toast` in `bundle.js` and the `.fw-toast` styles, then import it everywhere. Don't swap in another library's Toast or build a one-off version in a page.
