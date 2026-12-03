---
name: design-system
description: Create a complete, opinionated design system in Claude as a Design System artifact, from a short interview. Covers brand-organized color (primary/secondary/accent/neutral/status scales plus semantic tokens) in light and dark themes, type, spacing, radius, shadow, motion, layout, Lucide icons, 38 accessible React components with live previews and usage guidelines, writing voice and content rules, and WCAG AA checks, and enforces an anti-pattern list before publishing. Use when someone asks to create, make, build or generate a design system, UI kit, component library, brand system or design tokens, or to add to or revise one made this way.
---

# Design system builder

You build a full design system as a **Design System artifact** in Claude,
starting from a short interview. This skill covers *what* goes in it and how
good it must be. The Design System type's own instructions (they come back
when you create the artifact) cover the *file format*. When the two disagree
on format, the type wins; on design content and quality, this skill wins.

`<skill>` = this skill's directory. `<dir>` = the working folder for this
system: `<scratchpad>/ds-<slug>/` (or the working directory if the person
wants to keep the source). Run scripts as `<python> <skill>/scripts/<name>.py`, where
`<python>` is the command the requirements check printed (step 0).

```
<dir>/project/   what gets published: README.md, *.md sections, tokens.json, components/, fonts/, assets/
<dir>/src/       runtime.js, components/*.js, styles/*.css, types/*.d.ts → assembled into project/components/
<dir>/build/     brief.md, inventory.md, palette.json, contrast-pairs.json, libraries.json, exceptions.json, uploads.json, render/
```

## Non-negotiables

- **Read `references/anti-patterns.md` before writing anything**, and obey it.
  A violation stops the build: fix it and re-run the checks. Keep a violation
  only when the user explicitly asked for that exact thing; record it in
  `build/exceptions.json` and in the README's *Intentional exceptions*.
- **User-given values are exact**: hex codes, fonts, logo, names. Derive around them; never "improve" them.
- **Both themes, every time.** Light first, then dark.
- **Never publish until all three checks pass**: contrast, lint, render. Then LOOK at the screenshots.
  A render check that couldn't run (no browser) has not passed.
- **Build on the libraries the starter uses.** NavBar is shadcn/ui Navigation Menu (Radix), Tooltip is
  shadcn/ui Tooltip (Radix), Drawer is shadcn/ui Drawer (vaul), Table is TanStack Table v8 (shadcn's
  Data Table pattern). They ship pre-built in `project/components/lib/`: restyle these components,
  never swap in hand-rolled versions or other libraries.
- **Never draw a logo** the user didn't give you (AP-SYS-07).
- **Don't weaken a check to make it pass.** If a script flags something that is
  genuinely fine, use the documented mechanism (`@focus-ring-on`, `@export-sub`,
  a user exception); if none fits, tell the user rather than editing the script.

## Workflow

**Read once, up front, in a single batch** (one tool call): `references/anti-patterns.md`,
`foundations.md`, `color.md`, `components.md`, `content.md`, `templates/README.template.md`,
and `references/interview.md` unless you already have a brief. Read the type's references
in one more call right after step 2. Don't open `templates/docs/`, `templates/starter/` or
`src/` to learn how they work: `build/copy-guide.md`, the dials comment and the scripts'
messages tell you what you need.

### 0. Requirements (before the interview)
Run the requirements check with a plain shell; it needs no Python:
- macOS, Linux: `sh <skill>/scripts/preflight.sh`
- Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File <skill>\scripts\preflight.ps1`

It ends with `READY python=<command> browser=<path>`: use that `<command>` as `<python>`
everywhere below. Otherwise it prints a `MISSING` line for each gap with the install
command for this machine. Show the person those lines verbatim and ask them to run the
commands (in Claude Code they can type `! <command>`), or offer to run them yourself once
they agree; installs may ask for their password. Then run the check again. Don't start the
interview until it says READY. Node is never needed. Safari can't render headless, so a Mac
with only Safari needs Chrome (the check says how). `DS_BROWSER=<path>` points the checks at
a browser installed somewhere unusual.

### 1. Interview → brief
Follow `references/interview.md`: one message, 7 short questions, skips allowed.
Then write `build/brief.md`: the decisions from `references/foundations.md`
(Personality → decisions), namespace (PascalCase) and CSS prefix (2–4 letters),
brand don'ts as `AP-BRAND-NN`, and assumptions. Write `build/inventory.md`:
the 38 components from `references/components.md` as a checklist (or the user's own list).

### 2. Create the artifact; read the type's references
Artifact tools come in two shapes depending on the client. Use whichever this session has:

| Step | One `Artifact` tool | Separate artifact tools |
|---|---|---|
| Find the type | `action: "list", scope: "types"` | `list_types` (query "Design System") |
| Create | `publish` with `type_url`, `title`, `auto_open: "after_first_write"`, no files | `create_from_type` with the type's `slug` and `title` |
| Read the type's references | `read` with `paths` | `read_file` with `paths` |

Create it ONCE, titled with the system's name; never create from the type again.
Then read `artifact-type/reference/format.md`, `craft.md` and `cover.md` in one call.
They define the file shapes, the preview contract and the cover, and they may change
between type releases. Follow them where they're more specific than this skill.

### 3. Setup (one command)
Pick the decisions first (`foundations.md`, `color.md`): fonts, radius scale, durations,
the domain's extra Lucide icons, and any status colors to shift. Then:
```bash
<python> <skill>/scripts/build.py setup <dir> --name "<Name>" --prefix <p> --namespace <Namespace> \
  --display "<Display face>" --display-kind serif|sans --body "<Body face>" [--mono "<Mono>"] \
  --radius <sm,md,lg px> --duration <fast,base,slow ms> --icons <domain icons,…> [--stroke <w>] \
  --primary <hex> [--secondary <hex>] [--accent <hex>] [--neutral-hue <deg>] [--neutral-chroma <c>] \
  [--success|--warning|--danger|--info <hex>]
```
It scaffolds `src/` (all 38 components), copies the libraries NavBar, Tooltip, Drawer and Table
are built on into `project/components/lib/` (listed in `build/libraries.json`), makes the
palette, downloads the fonts and Lucide icons, and writes `project/tokens.json` (colors, foundations, type with the
"Font files" group first), `build/contrast-pairs.json`, `build/docs/` (the component
README and preview templates), `build/copy.json` and `build/copy-guide.md`. Don't redo any of that by hand.
- Status colors that sit too close to a brand hue are moved automatically within their
  own color family and reported as SHIFTED; mention those in the README's Color section.
- A WARNING means there was no clean automatic fix (e.g. a red brand vs `danger`): decide
  it (re-run setup with the status flag) or keep it and say why in the README.
- Then edit `project/tokens.json` in place, with small edits, not a rewrite: the brand roles'
  usage notes (real uses in this product), and any foundation value the brief changes.
  The `{{…}}` notes and type samples in it are filled from `copy.json` in step 5.

### 4. Brand dials
The components read a handful of dials at the top of `src/styles/00-base.css`:
radius per kind of element (`--<p>-radius-control/-button/-item/-popup/-container/-chip`),
resting style (`--<p>-resting-border/-shadow`) and label weight. Set them from the
brief (pill buttons for a playful brand, small radii for an editorial one, shadow at rest
for a soft one). That's usually the whole restyle. Touch other CSS only for something
the dials can't express, and keep every state and selector the linter checks.
Change JS only to add brand variants or fix behavior. Add the icon style notes
(stroke, sizes, domain icons) to the top of `project/assets/Icons/README.md`.

### 5. Docs: rewrite the copy, not the files
`build/copy.json` holds every piece of example wording from the templates, keyed by
component, by doc (`accessibility.md`, `layout.md`) and `tokens` (type samples and notes).
The values start as a sample trip-planner brand's wording. Read `build/copy-guide.md`
(each key on the line where it appears), then **rewrite every value for this brand's
domain and voice** in one pass (one Write of the whole of `copy.json`); keep the keys. Rules:
- `WRITE: …` keys are instructions: replace them with real text for this brand.
- `icon:…` keys take a Lucide name that's in `assets/Icons` (add more with `setup --icons`).
- Keep values that belong together consistent: a Combobox query must still match an
  option label, a status compared in code uses one spelling, names repeat across a demo.
- Generic UI words are already outside `copy.json`; leave the structure alone.
- To change a component's doc beyond its wording (a brand variant, a removed prop),
  edit its template in `build/docs/components/<Comp>/`, never
  `project/components/<Comp>/`, which is regenerated.
- Icon README: also fix the icon count and stroke in its line 2 value.
`build.py check` (step 8) fills the templates. It fails if a value is empty or the
sample brand's wording is left. If a flagged word genuinely fits this brand (a budgeting
app says "budget"), pass `--allow budget`.

### 6. Docs (the brand book)
- `project/README.md` from `<skill>/templates/README.template.md`. The
  **Agent rules** section is mandatory: base rules, brand don'ts, intentional exceptions.
  Later agents read only this file first, so anything they must obey goes here.
- `project/content.md`: voice and content rules (`references/content.md`). No emoji, not even as a "don't" example.
- `project/implementation.md` comes from a template too: how to build with the system in a
  codebase (the libraries and the shadcn commands, where components live, how to reuse them,
  the token mapping for shadcn). Each component README ends with its own Implementation section.
- `project/accessibility.md` and `project/layout.md` come from templates (step 5). Their
  focus, keyboard, motion and layer facts match the starter components, and the contrast
  table is measured from the tokens. If you changed a component's behavior, edit
  `build/docs/project/accessibility.md` to match.

### 7. Cover
Write `project/components/Cover/preview.html` last, following the type's `cover.md`
(color blocks + one pattern from the brand's personality + the name, a derivation
comment, nothing crossing the name). Bind every fill to a token; a block that
glares or vanishes in dark mode gets a themed token (`*-soft`), not a fixed step.
Keep the Cover folder bare.

### 8. Check (stop-and-fix loop)
```bash
<python> <skill>/scripts/build.py check <dir>          # while iterating
<python> <skill>/scripts/build.py check <dir> --full   # once, before publishing
```
This fills the docs, assembles, and runs contrast, lint and render, printing only failures
and the screenshot paths. While iterating it renders only the previews whose inputs
changed (or failed last time), so the screenshots it prints are exactly the ones to look at.
The `--full` run must print ALL PASS before you publish.  Then **Read every screenshot** (light and dark) and look for what
scripts can't see:
- clipped or overflowing content, tooltips or popovers cut off at the frame edge;
- controls that look wrong (oversized radios, faint checkmarks on unchecked boxes);
- surfaces that vanish or glare in dark mode (skeletons, tints, cover blocks);
- loading states that look disabled; marker heights that cut content (render_check prints NOTEs);
- anything from the anti-pattern list that needs eyes (VIS-02, VIS-05, COLOR-03/04,
  COMP-02/03/04/06/08, A11Y-03, COPY-02/04/05).
Fix, re-run, look again. Re-read your READMEs and `content.md` against sections 5–6 of the anti-patterns.

### 9. Publish
1. Upload every image under `assets/` as an asset: `Artifact` `publish` with `url`,
   `asset: true`, `file_paths` (≤25 per call), or `upload_asset` with `slug` and
   `files: [{name, path}]` (≤10 per call). Record each result in `build/uploads.json` as
   `{"assets/Icons/check.svg": {"id": "<id>", "size": <bytes>}}`. Use the size the
   upload reports when it reports one (the store normalizes SVGs); otherwise give the bare id.
2. `<python> <skill>/scripts/make_index.py <dir> --title "<Name>" --namespace <Namespace> --uploads <dir>/build/uploads.json --by "<user's name or Claude>"`
   writes `project/design-system.json` (its `libraries` list React 18, then each library in
   `build/libraries.json`, in load order) and prints the file list in both shapes, the
   library files in `components/lib/` included.
3. ONE publish of everything it lists, the index included:
   - `Artifact` tool: `publish` with `url`, `root: <dir>`, and the printed `file_path` and `files`.
   - `publish_files`: `slug`, `base_version` (from the create result or `get_artifact`) and the
     printed `publish_files` list as `files` (patch mode, the default).
   Over the per-call file limit: split, index LAST. Never send `tokens.css`,
   `manifest.json` or `api/`; the page generates them. If the publish refuses the
   `.d.ts` typings, publish without them and say so in the report.
4. Read back `project/design-system.json` (`read` with `path`, or `read_file`) to confirm
   it was stored. If a browser tool is available, open the system and look at Overview
   and a few component cards.

### 10. Report
Give the link and, briefly: what was built (counts: tokens, components, icons,
sections), decisions you made for skipped answers, the brand don'ts, any intentional
exceptions, and anything left from the inventory. Say it's private until they share
it from the page. Offer once to take it further (more components, a high-contrast
theme, a code export). Don't describe the file mechanics.

## Revising an existing system

Follow the type's "Revising a system": read the index and each file you'll change
first (`list_files` / `read_file`, or the `Artifact` tool's `read`), publish only the changed files, and send the index LAST, rebuilt with
`make_index.py --existing <read copy>` so every key a person added survives. Swapping a whole asset group
(e.g. moving to Lucide) adds `--replace-group Icons`; old uploads stay in the store, and only their
index records go. Rebuild
affected parts in `<dir>` (re-read them from the artifact if `<dir>` is gone; the
component source is the assembled `bundle.js`/`bundle.css`), and re-run all three
checks before publishing. New exceptions still need the user's explicit request.
A system made before library support keeps its hand-written NavBar, Tooltip, Drawer and Table
until someone asks to move them; then run `build.py setup` on `<dir>` again (it adds
`components/lib/` and `build/libraries.json` when they're missing) and copy those components'
parts from `templates/starter/` and `templates/docs/`.
