# Drawer
A drawer slides in from the side for a focused task while keeping the page's context.

## When to use
- Adding or editing one thing with a few fields: {{an expense, a place's details.}}

## When not to use
- Quick confirmations: use `Dialog`.
- Primary navigation on desktop: use `SideNav`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| open / onClose | boolean / fn | required |  |
| title | ReactNode | required |  |
| side | 'right' \| 'left' | 'right' |  |
| footer | ReactNode | none | Pinned to the bottom. |
| children | ReactNode | none |  |

## States
open · focus trapped · closed

## Accessibility
- Same dialog semantics and focus handling as `Dialog`.

## Content
- Title is the task: "{{Add an expense}}"; the primary button repeats it.
