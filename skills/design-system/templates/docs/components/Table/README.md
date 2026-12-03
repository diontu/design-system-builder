# Table
{{A table compares rows of structured data, like shared expenses, with sorting and selection.}}

## When to use
- Data people scan or compare across columns: {{expenses, bookings, members.}}

## When not to use
- One item's details: use a definition list or a card.
- Phones with more than 3 columns: switch to a list of cards.

## Props
| prop | type | default | notes |
|---|---|---|---|
| columns | Array<{key, header, align, sortable, width, render}> | required | Numbers `align: 'end'`. |
| rows | Row[] | required |  |
| rowKey | string | 'id' |  |
| caption | ReactNode | none | Names the table. |
| sortKey / sortDir / onSort |  | none | The app sorts; the table shows state. |
| selectable / selected / onSelectChange |  | false | Header checkbox selects all. |
| empty | ReactNode | "Nothing here yet." | Say what goes here. |
| density | 'comfortable' \| 'compact' | 'comfortable' |  |

## States
row hover · row selected (`primary-soft`) · column sorted (`aria-sort`) · empty

## Accessibility
- Real `<table>` with `<th scope>`, a caption, and `aria-sort` on sortable headers.
- Sort headers are buttons; row checkboxes are labelled "Select <first cell>".

## Content
- Column headers are short nouns; amounts include currency; dates use one format.
