# design-system-builder

A Claude Code plugin that builds a complete design system in Claude, as a
**Design System artifact**, from a short interview.

You answer up to seven questions (name, audience, personality, brand colors,
fonts, logo, things to avoid). Claude then builds and publishes:

- **Color organized by role**: primary, secondary, accent, neutral and status
  (success, warning, danger, info). Each role gets an 11-step scale plus
  semantic tokens (`surface`, `text`, `primary`, `on-primary`, `primary-soft`,
  `primary-text`…). There are light and dark themes, and every text pair is checked for WCAG AA.
- **Foundations**: type scale with real font files, spacing, radius, shadows,
  control sizes, motion, z-index, breakpoints, layout grid, and [Lucide](https://lucide.dev) icons
  (or your own set).
- **38 components** with live previews, every state, keyboard support, and a
  README each: Button, IconButton, Link, TextField, TextArea, Select, Combobox,
  Checkbox, RadioGroup, Switch, Slider, DatePicker, FileUpload, Tabs,
  Breadcrumbs, Pagination, NavBar, SideNav, Stepper, Menu, Alert, Toast,
  ProgressBar, Spinner, Skeleton, EmptyState, Dialog, Drawer, Tooltip, Popover,
  Card, Table, Badge, Tag, Avatar, Accordion, Divider, Icon.
- **A brand book**: usage rules, writing voice and content rules,
  accessibility, layout, and an **Agent rules** section. That section carries the
  brand's don'ts into everything built with the system later.

### Anti-patterns are enforced

The skill ships an anti-pattern list (`skills/design-system/references/anti-patterns.md`):
AI-looking visual clichés, color misuse, missing component states,
accessibility failures, vague copy, and off-scale values. Brand-specific don'ts
from the interview are added to it. Three scripts check the system before it is
published: contrast, a linter, and a headless render of every preview in both themes. When a
check finds a violation, Claude fixes it. The only exception is something you
explicitly asked for, which Claude records as an intentional exception.

## Install

```
/plugin marketplace add diontugit/design-system-builder
/plugin install design-system-builder@design-system-builder
```

Then ask Claude Code: *"Create a design system for …"*. You can also run the skill directly with
`/design-system-builder:design-system`.

## Requirements

- Claude Code signed in to a Claude account with Artifacts. The system is
  published as a private Design System artifact, and you choose who to share it with.
- Python 3.9+ (standard library only).
- Optional: Node (syntax-checks the component bundle) and Chrome, Chromium or Edge
  (renders previews for visual checks). Without them those checks are skipped.

## Layout

```
.claude-plugin/          plugin + marketplace manifests
skills/design-system/
  SKILL.md               the workflow
  references/            interview, foundations, color, components, content, anti-patterns
  scripts/
    build.py             one-command pipeline: setup (everything below up to icons + tokens.json),
                         docs (fills the doc templates with the brand's wording), check (all checks)
    scaffold.py          copies the tested component starter kit into a new system
    make_palette.py      role-organized OKLCH scales + semantic tokens, contrast-checked
    fetch_fonts.py       Google Fonts → real woff2 files
    fetch_icons.py       Lucide icons (pinned version) + license notice
    assemble.py          src/ → components/bundle.js, bundle.css, index.d.ts
    check_contrast.py    every text/UI pair, every theme (WCAG AA)
    lint_system.py       the anti-pattern list + the artifact's file format
    render_check.py      headless render of every preview, light and dark, with screenshots
    make_index.py        the system's index + the publish file map
  templates/             runtime.js, starter/ (38 components, with brand dials), docs/ (README and
                         preview templates), tokens-base.json, README.template.md
```

## License

MIT
