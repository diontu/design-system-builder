# Avatar
An avatar shows a person with their photo or initials, optionally with a presence status.

Also exports `AvatarGroup` for overlapping groups with a "+n" overflow.

## When to use
- {{Trip members, who paid, who voted.}}

## When not to use
- Places or things: use `Icon` or an image.

## Props
| prop | type | default | notes |
|---|---|---|---|
| name | string | required | Used for initials and the accessible name. |
| src | string | none | Falls back to initials if it fails to load. |
| size | 'xs' \| 'sm' \| 'md' \| 'lg' | 'md' | 24 / 32 / 40 / 56px. |
| status | 'online' \| 'away' | none | Announced with the name. |
| AvatarGroup: people, max |  | max 4 | Overflow shows "+n". |

## States
image · initials fallback · online · away · group overflow

## Accessibility
- `role="img"` with the person's name (and status) as its label; the dot is decorative.
- Initials use `secondary-soft` + `secondary-text`, passing contrast in both themes.

## Content
- Use the name people chose; don't truncate to first names in groups.

## Implementation
- This system's own component (with `AvatarGroup`), React only, no other library.
- In a repo: build it once as `components/ui/avatar.tsx` from this README, `AvatarProps` in `index.d.ts`, `function Avatar` in `bundle.js` and the `.fw-avatar` styles, then import it everywhere. Don't swap in another library's Avatar or build a one-off version in a page.
