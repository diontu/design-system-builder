# Dialog
A dialog asks for a decision or short input on top of the page, and blocks the page until it's answered.

## When to use
- Confirming destructive actions: "{{Delete “Lisbon in October”?}}"
- Short, focused tasks that don't need the page behind them.

## When not to use
- Long forms or anything that needs scrolling: use a page or `Drawer`.
- Information that doesn't need a decision: use `Alert`.
- Another dialog: never open a dialog from a dialog.

## Props
| prop | type | default | notes |
|---|---|---|---|
| open / onClose | boolean / fn | required | Escape, the scrim and the close button call `onClose`. |
| title | ReactNode | required | A question for confirmations. |
| description | ReactNode | none | The consequence. |
| footer | ReactNode | none | Secondary first, primary last. |
| size | 'sm' \| 'md' \| 'lg' | 'md' |  |
| alert | boolean | false | `role="alertdialog"` for destructive confirmations. |

## States
open (enter animation, static under reduced motion) · focus trapped inside · closed (focus returns to the trigger)

## Accessibility
- `aria-modal`, labelled by the title, described by the description.
- Focus moves into the dialog, Tab cycles inside, Escape closes, focus returns to the trigger.

## Content
- Buttons mirror the title: "{{Delete trip}}" / "{{Keep trip}}"; never "Yes" / "No" or "OK" / "Cancel".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/dialog.tsx` from this README, `DialogProps` in `index.d.ts`, `function Dialog` in `bundle.js` and the `.fw-dialog` styles, then import it everywhere. Don't swap in another library's Dialog or build a one-off version in a page.
