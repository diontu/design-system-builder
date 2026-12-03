# Icon
{{Fernway's icon set: 31 Lucide icons on a 24px grid at a 1.75px stroke, matching the system's calm, soft corners.}}

## When to use
- Supporting a label in buttons, menus, navigation and alerts.
- Domain cues: map-pin, plane, tent, wallet, users.

## When not to use
- Instead of a word people need: pair icons with text, or use `IconButton` with a label.
- Emoji: never use emoji as icons (AP-VIS-03).

## Props
| prop | type | default | notes |
|---|---|---|---|
| name | string | required | See the gallery; `Icon.names` lists them. |
| size | number | 20 | 16 / 20 / 24 from `size-icon-*`. |
| label | string | none | Only when the icon alone carries meaning; otherwise it's hidden from screen readers. |

## States
static; takes the current text color

## Accessibility
- Decorative by default (`aria-hidden`); with `label` it becomes `role="img"`.
- Icons that carry meaning need 3:1 contrast: use `text`, `text-muted` or a `*-text` token.

## Content
- Icon names are lowercase, hyphenated nouns: `triangle-alert`, `map-pin`. They're Lucide's names: look icons up at lucide.dev/icons.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/icon.tsx` from this README, `IconProps` in `index.d.ts`, `function Icon` in `bundle.js` and the `.fw-icon` styles, then import it everywhere. Don't swap in another library's Icon or build a one-off version in a page.
