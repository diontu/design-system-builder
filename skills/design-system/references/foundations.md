# Foundations: from personality to tokens

Every value below is a decision, written into `build/brief.md` and then
`tokens.json`. Pick from the brief's personality; when two words conflict,
the audience and context decide.

## Personality → decisions

| Personality cues | Density | Radius (sm/md/lg) | Resting style | Motion | Derived don'ts |
|---|---|---|---|---|---|
| calm, trustworthy, dependable, clinical | comfortable | 6/10/16 | borders, light shadows on floating layers | 150–200ms, ease-out, no bounce | no bouncy motion; no saturated full-bleed color blocks |
| precise, technical, pro, data-heavy | compact | 2/4/8 | borders, no resting shadows | 100–150ms, linear-ish | no decorative illustration in product UI; no rounded "bubbly" controls |
| warm, friendly, playful, approachable | comfortable | 10/16/24, pill buttons | soft shadows | 200–260ms, gentle overshoot allowed | no sharp 0px corners; no cold blue-gray neutrals |
| bold, loud, energetic, youthful | comfortable | 0/0/0 or 999 pills, one rule | flat, hard offset shadows allowed | 120–180ms snappy | no timid pastel primaries; no thin 300-weight type |
| elegant, premium, editorial, quiet | spacious | 0/2/4 | hairline borders, no shadows | 250–350ms, slow ease | no bright status colors outside status use; no pill buttons |
| simple, minimal, focused | comfortable | 4/8/12 | borders | 150ms | no more than one accent per view |

## Color

Run `scripts/make_palette.py` (see `color.md`). Decide before running:
- **Primary**: the user's hex, or one you choose from the personality.
- **Secondary**: supports primary (analogous hue or a deep neutral-ish tone); never a second CTA color.
- **Accent**: rare highlight, usually complementary; pass it explicitly when the personality calls for restraint (lower chroma).
- **Neutral hue**: tinted toward primary by default (`--neutral-chroma 0.008–0.016`); pure gray (`0`) for technical brands.

## Type

Choose 1–2 families (plus mono when the product shows code or numbers in tables).
Fetch real files with `scripts/fetch_fonts.py`. Avoid the overused list in AP-VIS-07 unless the user chose it.

| Personality | Good pairings (display / body) |
|---|---|
| calm, trustworthy | "Source Serif 4" / "Source Sans 3" · "Newsreader" / "Public Sans" · "Figtree" (one family) |
| precise, technical | "IBM Plex Sans" + "IBM Plex Mono" · "Geist" + "Geist Mono" · "Space Grotesk" / "IBM Plex Sans" |
| warm, friendly | "Fraunces" / "Nunito Sans" · "Bricolage Grotesque" / "DM Sans" · "Outfit" (one family) |
| bold, loud | "Archivo" (wide, 800) / "Archivo" · "Syne" / "Manrope" · "Anton" / "Work Sans" |
| elegant, editorial | "Instrument Serif" / "Instrument Sans" · "Playfair Display" / "Libre Franklin" · "Cormorant" / "Karla" |
| simple, minimal | "Manrope" · "Plus Jakarta Sans" · "Onest" (one family) |

**Font files go first.** The page lists `fonts/` after the type groups, so make the
FIRST group `{"name": "Font files", …}` with one style per family: `name` = the family,
`family` = its key, `fontSize` 24px, `fontWeight` its range ("400 700"), `sample`
"<Family> · fonts/<file> · <weights>", and `usage` naming the styles that use it and its
license. Start the README's Type section with the same files as a table. (Lint checks this.)

Type scale: 8–10 styles in `type.groups`, ratio ~1.2 (compact) to 1.25 (spacious):

| style | size / line | weight | use |
|---|---|---|---|
| display | 40–56 / 1.1 | display 600–700 | page heroes, the cover |
| h1 | 32 / 40 | 600 | page titles |
| h2 | 24 / 32 | 600 | section titles |
| h3 | 20 / 28 | 600 | card and dialog titles |
| body-lg | 17–18 / 28 | 400 | intro paragraphs |
| body | 15–16 / 24 | 400 | default text (never below 14) |
| body-sm | 13–14 / 20 | 400 | helper text, table cells in compact systems |
| label | 13–14 / 20 | 500–600 | form labels, buttons |
| caption | 12 / 16 | 500 | metadata, badges |
| code | 13–14 / 20 | mono 400 | code, IDs |

Every style gets a `sample` in the brand's domain and a `usage` note.
`bundle.css` sets font sizes ONLY from these sizes (AP-SYS-02).

## Spacing (`spacing` family)

4px base (no dotted names like `space-0.5`: the page CSS-escapes the dot): `space-1` 4, `space-2` 8, `space-3` 12, `space-4` 16,
`space-5` 20, `space-6` 24, `space-8` 32, `space-10` 40, `space-12` 48, `space-16` 64.
Compact systems may drop 20; spacious ones add `space-20` 80, `space-24` 96.
Usage notes say what each is for (icon gap, control padding, card padding, section gap, page margin).

## Radius (`radius` family)

`radius-none` 0, `radius-sm`, `radius-md`, `radius-lg` from the table, `radius-full` 9999px.
README states the mapping: inputs/buttons → md, cards/dialogs → lg, badges/tags → sm or full.

## Shadow (`shadow` family, per theme)

`shadow-sm` (cards at rest, if the style uses shadows), `shadow-md` (popovers, menus),
`shadow-lg` (dialogs, drawers, toasts), `focus-ring` (from `make_palette.py`'s `focusRing`).
Dark theme: darker, tighter shadows (`#000000a0`-ish) plus a lighter surface step; light theme: tinted with the neutral hue at low alpha, never pure black at high alpha.

## Size (`size` family)

`size-control-sm` 32px, `size-control-md` 40px, `size-control-lg` 48px (compact: 28/36/44),
`size-icon-sm` 16px, `size-icon-md` 20px, `size-icon-lg` 24px, `size-touch` 44px.

## Motion (`duration` and `easing` families)

The page has no motion section, so keep motion as two plain families:
`duration-fast` (100–150ms), `duration-base` (150–250ms), `duration-slow` (250–400ms);
`easing-standard` (`cubic-bezier(0.2, 0, 0, 1)`), `easing-enter` (`cubic-bezier(0, 0, 0, 1)`), `easing-exit` (`cubic-bezier(0.3, 0, 1, 1)`).
In `bundle.css` always write a fallback, `var(--duration-base, 200ms)`, and put
every transition inside `@media (prefers-reduced-motion: no-preference)`.

## Layers and layout

- `zIndex` family: `z-dropdown` 1000, `z-sticky` 1100, `z-overlay` 1300, `z-modal` 1400, `z-toast` 1500, `z-tooltip` 1600.
- `breakpoint` family: `bp-sm` 640px, `bp-md` 768px, `bp-lg` 1024px, `bp-xl` 1280px.
- `layout.md` section: 12-column grid, gutters per breakpoint (16/24/32), max content width, page margins.

## Iconography

**Default: [Lucide](https://lucide.dev)**, unless the user names another set or
provides their own icons (then use theirs, exactly). Lucide is a consistent
24×24, stroke-based, round-capped set under the ISC license.

```bash
python3 <skill>/scripts/fetch_icons.py <dir> --core <domain icons…> [--stroke 1.5|1.75|2]
```

- `--core` fetches the 27 icons the starter components use: `check`, `x`,
  `chevron-down/up/left/right`, `plus`, `minus`, `search`, `calendar`, `info`,
  `triangle-alert`, `circle-alert`, `circle-check`, `upload`, `ellipsis`, `menu`,
  `user`, `users`, `eye`, `eye-off`, `settings`, `trash-2`, `pencil`, `external-link`,
  `arrow-left`, `arrow-right`.
- Add 3–8 domain icons by their Lucide names (a travel app: `map-pin`, `plane`,
  `tent`, `wallet`; a finance app: `receipt`, `landmark`, `chart-line`). Look names up
  at lucide.dev/icons; the script reports any name that doesn't exist.
- Stroke width from the personality: 1.5 for elegant or calm brands, 1.75 for most,
  2 (Lucide's default) for bold or friendly ones. Use one width for the whole set.
- The script writes Lucide's ISC license into `assets/Icons/README.md`. Keep it there:
  the license requires the notice with every copy. Add the style notes above it.
- Use Lucide's names everywhere (components, docs, the README), so agents can
  look icons up at lucide.dev.
- No Lucide icon for a concept? Draw ONE custom icon in Lucide's style (24 grid,
  same stroke, round caps and joins, 2px padding), save it under a name Lucide
  doesn't use, and list it as custom in the icons README.
- Files go in `project/assets/Icons/<name>.svg` and are uploaded as assets;
  `assemble.py` also inlines them into the `Icon` component.
