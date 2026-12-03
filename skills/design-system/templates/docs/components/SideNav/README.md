# SideNav
{{Vertical navigation for moving between the parts of a trip or workspace.}}

## When to use
- Desktop layouts with 4–10 destinations, grouped into sections.

## When not to use
- Phones: switch to `NavBar` with a menu, or bottom tabs.
- Switching views of one thing: use `Tabs`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| sections | Array<{title, collapsible, items}> | required |  |
| items[].badge / badgeLabel | number / string | none | Count plus screen-reader words: "{{3 places waiting for votes}}". |
| label | string | 'Sections' |  |

## States
default · hover · active · focus-visible · current (`primary-soft`) · section collapsed/expanded

## Accessibility
- Collapsible headings are buttons with `aria-expanded`.
- Badges carry words for screen readers, not just a number.

## Content
- Item labels are nouns; section titles are short.
