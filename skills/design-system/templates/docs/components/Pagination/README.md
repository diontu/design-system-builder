# Pagination
Pagination moves through long lists one page at a time.

## When to use
- Lists that are too long to load at once: {{past trips, expense history.}}

## When not to use
- Short lists: show everything.
- Feeds people browse casually: load more on demand.

## Props
| prop | type | default | notes |
|---|---|---|---|
| pageCount | number | required |  |
| page / defaultPage / onChange | number | 1 |  |
| label | string | 'Pagination' |  |

## States
default · hover · active · focus-visible · current (`primary`) · Previous is left out on the first page and Next on the last

## Accessibility
- Each page button is labelled "Page n"; the current one has `aria-current="page"`.
- Previous and Next have visible text, not just arrows.

## Content
- Keep "Previous" and "Next"; don't use "«" alone.
