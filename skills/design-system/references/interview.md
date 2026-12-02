# The interview

Ask once, in ONE message, then build without further check-ins. Keep it short:
the person should be able to answer in under two minutes. Anything they skip,
you decide, and you say what you decided in the final report.

## Before asking

- If the request already answers a question ("a design system for Fernway, a
  calm green travel app"), don't ask it again; confirm it in one line instead.
- If they attached or named sources (a logo file, a brand PDF, a website, a
  repo), read them first and drop the questions they answer.
- If they said "just make it" / "don't ask", skip the interview and decide
  everything; still list your decisions at the end.

## The message

Use this shape (numbered, defaults in parentheses, "skip = I'll choose"):

> A few quick questions before I build your design system. Skip any and I'll choose.
>
> 1. **Name and one line about the product:** what is it and what does it do?
> 2. **Who uses it, and where?** (e.g., "busy clinic staff on desktop", "teens on phones")
> 3. **Personality, in three words:** (e.g., calm · precise · warm, or bold · playful · loud)
> 4. **Brand colors:** hex codes for primary, and secondary/accent if you have them, or "pick for me"
> 5. **Fonts:** names you use, or "pick for me"
> 6. **Logo:** a file path or URL, or "none yet"
> 7. **Anything to avoid?** (optional: a competitor's color, a style the brand hates, words you never use)

Use the AskUserQuestion tool only if the person prefers clickable choices; the
free-text questions (name, colors) work better as a plain message.

## Turning answers into the brief

Write `<dir>/build/brief.md` before any token. Sections:

```markdown
# Brief: <Name>
Product: …            Audience & context: …          Personality: w1 · w2 · w3
Namespace: <PascalCaseName>     CSS prefix: <2–3 lowercase letters>

## Decisions (from foundations.md, Personality → decisions)
Density: …   Radius: …   Resting style: borders | shadows   Motion: …
Type: display <face>, body <face>, mono <face>: why
Colors: primary <hex> (given|chosen: why), secondary …, accent …, neutral hue …
Status hues: default | shifted (why)
Voice: three principles (from content.md)

## Brand don'ts
- AP-BRAND-01: Don't … (user, Q7: "<their words>")
- AP-BRAND-02: Don't … (derived from "<personality word>")

## Assumptions to report
- …
```

Rules:
- The user's hex codes, font names and logo are exact (AP-SYS-06). Never adjust a given hex; `make_palette.py` keeps it exact and derives accessible text shades around it.
- "Pick for me" means choose deliberately from the personality, not the
  safest default. Note the reason in one clause.
- Namespace: the product name in PascalCase, a valid JS identifier (`Fernway`,
  `AcmeCloud`). Prefix: 2–3 letters (`fw`, `ac`), used for every CSS class.
- Derive 1–3 brand don'ts from the personality (`foundations.md` lists them)
  even if the user gave none; quote the user's own don'ts verbatim.
