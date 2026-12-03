# Button
Buttons start an action; one primary button per view marks the main thing the screen is for.

## When to use
- Saving, submitting, confirming or starting something: "{{Save trip}}", "{{Invite friends}}", "{{Split costs}}".
- `primary` for the single main action; `secondary` for the rest; `ghost` for low-emphasis actions in toolbars and dialogs ("Skip for now").
- `danger` only for destructive actions, and confirm them with a `Dialog` or offer Undo.

## When not to use
- Going to another page or place: use `Link`.
- An icon with no visible text: use `IconButton`.
- Toggling a setting on and off: use `Switch`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| variant | 'primary' \| 'secondary' \| 'ghost' \| 'danger' | 'secondary' | One `primary` per view. |
| size | 'sm' \| 'md' \| 'lg' | 'md' | Heights from `size-control-*`. Use `lg` for the main action on phones. |
| loading | boolean | false | Shows a spinner, keeps the width, sets `aria-busy`, disables clicks. |
| iconStart / iconEnd | icon name | none | Only when the icon adds meaning (`plus` for adding, `trash-2` for deleting). |
| fullWidth | boolean | false | Stretch on narrow screens. |
| …rest | button attributes | | `onClick`, `type`, `aria-*`. |

## States
| | Default | Hover | Pressed | Focus | Disabled | Loading |
|---|---|---|---|---|---|---|
| primary | `primary` | `primary-hover` | `primary-active` | + `focus-ring` | `surface-sunken`, `text-disabled` | keeps its fill, spinner replaces the label |
| secondary | `surface` + `border-strong` | `surface-sunken` | `border` | + `focus-ring` | same as primary | same |
| ghost | transparent, `primary-text` | `primary-soft` | `primary-soft`, `text` | + `focus-ring` | same as primary | same |
| danger | `danger` | `danger-hover` | `danger-active` | + `focus-ring` | same as primary | same |

The preview's `is-hover`, `is-active` and `is-focus` classes force a state for display only; don't use them in product UI.

## Accessibility
- Native `<button type="button">`; pass `type="submit"` inside forms.
- The label is the accessible name; while loading the label stays in the DOM, hidden visually.
- Disabled buttons can't be focused; when people need to know why, keep the button enabled and explain the problem on click.

## Content
- Verb + object, sentence case, no period: "{{Save trip}}", "{{Add 3 places}}".
- Destructive buttons name the object: "{{Delete trip}}", never "Delete" or "Yes".
- Keep it under 4 words; put details in the surrounding text.

## Do and don't
- Do pair a `primary` "{{Save trip}}" with a `secondary` or `ghost` "Cancel".
- Don't place two `primary` buttons side by side.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/button.tsx` from this README, `ButtonProps` in `index.d.ts`, `function Button` in `bundle.js` and the `.fw-button` styles, then import it everywhere. Don't swap in another library's Button or build a one-off version in a page.
