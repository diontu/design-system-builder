# Tabs
Tabs switch between views of the same thing without leaving the page.

## When to use
- {{Sections of one trip: Itinerary, Votes, Costs.}}
- `contained` to switch List / Map inside a card.

## When not to use
- Steps that must happen in order: use `Stepper`.
- Navigating to different pages: use `NavBar` or `SideNav`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| items | Array<{value,label,icon,count,disabled,content}> | required | 2–6 tabs; labels of 1–2 words. |
| value / defaultValue / onChange | string | first |  |
| variant | 'line' \| 'contained' | 'line' |  |
| label | string | none | Names the tab list for screen readers. |

## States
default · hover · active · focus-visible · selected: line tabs are square and swap the 1px `border` track for a 1px `primary` line; contained tabs show a raised pill · disabled

## Accessibility
- WAI-ARIA tabs: `tablist`/`tab`/`tabpanel`, roving tabindex.
- ←/→ move and select, Home/End jump.

## Content
- Nouns, sentence case: "{{Itinerary}}", "{{Costs}}".
- Counts are numbers, not words.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/tabs.tsx` from this README, `TabsProps` in `index.d.ts`, `function Tabs` in `bundle.js` and the `.fw-tabs` styles, then import it everywhere. Don't swap in another library's Tabs or build a one-off version in a page.
