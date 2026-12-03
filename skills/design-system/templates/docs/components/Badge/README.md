# Badge
A badge labels status or category in one or two words.

## When to use
- {{Trip status, "New" features, counts next to labels.}}

## When not to use
- Actions or filters: use `Tag` or `Button`.
- Long text: use `Alert`.
- Never urgency or scarcity badges like "Only 2 left!" (AP-BRAND-02).

## Props
| prop | type | default | notes |
|---|---|---|---|
| tone | 'neutral' \| 'primary' \| 'accent' \| 'success' \| 'warning' \| 'danger' \| 'info' | 'neutral' | Status tones need an icon or a clear word. |
| dot | boolean | false |  |
| icon | icon name | none |  |
| children | ReactNode | required |  |

## States
static (no interactive states); one style per tone

## Accessibility
- Badges are text, so screen readers read them in place.
- Tone is never the only signal: the word carries the meaning.

## Content
- One or two words, sentence case: "{{Needs votes}}", "Booked".
