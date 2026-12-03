# Popover
{{A popover shows rich, interactive content anchored to a button, like cost details.}}

## When to use
- Extra details with a link or small action: {{how a cost is split.}}

## When not to use
- A plain label: use `Tooltip`.
- A list of actions: use `Menu`.
- Long tasks: use `Drawer`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| trigger | ReactElement | required | A `Button`. |
| title | ReactNode | none |  |
| children | ReactNode | required |  |
| label | string | none | Accessible name if there's no title. |
| placement | 'bottom' \| 'top' | 'bottom' |  |

## States
closed · open · focus inside · Escape/outside click closes (focus returns)

## Accessibility
- Trigger has `aria-expanded` and `aria-haspopup="dialog"`; panel is a non-modal dialog.
- Opens on click or Enter/Space, never on hover alone.

## Content
- Title names the thing; body explains in one or two sentences.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/popover.tsx` from this README, `PopoverProps` in `index.d.ts`, `function Popover` in `bundle.js` and the `.fw-popover` styles, then import it everywhere. Don't swap in another library's Popover or build a one-off version in a page.
