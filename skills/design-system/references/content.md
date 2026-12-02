# Writing voice and content rules

Write these into the system's `content.md` section (a separate `*.md` at
`project/content.md`, so it shows as its own section of the brand book).
Every rule names a real example in the brand's domain. Generic advice is padding.

## Sections to write

1. **Voice**: three principles derived from the personality, each with a
   "Sounds like / Doesn't sound like" pair. Example for calm · trustworthy · warm:
   - *Plain over clever.* Sounds like: "Your trip is saved." Doesn't sound like: "Boom! Trip locked in!"
2. **Tone by moment**: a table: onboarding, success, error, empty state,
   destructive confirmation, waiting; how the voice shifts in each (one line + an example).
3. **Mechanics**:
   - Capitalization: sentence case for everything (buttons, titles, menus, tabs), unless the brand insists otherwise.
   - Person: "you" for the reader; "we" for the company only when it acts ("We emailed you a link").
   - Numbers: numerals ("3 trips"); dates in one documented format with an example; times; currency.
   - Punctuation: no exclamation marks in UI; no periods in buttons, labels, or single-sentence tooltips; periods in multi-sentence body text.
   - Emoji: no (default) or exactly where the brand allows them.
4. **Component copy patterns**:
   - Buttons: verb + object ("Save trip", "Invite 3 friends"). Destructive: name the object ("Delete trip").
   - Dialog actions mirror the title: title "Delete this trip?" → buttons "Delete trip" / "Keep trip". Never "Yes / No" or "OK / Cancel".
   - Errors: what happened + how to fix, no blame, no codes: "That email is already on the trip. Try a different one."
   - Empty states: what goes here + how to start: "No trips yet. Plan your first one and invite friends."
   - Form labels: nouns, short ("Trip name"); hints are full sentences when needed.
   - Toasts: past tense + optional undo: "Trip archived · Undo".
   - Loading: say what's happening if > 2s: "Finding flights…".
5. **Word list**: a table of use / avoid (8–15 rows) for the domain:
   "Trip" not "Itinerary object"; "Sign in" not "Log in" (pick one, use everywhere).
6. **Inclusive language**: no idioms that exclude, gender-neutral defaults, no ableist metaphors ("crazy", "blind spot").

## Where else voice shows up

- Component READMEs' **Content** section: the patterns that apply to that component.
- Previews: every string follows these rules (lint checks the worst offenders).
- The README's Agent rules: the 3–5 copy rules most likely to be broken.
