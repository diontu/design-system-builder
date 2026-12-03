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
