# Card
{{A card groups the summary of one thing, like a trip or a day, and can link to its full page.}}

## When to use
- Collections people browse and compare: {{trips, days, places.}}

## When not to use
- Single blocks of page content: use headings and spacing.
- Status messages: use `Alert`.
- Don't invent Tile/Panel/Box variants; Card is the one container (AP-COMP-08).

## Props
| prop | type | default | notes |
|---|---|---|---|
| title | ReactNode | none |  |
| eyebrow | ReactNode | none | Dates, counts: in `caption` size. |
| children | ReactNode | none | 1–2 lines in `text-muted`. |
| footer | ReactNode | none | Avatars, a badge, one small action. |
| media | ReactNode | none | 16:9 image; give it real alt text. |
| variant | 'outlined' \| 'elevated' | 'outlined' | {{Fernway rests on borders; `elevated` only for cards over imagery or maps.}} |
| href / onClick | string / fn | none | Makes the whole card clickable through its title. |

## States
default · hover (stronger border, underlined title) · focus-within (focus ring) · elevated

## Accessibility
- Interactive cards use one link (the title) stretched over the card, so screen readers hear a single link, not the whole card.
- Don't put other links inside an interactive card except in the footer.

## Content
- Titles are the thing's name; eyebrows carry the dates and counts.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/card.tsx` from this README, `CardProps` in `index.d.ts`, `function Card` in `bundle.js` and the `.fw-card` styles, then import it everywhere. Don't swap in another library's Card or build a one-off version in a page.
