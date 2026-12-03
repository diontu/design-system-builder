# Slider
A range input for choosing a number when the rough value matters more than the exact one.

## When to use
- {{Budgets, distances, durations within a known range.}}

## When not to use
- Exact numbers people already know: use `TextField type="number"`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required |  |
| min / max / step | number | 0 / 100 / 1 |  |
| value / defaultValue / onChange | number | min |  |
| formatValue | (n) => string | String | Shown next to the label and used as `aria-valuetext`. |
| marks | number[] | none | Labels under the track. |

## States
default · hover · focus-visible (ring on the thumb) · disabled

## Accessibility
- Native `<input type="range">`: arrow keys, Page Up/Down, Home/End.
- The formatted value is announced, not just the raw number.

## Content
- Format values with units: "$120 a night", "8 km".

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/slider.tsx` from this README, `SliderProps` in `index.d.ts`, `function Slider` in `bundle.js` and the `.fw-slider` styles, then import it everywhere. Don't swap in another library's Slider or build a one-off version in a page.
