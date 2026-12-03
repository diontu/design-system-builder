# Tooltip
A tooltip gives a short label or hint for a control on hover and keyboard focus.

## When to use
- Naming icon-only buttons (IconButton does this for you).
- A one-line hint that's nice to know.

## When not to use
- Anything people need to complete a task: put it on the page.
- Rich content or links: use `Popover`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| content | ReactNode | required | One short line. |
| children | ReactElement | required | A focusable element. |
| placement | 'top' \| 'bottom' \| 'left' \| 'right' | 'top' |  |

## States
hidden · shown on hover · shown on focus · Escape hides

## Accessibility
- Linked with `aria-describedby`; appears on focus, not only hover.
- Never the only place information lives (AP-A11Y-05).

## Content
- Sentence case, no period: "{{Show Day 2 on the map}}".
