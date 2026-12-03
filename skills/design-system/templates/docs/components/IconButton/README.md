# IconButton
An icon-only button for compact, frequent actions; it always carries a label for screen readers and a tooltip.

## When to use
- Toolbars, card corners and table rows where space is tight and the icon is familiar (edit, close, more).

## When not to use
- When the action is unusual or important: use a `Button` with text.
- For navigation: use `Link`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| icon | icon name | required | From the `Icon` set. |
| label | string | required | Accessible name and tooltip text: "{{Edit trip name}}", not "Edit". |
| variant | 'ghost' \| 'secondary' \| 'primary' | 'ghost' | `primary` only for the main action of a compact surface. |
| size | 'sm' \| 'md' \| 'lg' | 'md' | `sm` is 32px: keep it out of touch-first screens. |
| tooltip | boolean | true | Turn off when a visible label is right next to it. |

## States
default · hover (`surface-sunken`) · pressed (`border`) · focus-visible (`focus-ring`) · disabled (`text-disabled`). The preview shows each variant across these states.

## Accessibility
- `label` becomes `aria-label`; the tooltip shows on hover and keyboard focus.
- Hit area is the full control size (32/40/48px); never shrink below 24px.

## Content
- Labels name the action and its object: "{{Remove Sintra from Day 2}}".

## Implementation
- This system's own component; its label tooltip is the shadcn/ui Tooltip (`@radix-ui/react-tooltip`).
- In a repo: build it once as `components/ui/icon-button.tsx`, wrapping the shadcn Tooltip, and import it everywhere. Don't use a bare `<button>` with an icon.
