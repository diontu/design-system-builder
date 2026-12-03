# Link
Links take people somewhere: another page, a section, or an external site.

## When to use
- Inline in sentences, underlined, in `link`.
- `standalone` for "{{See all trips}}"-style links that sit on their own.
- `external` for anything that leaves {{=NS}}: it opens a new tab and says so.

## When not to use
- To perform an action (save, delete, open a dialog): use `Button`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| href | string | required | |
| external | boolean | false | Adds the external-link icon and "(opens in a new tab)" for screen readers. |
| standalone | boolean | false | Bold, trailing arrow, underline on hover. |
| …rest | anchor attributes | | |

## States
default · hover (thicker underline) · active · focus-visible · disabled (`aria-disabled="true"`)

## Accessibility
- Inline links are always underlined: color alone doesn't mark a link.
- Link text makes sense on its own: never "click here" or "more".

## Content
- Describe the destination: "{{Park opening hours}}", "{{Set custom shares}}".
