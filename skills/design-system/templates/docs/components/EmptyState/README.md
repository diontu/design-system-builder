# EmptyState
An empty state explains what will appear in a space and how to fill it.

## When to use
- Lists with no items yet: {{no trips, no places, no expenses.}}
- Search with no results (say what to try instead).

## When not to use
- Errors: use `Alert`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| icon | icon name | none | A domain icon, in `primary-soft`. |
| title | ReactNode | required |  |
| children | ReactNode | none | One sentence on what goes here. |
| action | ReactNode | none | The one action that fills it. |

## States
default · with action

## Accessibility
- The title is a real heading (`h3`) so it shows in the page outline.

## Content
- "{{No places yet}}" + what to do: "{{Add cafés, trails and sights…}}", never just "No data".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/empty-state.tsx` from this README, `EmptyStateProps` in `index.d.ts`, `function EmptyState` in `bundle.js` and the `.fw-empty-state` styles, then import it everywhere. Don't swap in another library's EmptyState or build a one-off version in a page.
