# Tooltip
A tooltip gives a short label or hint for a control on hover and keyboard focus, built on shadcn/ui Tooltip.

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
| children | ReactElement | required | One focusable element that forwards its ref (Button, IconButton, a link). |
| placement | 'top' \| 'bottom' \| 'left' \| 'right' | 'top' | Preferred side; flips when there's no room. |
| delay | number | 300 | Hover delay in ms; focus opens at once. |
| open / onOpenChange / defaultOpen | boolean / fn / boolean | none | Controlled or starting state. |

## States
hidden · shown on hover after the delay · shown on focus · flipped when near an edge · Escape hides

## Accessibility
- Radix Tooltip: opens on hover and focus, closes on Escape, pointer down and blur; the trigger gets `aria-describedby` and the text is announced.
- Never the only place information lives (AP-A11Y-05).

## Content
- Sentence case, no period: "{{Show Day 2 on the map}}".

## Implementation
- Built on **shadcn/ui Tooltip** (`@radix-ui/react-tooltip`, version in `build/libraries.json`).
- In a repo: `npx shadcn@latest add tooltip`, then change its content classes to this system's: `surface-inverse` fill, `text-inverse` text, `radius-sm`, 13px text, 6px offset (shadcn's default fill is `primary`). Wrap the app once in `TooltipProvider` with `delayDuration={300}`.
