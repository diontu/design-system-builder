# Switch
An on/off toggle for settings that take effect immediately.

## When to use
- Preferences that apply as soon as they're flipped: notifications, currency display.

## When not to use
- Choices that are saved later with a form: use `Checkbox`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required |  |
| description | ReactNode | none |  |
| checked / defaultChecked / onChange | boolean | false |  |
| disabled | boolean | false | Explain why in the description. |

## States
off · on · hover · focus-visible · disabled

## Accessibility
- `role="switch"` with `aria-checked`; Space and Enter toggle.
- The thumb position and the `primary` track both show the state.

## Content
- Label the setting, not the action: "{{Notify me when someone votes}}".
