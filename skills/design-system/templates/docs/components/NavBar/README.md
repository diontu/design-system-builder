# NavBar
The top app bar: the product name, the main sections, and global actions.

## When to use
- Every signed-in page, at the top.

## When not to use
- Secondary navigation inside a section: use `Tabs` or `SideNav`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| brand | ReactNode | required | No logo yet: the name in the display face. |
| links | Array<{label, href, active}> | [] | 3–5 sections. |
| actions | ReactNode | none | One primary action at most, plus the avatar. |
| homeHref | string | '#' |  |

## States
link default · hover · focus-visible · current page (`primary-soft`) · below 768px links collapse behind a menu button

## Accessibility
- Links sit in a `nav` labelled "Main"; the current one has `aria-current="page"`.
- The menu button has `aria-expanded` and `aria-controls`.

## Content
- Section names are short nouns: "{{Trips}}", "{{Places}}", "{{Costs}}".
