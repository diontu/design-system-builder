# Skeleton
Skeletons hold the shape of content while it loads, so the page doesn't jump.

## When to use
- First load of cards, lists and profiles.

## When not to use
- Loads under ~300ms: show nothing.
- Actions in progress: use `Spinner` in the button.

## Props
| prop | type | default | notes |
|---|---|---|---|
| variant | 'text' \| 'block' \| 'circle' | 'text' |  |
| lines | number | 3 | For text; the last line is shorter. |
| width / height | CSS length | 100% / auto |  |

## States
static · pulsing (only when motion is allowed)

## Accessibility
- Skeletons are `aria-hidden`; set `aria-busy="true"` on the region that's loading.

## Content
- No text inside skeletons.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/skeleton.tsx` from this README, `SkeletonProps` in `index.d.ts`, `function Skeleton` in `bundle.js` and the `.fw-skeleton` styles, then import it everywhere. Don't swap in another library's Skeleton or build a one-off version in a page.
