# Drawer
A drawer slides in from an edge for a focused task while keeping the page's context, built on shadcn/ui Drawer.

## When to use
- Adding or editing one thing with a few fields: {{an expense, a place's details.}}
- On phones, `side="bottom"` for the same jobs; people can swipe it down to close.

## When not to use
- Quick confirmations: use `Dialog`.
- Primary navigation on desktop: use `SideNav`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| open / onClose | boolean / fn | required | onClose runs on Escape, the scrim, the close button and a swipe. |
| title | ReactNode | required |  |
| description | ReactNode | none | One sentence under the title. |
| side | 'right' \| 'left' \| 'bottom' | 'right' | 'right' on desktop, 'bottom' on phones. |
| footer | ReactNode | none | Pinned to the bottom: secondary first, primary last. |
| dismissible | boolean | true | false: no close button, no swipe, no scrim click. |
| children | ReactNode | none |  |

## States
closed · opening (slides in at `duration-slow`) · open · focus trapped · dragging (bottom) · closed

## Accessibility
- vaul runs on Radix Dialog: `role="dialog"`, `aria-modal`, labelled by the title, focus moves in and is trapped, Escape closes, focus returns to the trigger, the page behind can't scroll.
- The swipe always has a button equivalent: the close button and the footer's Cancel.

## Content
- Title is the task: "{{Add an expense}}"; the primary button repeats it.

## Implementation
- Built on **shadcn/ui Drawer** (`vaul`, version in `build/libraries.json`).
- In a repo: `npx shadcn@latest add drawer`. shadcn's default is a bottom sheet; form drawers pass `direction="right"` on desktop and keep the bottom sheet on phones. Restyle `DrawerContent` to this system's: `surface-raised`, `shadow-lg`, the container radius on the inner corners, `space-5` padding, 420px wide. Build the header (title + close `IconButton`) and pinned footer once, in `components/ui/drawer.tsx`.
