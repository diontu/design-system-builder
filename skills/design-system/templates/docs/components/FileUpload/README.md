# FileUpload
A drop zone with a button for adding files, and a list that shows upload progress, success and errors.

## When to use
- {{Adding photos, tickets and receipts to a trip.}}

## When not to use
- A single avatar image: use an `Avatar` with an edit `IconButton`.

## Props
| prop | type | default | notes |
|---|---|---|---|
| label | ReactNode | required |  |
| hint | string | none | Accepted types and size limit in words. |
| accept / multiple | string / boolean | none / false |  |
| files | Array<{name,size,progress,error}> | [] | The app owns upload state. |
| onFiles / onRemove | functions |  |  |

## States
empty · drag-over (`primary-soft`) · uploading (progress bar) · done (check icon) · file error · disabled

## Accessibility
- The "Choose files" control is a real file input, reachable by keyboard; drag and drop is an extra, not the only way.
- Each remove button names the file: "Remove tram-28.png".

## Content
- File errors say what to do: "Videos aren’t supported yet. Upload a photo instead."
