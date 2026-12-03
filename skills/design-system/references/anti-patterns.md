# Anti-patterns: what a design system must not contain

Read this before writing any token, component or doc, and again before the
final checks. Every rule has an ID. `scripts/lint_system.py` checks the ones
marked **[lint]** automatically; the rest you check by reading your own files
and LOOKING at the render-check screenshots.

## How enforcement works

1. **A violation stops the build.** Fix it, re-run the checks, and only then
   publish. Never publish with a known violation and a note saying "should fix".
2. **The one exception: the user asked for it.** If the user explicitly
   requested something on this list ("I want gradient buttons", "use pure black
   on white"), keep it. Record it in `build/exceptions.json`:
   ```json
   [{"rule": "AP-VIS-01", "scope": "Button", "reason": "User asked for gradient primary buttons", "requested": "interview, question 4"}]
   ```
   `scope` is a component name, a token name, `"fg on bg"` for a contrast pair,
   or `"*"`. Copy each exception into the README's **Agent rules → Intentional
   exceptions** so later agents don't "fix" it. Only the user creates exceptions.
   A rule you merely find inconvenient is not an exception.
3. **Brand don'ts** come from the interview (question 7, plus what the
   personality rules out). They get IDs `AP-BRAND-01…` in `build/brief.md`,
   are enforced the same way, and go in the README's Agent rules.

Format of each rule: **Don't** / *Why* / **Do instead**.

---

## 1. Visual clichés (looks AI-generated)

**AP-VIS-01 [lint]: Don't** use decorative gradients: purple-to-blue,
"aurora" meshes, gradient text, gradient buttons or borders.
*Why:* the most recognizable marker of generated UI; it makes the brand anonymous.
**Do instead:** solid fills from the palette. Depth comes from surface steps and shadow tokens.

**AP-VIS-02: Don't** use glassmorphism (frosted translucent panels,
backdrop blur) or neon glows (colored outer `box-shadow` halos).
*Why:* hurts legibility, depends on what's behind it, dates quickly.
**Do instead:** opaque `surface-raised` + a `shadow-*` token.

**AP-VIS-03 [lint]: Don't** use emoji as icons, bullets or decoration in
components, previews or docs.
*Why:* rendering differs by platform, screen readers read them aloud, tone becomes unserious.
**Do instead:** the system's `Icon` set (Lucide by default). Emoji only if the brand voice says so (that is an exception).

**AP-VIS-04 [lint]: Don't** use a colored left-border accent on cards or
callouts (`border-left: 4px solid …`).
*Why:* a stock AI-template trope.
**Do instead:** Alert uses a tinted `*-soft` fill + icon; Card uses `border` or a shadow.

**AP-VIS-05: Don't** put shadows on everything, or stack border + shadow + tint on one element.
*Why:* everything floats, so nothing does; hierarchy collapses.
**Do instead:** shadows only on floating layers (menus, popovers, dialogs, toasts) and optionally cards. Pick borders OR shadows as the system's resting style and say which in the README.

**AP-VIS-06 [lint]: Don't** use radius values outside the radius scale, or
mix sharp and round corners without a rule.
*Why:* random radii read as unfinished.
**Do instead:** every `border-radius` is a `var(--radius-*)` (or `0`/`50%`). The README states which radius goes where.

**AP-VIS-07: Don't** default to overused faces (Inter, Roboto, Poppins,
Montserrat, Open Sans) unless the user chose them.
*Why:* instant genericness; the type is half of a brand's voice.
**Do instead:** pick a face that matches the personality (`foundations.md` → Type).

**AP-VIS-08: Don't** fill previews with filler: fake stats ("10x faster"),
lorem ipsum, "John Doe", stock-photo placeholders.
**Do instead:** realistic content in the brand's domain (see AP-COPY-03).

## 2. Color misuse

**AP-COLOR-01 [lint]: Don't** hard-code colors in `bundle.css` or previews
(`#hex`, `rgb()`, `hsl()`, named colors other than `transparent`/`currentColor`/`inherit`).
*Why:* a value edited on the page can't reach it, and dark mode breaks.
**Do instead:** `var(--token)`. Missing a color? Add a token with a usage note.

**AP-COLOR-02 [lint]: Don't** use raw palette steps (`--primary-600`) in components.
*Why:* steps don't change per theme; semantic tokens do.
**Do instead:** semantic tokens (`--primary`, `--primary-text`, `--surface`…). Steps are for illustration and charts.

**AP-COLOR-03: Don't** use color as the only signal (red border alone for an
error, green dot alone for "online").
*Why:* about 1 in 12 men has a color-vision deficiency; grayscale and forced-colors modes erase it.
**Do instead:** pair color with an icon, a word, or a shape/weight change.

**AP-COLOR-04: Don't** let secondary or accent compete with primary:
two saturated fills side by side, accent on buttons, secondary as a second CTA color.
**Do instead:** primary = actions; secondary = supporting surfaces, tags, charts; accent = rare highlights. Write the role of each in the README.

**AP-COLOR-05: Don't** make dark mode by inverting light mode, or use pure
`#000` / pure `#fff` for large surfaces and body text in dark mode.
*Why:* inverted palettes vibrate, saturated hues glare on black, and pure white on pure black causes halation.
**Do instead:** dark surfaces from the neutral 800–950 steps, text from neutral 50–100, brand fills lightened to the 300–400 steps with dark `on-*` text (`make_palette.py` does this).

**AP-COLOR-06: Don't** use a status hue for brand meaning or vice versa
(a red brand used for "delete", a green primary that looks like "success")
without saying so.
**Do instead:** keep status hues 30°+ from brand hues, or document the shared hue and lean on icons + words.

**AP-COLOR-07 [lint]: Don't** put white text on a fill without an `on-*` token.
**Do instead:** every fill that carries text has `on-<fill>`; the checker verifies it in both themes.

## 3. Component anatomy

**AP-COMP-01 [lint]: Don't** ship a component without its states.
Interactive components need: default, hover, focus-visible, active/pressed, disabled.
Inputs add: filled, error, read-only. Async ones add: loading. Lists and tables add: empty.
*Why:* missing states get invented inconsistently by every consumer.
**Do instead:** style every state in `bundle.css` AND show the important ones in the preview.

**AP-COMP-02: Don't** use placeholder text as the label.
*Why:* it vanishes on typing, has low contrast, and screen readers may skip it.
**Do instead:** a visible `<label>` above the field; placeholder only for format hints ("name@company.com").

**AP-COMP-03: Don't** put two equally weighted primary buttons side by side,
or more than one primary action per view.
**Do instead:** one primary; the others secondary/ghost. Order follows the platform convention stated in the README.

**AP-COMP-04: Don't** style destructive actions as primary, or make them
one click with no undo or confirmation.
**Do instead:** a `danger` variant, confirmation via Dialog (with the object named: "Delete 3 trips?") or an undo toast.

**AP-COMP-05 [lint]: Don't** ship icon-only buttons without an accessible name.
**Do instead:** `IconButton` requires a `label` prop → `aria-label` + Tooltip.

**AP-COMP-06: Don't** nest modals, or open a modal from a modal.
**Do instead:** replace the content in place, use a Drawer, or move to a page.

**AP-COMP-07: Don't** use toasts for errors that need action or for anything
the person must read, and don't auto-dismiss toasts that have an action.
**Do instead:** inline errors next to the cause; Alert for page-level problems; toasts only for confirmations ("Trip saved") with optional Undo.

**AP-COMP-08: Don't** make near-duplicate components (Card / Tile / Panel /
Box all doing one job) or one-off variants for a single screen.
**Do instead:** one component with clear variants; say in its README when NOT to use it and what to use instead.

**AP-COMP-09: Don't** build custom controls that drop native behavior: a `div` button,
a custom select with no keyboard support, a checkbox that isn't an `input`.
**Do instead:** native elements (`button`, `input`, `select`, `dialog` semantics) styled; when custom (Combobox, Menu), follow the WAI-ARIA Authoring Practices pattern and support the keyboard.

## 4. Accessibility

**AP-A11Y-01 [lint, contrast]: Don't** ship text below 4.5:1 (3:1 for 24px+
or bold 19px+), or borders, focus rings and meaningful icons below 3:1,
in ANY theme. Placeholder and helper text count; disabled text is exempt.
**Do instead:** `check_contrast.py` must pass for every pair in `build/contrast-pairs.json`.

**AP-A11Y-02 [lint]: Don't** remove focus outlines (`outline: none`/`0`)
without a visible `:focus-visible` replacement on the same element.
**Do instead:** `box-shadow: var(--focus-ring)` on `:focus-visible` (it follows the radius), the ring 3:1 on every surface.

**AP-A11Y-03: Don't** make targets smaller than 24×24 CSS px (WCAG 2.2 AA),
and keep primary touch targets at 44×44.
**Do instead:** control heights from the `size-control-*` tokens; small icon buttons get padding, not a smaller hit area.

**AP-A11Y-04 [lint]: Don't** animate without a reduced-motion fallback.
**Do instead:** wrap transitions/animations in `@media (prefers-reduced-motion: no-preference)` or zero them under `reduce`.

**AP-A11Y-05: Don't** rely on hover for anything essential (tooltips that hold
the only copy of information, menus that open on hover only).
**Do instead:** tooltips repeat or supplement; menus open on click/Enter/Space.

**AP-A11Y-06: Don't** trap or lose focus: dialogs that don't move focus in,
don't return it on close, or let Tab escape behind the scrim.
**Do instead:** `useFocusTrap` from the runtime; Escape closes; focus returns to the trigger.

**AP-A11Y-07: Don't** set body text below 14px, or line-height below 1.4 for body.

## 5. Content and copy

**AP-COPY-01 [lint]: Don't** use vague labels: "Submit", "OK", "Click here",
"Yes/No" on dialogs, "Learn more" with no object.
**Do instead:** verb + object: "Save trip", "Delete 3 photos", "Invite friends".

**AP-COPY-02: Don't** write errors that blame ("You entered an invalid date"),
are technical ("Error 422"), or give no way forward.
**Do instead:** what happened + how to fix, in the brand voice: "That date is in the past. Pick a date from today on."

**AP-COPY-03 [lint]: Don't** use lorem ipsum, "Text here", "Label", "Title",
"Item 1/2/3" in previews.
**Do instead:** realistic content from the brand's domain, in the brand's voice.

**AP-COPY-04: Don't** mix capitalization: Title Case on some buttons, sentence case on others.
**Do instead:** one rule (default: sentence case everywhere), written in content.md.

**AP-COPY-05: Don't** use exclamation marks, "Oops!", "Uh-oh", or jokes in
errors, and don't use "please" as padding, unless the voice says so.

**AP-COPY-06: Don't** write empty states that only say "No data".
**Do instead:** what will appear here + the action that fills it ("No trips yet. Plan your first trip").

## 6. System hygiene

**AP-SYS-01 [lint]: Don't** use spacing values off the spacing scale
(13px, 22px) in padding, margin and gap.
**Do instead:** `var(--space-*)`. Borders (1–2px) and optical nudges are not spacing.

**AP-SYS-02 [lint]: Don't** use font sizes outside the type scale.
**Do instead:** every `font-size` matches a type style's size (or uses its class).

**AP-SYS-03: Don't** exceed ~8 type styles in daily use, 3 font families, or 4 weights.

**AP-SYS-04 [lint]: Don't** give a token without a usage note, or a usage note
that says nothing ("Primary color.").
**Do instead:** say where it's used and on what ("Secondary text, on bg and every surface").

**AP-SYS-05 [lint]: Don't** leave a component without its README (summary,
when to use, when not to, props, states, accessibility, content) or without a preview.

**AP-SYS-06: Don't** invent values that contradict the user's real sources.
When the user gave a hex, a font or a logo, it is exact: never "improve" it.
If it fails contrast, keep it for fills and derive an accessible text shade;
say so in the token note.

**AP-SYS-07: Don't** draw or approximate a logo the user didn't provide.
**Do instead:** set the name in the display face and note "No logo provided" under Brand assets.

## Brand don'ts (filled per system)

Written in `build/brief.md` during the interview step as `AP-BRAND-NN`, e.g.:

- **AP-BRAND-01: Don't** use red anywhere outside danger states. *Why:* the main competitor's color (user, Q7).
- **AP-BRAND-02: Don't** use bouncy or springy motion. *Why:* the personality is "calm, dependable" (derived).

Derived don'ts come from the personality words (`foundations.md` has the
mapping); the user's own don'ts are quoted as they said them.
