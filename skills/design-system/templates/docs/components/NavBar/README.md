# NavBar
The top app bar: the product name, the main sections, and global actions, built on shadcn/ui Navigation Menu.

## When to use
- Every signed-in page, at the top.
- A section with 2–6 destinations of its own ({{Places}}: {{Saved places}}, {{Map}}, {{Day plans}}) gets a panel instead of a separate page.

## When not to use
- Secondary navigation inside a section: use `Tabs` or `SideNav`.
- Actions (rename, delete): use `Menu`. Navigation Menu is for going somewhere.

## Props
| prop | type | default | notes |
|---|---|---|---|
| brand | ReactNode | required | No logo yet: the name in the display face. |
| links | Array<{label, href, active, items}> | [] | 3–5 sections. A link with `items` opens a panel. |
| links[].items | Array<{label, href, description, icon, active}> | none | 2–6 destinations; the description is one short sentence. |
| actions | ReactNode | none | One primary action at most, plus the avatar. |
| defaultOpenItem | string | none | Label of the panel that starts open. |
| homeHref | string | '#' |  |

## States
link default · hover · focus-visible · current page (`primary-soft`, `aria-current="page"`) · panel open (trigger tinted, chevron turned) · panel item current · below 768px the links collapse behind a menu button

## Accessibility
- Radix Navigation Menu: a `nav` labelled "Main"; triggers are buttons with `aria-expanded`; arrow keys move between items, Enter or Space opens a panel, Escape closes it and returns focus to its trigger.
- Current links carry `aria-current="page"`.
- The phone menu button has `aria-expanded` and `aria-controls`.

## Content
- Section names are short nouns: "{{Trips}}", "{{Places}}", "{{Costs}}".
- Panel items: a noun for the label, one sentence that says what's there.

## Implementation
- Built on **shadcn/ui Navigation Menu** (`@radix-ui/react-navigation-menu`, version in `build/libraries.json`).
- In a repo: `npx shadcn@latest add navigation-menu`, then build the app bar once as `components/ui/nav-bar.tsx` from those parts (`NavigationMenu`, `NavigationMenuList`, `NavigationMenuItem`, `NavigationMenuTrigger`, `NavigationMenuContent`, `NavigationMenuLink`, `NavigationMenuViewport`), styled with this system's tokens as Implementation says. Every page imports that one NavBar.
