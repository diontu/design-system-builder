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
| columns | Array<{key, header, align, sortable, sortValue, width, render}> | required | Numbers `align: 'end'`. `sortValue` when the shown text doesn't sort right. |
| rows | Row[] | required |  |
| rowKey | string | 'id' |  |
| caption | ReactNode | none | Names the table. |
| defaultSortKey / defaultSortDir |  | none | The table sorts by itself from here. |
| sortKey / sortDir / onSort |  | none | Controlled sorting. |
| manualSorting | boolean | false | Rows arrive sorted (server-side); the table shows the state only. |
| selectable / selected / onSelectChange |  | false | Header checkbox selects all. |
| empty | ReactNode | "Nothing here yet." | Say what goes here. |
| density | 'comfortable' \| 'compact' | 'comfortable' |  |

## States
row hover · row selected (`primary-soft`) · column sorted (`aria-sort`, chevron) · some rows selected (header checkbox indeterminate) · empty

## Accessibility
- Real `<table>` with `<th scope>`, a caption, and `aria-sort` on sortable headers.
- Sort headers are buttons; row checkboxes are labelled "Select <first cell>".

## Content
- Column headers are short nouns; amounts include currency; dates use one format.

## Implementation
- Built on the **shadcn/ui Data Table** pattern: `@tanstack/react-table` v8 holds the state (sorting, selection; filtering and pagination when needed), this system's table markup and styles render it.
- In a repo: `npx shadcn@latest add table checkbox` and `npm install @tanstack/react-table@8`. Build one `components/ui/data-table.tsx` that takes TanStack `ColumnDef`s and renders with `useReactTable`, `getCoreRowModel`, `getSortedRowModel` and `flexRender`, styled as here. Every table in the app uses it; columns are defined next to the page that shows them.
