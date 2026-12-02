# Color: organized by role

## The structure

Two layers, both in `tokens.json` → `color.tokens` (one flat list; the page
groups rows by name stem):

**1. Palette scales**: raw steps, the same in both themes:

| role | purpose |
|---|---|
| `primary-50…950` | the main brand color |
| `secondary-50…950` | supporting brand color |
| `accent-50…950` | sparing highlight |
| `neutral-0…950` | grays tinted toward the brand (0 = white) |
| `success-…`, `warning-…`, `danger-…`, `info-…` | status |

**2. Semantic tokens**: what components use, with different values per theme (aliases into the scales):

| group | tokens |
|---|---|
| surfaces | `bg`, `surface`, `surface-raised`, `surface-sunken`, `surface-inverse`, `overlay` |
| text | `text`, `text-muted`, `text-disabled`, `text-inverse`, `link` |
| lines | `border` (decorative), `border-strong` (controls, 3:1), `focus` |
| each role R (primary, secondary, accent, success, warning, danger, info) | `R` (fill), `R-hover`, `R-active`, `on-R` (text on the fill), `R-soft` (tinted bg), `R-text` (R as text on surfaces and on R-soft) |

Role rules (write them into the README's color section):
- **primary**: the one main action per view, selected/active states, focus ring, links.
- **secondary**: secondary emphasis: selected chips/tabs backgrounds, illustration, charts. Not a second button color.
- **accent**: rare highlights ("New" badges, a data highlight). Never actions.
- **status**: only for status, always paired with an icon or a word (AP-COLOR-03).
- **neutral**: everything else; most of the UI is neutral.

## Generating it

```bash
python3 <skill>/scripts/make_palette.py --primary "#2f6b4f" [--secondary HEX] [--accent HEX] \
  [--neutral-hue DEG] [--neutral-chroma 0.012] [--success HEX …] --out <dir>/build/palette.json
```

It:
- builds 11-step OKLCH scales and keeps every given hex EXACT at its nearest step (reported as the anchor);
- picks semantic steps per theme by contrast: `on-R` is white or near-black, whichever reads better; hover/active move away from the label color; `R-text` and `text-muted` step until they reach 4.5:1 on every surface; `border-strong` and `focus` until 3:1;
- warns when a brand hue sits within 25° of a status hue.

Then:
1. Copy `color` from `palette.json` into `tokens.json` as is.
2. Write `palette.json`'s `pairs` into `<dir>/build/contrast-pairs.json`, and add a pair for every other text/background combination your components paint (e.g., `text` on `primary-soft` for a selected row, `on-primary` on `primary` is automatic).
3. Add `focusRing` to the `shadow` family as the `focus-ring` token.
4. Resolve every warning:
   - *derived secondary/accent*: fine if you meant it; otherwise pass your own hex.
   - *brand hue near a status hue*: either pass a shifted status color (`--success "#0f7d86"` teal when primary is green; `--danger "#c2410c"` burnt orange when primary is red), or keep the shared hue on purpose and record it in the README ("Success shares Fernway green; success messages always carry the check icon").

## Rewriting usage notes

The generated notes are correct but generic. Rewrite the brand role notes
with the brand's real use ("Primary: the 'Plan trip' and 'Save' actions, the
selected day in the calendar"). Keep the grounds they name: the contrast check
depends on them.

## Dark theme principles (already encoded; don't undo them)

- Surfaces step UP in lightness as they rise (bg 950 → surface 900 → raised 800).
- Brand fills move to lighter steps (300–400) with near-black `on-*` text.
- Never pure `#000` surfaces or pure `#fff` body text (AP-COLOR-05).
- Shadows get darker and tighter; elevation is shown mostly by surface lightness.
