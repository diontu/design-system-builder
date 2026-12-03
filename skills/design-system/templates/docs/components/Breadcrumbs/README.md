# Breadcrumbs
Breadcrumbs show where a page sits in the hierarchy and link back up it.

## When to use
- Pages three or more levels deep: {{Trips › Lisbon in October › Day 2.}}

## When not to use
- Flat apps or the top level: leave them out.
- Steps in a process: use `Stepper`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| items | Array<{label, href}> | required | The last item is the current page. |
| maxItems | number | 4 | Collapses the middle into "…". |
| label | string | 'Breadcrumb' |  |

## States
link default · hover · focus-visible · current page (not a link)

## Accessibility
- A `nav` with an ordered list; the current page has `aria-current="page"`.
- Separators are decorative icons hidden from screen readers.

## Content
- Use the page titles exactly as they appear on those pages.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/breadcrumbs.tsx` from this README, `BreadcrumbsProps` in `index.d.ts`, `function Breadcrumbs` in `bundle.js` and the `.fw-breadcrumbs` styles, then import it everywhere. Don't swap in another library's Breadcrumbs or build a one-off version in a page.
