<!--
Template for project/README.md. Replace every <…>. Delete this comment.
Rules (from the type's craft.md): no H1 title (the page shows the system name),
no build notes or provenance, imperative sentences that NAME tokens, styles and
assets. This is what every later agent reads first.
-->
<One paragraph: what <Name> is, who it is for, and the three personality words, in the brand's voice.>

## Agent rules

Read these before building anything with <Name>. They override habits and defaults.

**Always**
- Use semantic tokens (`text`, `surface`, `primary`, `primary-text`…), never raw steps (`primary-600`) or hex values.
- Text on a fill uses that fill's `on-*` token. Text on `*-soft` uses `*-text`.
- One `primary` action per view. Destructive actions use `danger` and name the object.
- Pair every status color with an icon or a word.
- Show keyboard focus with `focus-ring`; never remove it.
- Use the `Icon` set; no emoji in UI.
- Write sentence case, verb + object buttons, and errors that say how to fix (see Content).

**Never**
- Decorative gradients, glassmorphism, neon glows, colored left-border cards.
- Placeholder text as a label; "Submit", "OK", "Click here".
- Spacing, radius or font sizes off the scales.
- Nested modals; toasts for errors that need action.
- <Any other base rule most at risk for this brand.>

**Brand don'ts**
- <AP-BRAND-01: Don't …: why (the user's words in quotes when it came from them).>
- <AP-BRAND-02: …>

**Intentional exceptions** (requested by <owner>; keep them)
- <AP-…: what, where, why. Or "None.">

## Color

<2–4 sentences on how the palette is used: the role of primary, secondary,
accent, neutral and status, naming tokens. Then the rules:>
- Page background `bg`; containers `surface`; floating layers `surface-raised` + `shadow-md`.
- Body text `text`; secondary text `text-muted`; links `link`, always underlined.
- <primary: where it appears in this product.> <secondary: …> <accent: …>
- Status: `success`, `warning`, `danger`, `info`, each with `-soft` backgrounds and `-text` for words and icons.
- Dark theme: <one line on what changes.>

## Type

| Font file | Family | Weights | Used for |
|---|---|---|---|
| `fonts/<file>` | <Family> | <range> | <styles> |

<Families and why, one line each. Then which style for what:>
- Page titles `h1`; sections `h2`; card and dialog titles `h3`; body `body`; helper text `body-sm` in `text-muted`; labels and buttons `label`; metadata `caption`.

## Space, shape and elevation

- Spacing: 4px base. <Component padding, card padding, section gaps, page margins, naming tokens.>
- Radius: <which radius for which component.>
- Elevation: <borders or shadows at rest; which shadow for which layer.>
- Density: <comfortable/compact; control heights `size-control-*`.>

## Motion

<Durations and easings by token; what animates and what never does; reduced motion.>

## Iconography

<Lucide (or the user's set): stroke width, size tokens, when icons are decorative vs labelled, the domain icons by their Lucide names, any custom icons. Point to lucide.dev/icons for names.>

## Brand assets

<Logo files and their ink and clear-space, or: "No logo provided: set the name in `<display face>` at `h3` weight 600. Don't draw a mark.">

## Components

<One line on how to load and use them (namespace `window.<Namespace>`, React 18).
Then a short map: Actions (Button, IconButton, Link), Forms (…), Navigation (…),
Feedback (…), Overlays (…), Data display (…). Each component's README has props,
states, accessibility and content rules.>
