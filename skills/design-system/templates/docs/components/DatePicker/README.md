# DatePicker
A date field that opens a keyboard-friendly calendar, with min/max limits and a today marker.

## When to use
- Picking a specific day: arrival, departure, a dinner booking.

## When not to use
- Dates people know by heart (birthdays): use three short fields or a `TextField`.
- Picking a range: use two DatePickers labelled "Arrival" and "Departure".

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required | Always visible; never replaced by a placeholder. |
| hint | ReactNode | none | One helpful sentence, in `text-muted`. |
| error | string | none | Replaces the hint; says what happened and how to fix it. |
| required | boolean | false | Adds "(required)" to the label. Mark the few required fields, not the many optional ones. |
| value / defaultValue / onChange | ISO "YYYY-MM-DD" | null |  |
| min / max | ISO date | none | Days outside are disabled and struck through. |
| locale | string | 'en-US' | Month and weekday names. |

## States
closed · open · day hover · day focus-visible · today (bold, underlined) · selected (`primary`) · disabled day · error

## Accessibility
- The field is a button with `aria-haspopup="dialog"`; the calendar is a `grid`.
- Arrow keys move by day and week, Enter picks, Escape closes and returns focus.
- Each day has a full label ("Wednesday, October 14, today").

## Content
- Show dates as "Wed, Oct 14, 2026" in the field; never ambiguous numeric dates like 10/14.

## Implementation
- This system's own component, React only, no other library.
- In a repo: build it once as `components/ui/date-picker.tsx` from this README, `DatePickerProps` in `index.d.ts`, `function DatePicker` in `bundle.js` and the `.fw-date-picker` styles, then import it everywhere. Don't swap in another library's DatePicker or build a one-off version in a page.
