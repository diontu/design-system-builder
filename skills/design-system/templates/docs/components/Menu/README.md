# Menu
A menu lists actions for an object, opened from a button.

## When to use
- {{Secondary actions on a trip or a place: rename, export, delete.}}

## When not to use
- Choosing a value for a form: use `Select` or `Combobox`. Menu items are actions; nothing stays selected.
- Navigation: use links.

## Props
| prop | type | default | notes |
|---|---|---|---|
| trigger | ReactElement | required | A `Button` or `IconButton`. |
| items | Array<{label, icon, shortcut, danger, disabled, separator, onSelect}> | required | Put destructive items last, after a separator. |
| align | 'start' \| 'end' | 'start' |  |
| label | string | none |  |

## States
closed · open · item hover · item focus-visible · item disabled · danger item

## Accessibility
- WAI-ARIA menu: `aria-haspopup`, `aria-expanded`; ↑/↓, Home/End, Escape closes and returns focus to the trigger.
- Items are buttons with `role="menuitem"`.

## Content
- Verb + object: "{{Rename trip}}", "{{Delete trip}}".
- Destructive items open a confirmation `Dialog`.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/menu.tsx` from this README, `MenuProps` in `index.d.ts`, `function Menu` in `bundle.js` and the `.fw-menu` styles, then import it everywhere. Don't swap in another library's Menu or build a one-off version in a page.
