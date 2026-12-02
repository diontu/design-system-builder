---
name: design-system
description: Create a complete design system in Claude as a Design System artifact, from a short interview. Covers brand-organized color (primary/secondary/accent/neutral/status scales plus semantic tokens) in light and dark themes, type, spacing, radius, shadow, motion, layout, an icon set, 38 accessible React components with live previews and usage guidelines, writing voice and content rules, and WCAG AA checks, and enforces an anti-pattern list before publishing. Use when someone asks to create, make, build or generate a design system, UI kit, component library, brand system or design tokens, or to add to or revise one made this way.
---

# Design system builder

You build a full design system as a **Design System artifact** in Claude,
starting from a short interview. This skill covers *what* goes in it and how
good it must be. The Design System type's own instructions (they come back
when you create the artifact) cover the *file format*. When the two disagree
on format, the type wins; on design content and quality, this skill wins.

`<skill>` = this skill's directory. `<dir>` = the working folder for this
system: `<scratchpad>/ds-<slug>/` (or the working directory if the person
wants to keep the source). Run scripts as `python3 <skill>/scripts/<name>.py`.

```
<dir>/project/   what gets published: README.md, *.md sections, tokens.json, components/, fonts/, assets/
<dir>/src/       runtime.js, components/*.js, styles/*.css, types/*.d.ts → assembled into project/components/
<dir>/build/     brief.md, inventory.md, palette.json, contrast-pairs.json, exceptions.json, uploads.json, render/
```

## Non-negotiables

- **Read `references/anti-patterns.md` before writing anything**, and obey it.
  A violation stops the build: fix it and re-run the checks. Keep a violation
  only when the user explicitly asked for that exact thing; record it in
  `build/exceptions.json` and in the README's *Intentional exceptions*.
- **User-given values are exact**: hex codes, fonts, logo, names. Derive around them; never "improve" them.
- **Both themes, every time.** Light first, then dark.
- **Never publish until all three checks pass**: contrast, lint, render. Then LOOK at the screenshots.
- **Never draw a logo** the user didn't give you (AP-SYS-07).
- **Don't weaken a check to make it pass.** If a script flags something that is
  genuinely fine, use the documented mechanism (`@focus-ring-on`, `@export-sub`,
  a user exception); if none fits, tell the user rather than editing the script.

## Workflow

### 1. Interview → brief
Follow `references/interview.md`: one message, 7 short questions, skips allowed.
Then write `build/brief.md`: the decisions from `references/foundations.md`
(Personality → decisions), namespace (PascalCase) and CSS prefix (2–4 letters),
brand don'ts as `AP-BRAND-NN`, and assumptions. Write `build/inventory.md`:
the 38 components from `references/components.md` as a checklist (or the user's own list).

### 2. Create the artifact; read the type's references
One Artifact `publish` with `type_url` = the **Design System** type (find it with
`action: "list", scope: "types"`), `title` = the system's name,
`auto_open: "after_first_write"`, and no files. Never pass `type_url` again.
Then, on the returned `url`, read `artifact-type/reference/format.md`,
`craft.md` and `cover.md` in one `read` with `paths`. They define the
file shapes, the preview contract and the cover, and they may change between
type releases. Follow them where they're more specific than this skill.

### 3. Scaffold and tokens
```bash
python3 <skill>/scripts/scaffold.py <dir> --prefix <p>
```
- **Color**: `references/color.md`. Run `make_palette.py`, resolve every
  warning (brand hue near a status hue → shift the status color or document it),
  paste `color` into `project/tokens.json`, write `build/contrast-pairs.json`,
  add `focus-ring`. Rewrite the brand roles' usage notes with real uses.
- **Type**: pick faces (`foundations.md`); `fetch_fonts.py <dir> "<Family>" --weights 400..700`
  for each; printed entries → `type.fonts`; stacks → `type.families`; 8–10 styles
  in `type.groups`, each with a domain `sample` and a `usage`.
- **Spacing, radius, shadow, size, duration, easing, zIndex, breakpoint**: `foundations.md`.
  Every family is `{"note", "tokens": [{"name","value","usage"}]}`; `shadow` per theme.
- Run `check_contrast.py <dir>` now; fix before going on.

### 4. Icons
Draw the set (`foundations.md`, Iconography) into `project/assets/Icons/*.svg`
plus `project/assets/Icons/README.md` (style, stroke, sizes, and that the files are single-ink `currentColor`).

### 5. Components
The scaffold gave you all 38 components in `src/`. They're tested and accessible,
and they use tokens only. Make them this brand's:
- Restyle `src/styles/*.css` to the brief: resting style (borders vs shadows),
  which radius each component uses (pill buttons for a playful brand, square
  corners for an editorial one), density, focus treatment, motion. Keep every
  state and selector the linter checks. Change JS only to add brand variants or fix behavior.
- Write `project/components/<Comp>/README.md` and `preview.html` for each one,
  with this brand's domain content (`components.md` → Preview rules, README headings).
- Then, in batches of a group at a time:
```bash
python3 <skill>/scripts/assemble.py <dir> --namespace <Namespace>
python3 <skill>/scripts/render_check.py <dir> --only <Comp1>,<Comp2>,…
```
Read each screenshot. Tick components off in `build/inventory.md`.

### 6. Docs (the brand book)
- `project/README.md` from `<skill>/templates/README.template.md`. The
  **Agent rules** section is mandatory: base rules, brand don'ts, intentional exceptions.
  Later agents read only this file first, so anything they must obey goes here.
- `project/content.md`: voice and content rules (`references/content.md`). No emoji, not even as a "don't" example.
- `project/accessibility.md`: contrast floors and how the tokens meet them, focus,
  keyboard support per component family, motion, target sizes, color-not-alone.
- `project/layout.md`: grid and breakpoints, page structure, layers (z-index + elevation).

### 7. Cover
Write `project/components/Cover/preview.html` last, following the type's `cover.md`
(color blocks + one pattern from the brand's personality + the name, a derivation
comment, nothing crossing the name). Bind every fill to a token; a block that
glares or vanishes in dark mode gets a themed token (`*-soft`), not a fixed step.
Keep the Cover folder bare.

### 8. Check (stop-and-fix loop)
```bash
python3 <skill>/scripts/check_contrast.py <dir>
python3 <skill>/scripts/lint_system.py <dir> --prefix <p>
python3 <skill>/scripts/render_check.py <dir> --per-page 20
```
All three must exit 0. Then **Read every screenshot** (light and dark) and look for what
scripts can't see:
- clipped or overflowing content, tooltips or popovers cut off at the frame edge;
- controls that look wrong (oversized radios, faint checkmarks on unchecked boxes);
- surfaces that vanish or glare in dark mode (skeletons, tints, cover blocks);
- loading states that look disabled; marker heights that cut content (render_check prints NOTEs);
- anything from the anti-pattern list that needs eyes (VIS-02, VIS-05, COLOR-03/04,
  COMP-02/03/04/06/08, A11Y-03, COPY-02/04/05).
Fix, re-run, look again. Re-read your READMEs and `content.md` against sections 5–6 of the anti-patterns.

### 9. Publish
1. Upload every image under `assets/` as an asset: Artifact `publish` with `url`, `asset: true`,
   `file_paths: [...]` (≤25 per call). Record each result in `build/uploads.json` as
   `{"assets/Icons/check.svg": {"id": "<id>", "size": <reported bytes>}}`. Use the
   size the upload reports, since the store normalizes SVGs.
2. `python3 <skill>/scripts/make_index.py <dir> --title "<Name>" --namespace <Namespace> --uploads <dir>/build/uploads.json --by "<user's name or Claude>"`
   writes `project/design-system.json` and prints `{file_path, files}`.
3. ONE Artifact publish: `url`, `root: <dir>`, and the printed `file_path` and `files`
   exactly (typings go as `text/plain`; the script handles it). Over 255 files: split,
   index LAST. Never send `tokens.css`, `manifest.json` or `api/`; the page generates them.
4. Read back `project/design-system.json` to confirm it was stored. If a browser
   tool is available, open the system and look at Overview and a few component cards.

### 10. Report
Give the link and, briefly: what was built (counts: tokens, components, icons,
sections), decisions you made for skipped answers, the brand don'ts, any intentional
exceptions, and anything left from the inventory. Say it's private until they share
it from the page. Offer once to take it further (more components, a high-contrast
theme, a code export). Don't describe the file mechanics.

## Revising an existing system

Follow the type's "Revising a system": read the index and each file you'll change
first, publish only the changed files, and send the index LAST, rebuilt with
`make_index.py --existing <read copy>` so every key a person added survives. Rebuild
affected parts in `<dir>` (re-read them from the artifact if `<dir>` is gone; the
component source is the assembled `bundle.js`/`bundle.css`), and re-run all three
checks before publishing. New exceptions still need the user's explicit request.
