# Divider
A divider separates groups of content with a thin line, optionally with a label.

## When to use
- Separating unrelated groups within a card or a list; "Or" between two ways to do something.

## When not to use
- Spacing alone works: prefer space (AP-VIS-05).
- Section breaks on a page: use headings.

## Props
| prop | type | default | notes |
|---|---|---|---|
| orientation | 'horizontal' \| 'vertical' | 'horizontal' |  |
| label | ReactNode | none | Short text in the middle. |

## States
horizontal · vertical · labelled

## Accessibility
- Horizontal dividers are `<hr>`; vertical and labelled ones use `role="separator"`.

## Content
- Labels are 1–4 words: "Or invite by email".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/divider.tsx` from this README, `DividerProps` in `index.d.ts`, `function Divider` in `bundle.js` and the `.fw-divider` styles, then import it everywhere. Don't swap in another library's Divider or build a one-off version in a page.
