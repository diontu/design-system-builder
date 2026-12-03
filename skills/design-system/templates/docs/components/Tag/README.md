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
