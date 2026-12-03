# Tag
Tags show selectable filters or removable chosen values.

## When to use
- Filters people toggle: {{Food, Hikes, Museums.}}
- Chosen values they can remove: neighborhoods, invitees.

## When not to use
- Status: use `Badge`.
- Main actions: use `Button`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| children | ReactNode | required |  |
| icon | icon name | none |  |
| selected / onClick | boolean / fn | none | Makes it a toggle button (`aria-pressed`). |
| onRemove / removeLabel | fn / string | none | Adds a labelled x button. |
| disabled | boolean | false |  |

## States
default · hover · active · focus-visible · selected (`secondary-soft` + check icon) · disabled

## Accessibility
- Selected state shows a check icon as well as color.
- Remove buttons say what they remove: "Remove Alfama".

## Content
- Short nouns: "{{Hikes}}", not "{{Show me hikes}}".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/tag.tsx` from this README, `TagProps` in `index.d.ts`, `function Tag` in `bundle.js` and the `.fw-tag` styles, then import it everywhere. Don't swap in another library's Tag or build a one-off version in a page.
