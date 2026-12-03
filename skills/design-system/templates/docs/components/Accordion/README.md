# Accordion
An accordion stacks sections people can expand, like FAQs; it follows shadcn/ui's accordion.

## When to use
- Secondary content people may want: FAQs, policy details, settings groups.

## When not to use
- Content everyone needs: show it.
- Switching between views: use `Tabs`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| items | Array<{value, title, content, disabled}> | required | |
| type | 'single' \| 'multiple' | 'single' | As in shadcn/ui. |
| collapsible | boolean | true | Single mode: the open item can be closed. |
| value / defaultValue / onValueChange | string \| string[] | none | A value in single mode, an array in multiple. |
| headingAs | 'h2' \| 'h3' \| 'h4' | 'h3' | Match the page outline. |

## States
closed · open (chevron turns, height animates) · hover (underlined title) · focus-visible (`focus-ring`) · disabled (`text-disabled`)

## Accessibility
- Each title is a heading containing a button with `aria-expanded` and `aria-controls`; panels are labelled regions, hidden from screen readers when closed.
- ↓/↑ move between titles, Home/End jump, Enter/Space toggle (the Radix behavior shadcn/ui uses).
- Height animation only runs when reduced motion is off.

## Content
- Titles are questions or clear nouns: "{{How are costs split?}}"

## Styling
Recreates shadcn/ui's accordion with this system's tokens: items divided by `border` (none after the last), 14px medium titles with `space-4` vertical padding, underline on hover, a 16px `text-muted` chevron that rotates when open. It doesn't depend on Radix or Tailwind.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/accordion.tsx` from this README, `AccordionProps` in `index.d.ts`, `function Accordion` in `bundle.js` and the `.fw-accordion` styles, then import it everywhere. Don't swap in another library's Accordion or build a one-off version in a page.
