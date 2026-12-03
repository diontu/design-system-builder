# design-system-builder

An opinionated Claude Code plugin that builds a complete design system in Claude, as a
**Design System artifact**, from a short interview.

It is opinionated on purpose. It doesn't offer every option; it makes the calls a
careful design team would make and holds every system to them. Color is organized by role, with
WCAG AA contrast in both themes. The component set is fixed, with every state required.
Lucide is the default icon set. Copy is in sentence case with verb-and-object buttons. A list of
anti-patterns is enforced. You can override any of it, but an override is recorded
as an intentional exception rather than quietly allowed.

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
- **Built on real libraries** where a hand-rolled version would be worse: NavBar is
  [shadcn/ui](https://ui.shadcn.com) Navigation Menu (Radix), Tooltip is shadcn/ui Tooltip (Radix),
  Drawer is shadcn/ui Drawer ([vaul](https://github.com/emilkowalski/vaul)), and Table is
  [TanStack Table](https://tanstack.com/table) v8 in shadcn's Data Table pattern. The previews run the
  real libraries, and each system says how to build with it in a codebase: install those same
  libraries, build every other component once in the repo's shared UI folder, and reuse it.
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
/plugin marketplace add diontu/design-system-builder
/plugin install design-system-builder@design-system-builder
```

Then ask Claude Code: *"Create a design system for …"*. You can also run the skill directly with
`/design-system-builder:design-system`.

## Requirements

- Claude Code signed in to a Claude account with Artifacts. The system is
  published as a private Design System artifact, and you choose who to share it with.
- Python 3.9+ (standard library only).
- A browser the render check can drive headless: Chrome, Chromium, Edge, Brave or Firefox.
  Safari can't render headless; on a Mac with only Safari, install Chrome.
- Internet access while building (Google Fonts, Lucide icons).
- Node is **not** needed. The four libraries ship pre-built in the plugin.

You don't have to check any of this yourself. Before the interview, Claude runs a requirements
check (`scripts/preflight.sh`, or `preflight.ps1` on Windows). It needs nothing installed, and for
anything missing it prints the install command for your system (Homebrew or the command-line tools
on macOS, winget on Windows, your distro's package manager on Linux). Set `DS_BROWSER` to a
browser's path if it lives somewhere unusual.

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
                         (any Chromium-family browser or Firefox)
    make_index.py        the system's index + the publish file map
    preflight.sh/.ps1    requirements check with install commands per platform
  templates/             runtime.js, starter/ (38 components, with brand dials), docs/ (README and
                         preview templates), lib/ (the pre-built libraries), tokens-base.json,
                         README.template.md
tests/                   fixture build, must-fail cases and repo checks (what CI runs)
vendor/                  maintainers only: rebuilds templates/lib from pinned npm packages
```

## Contributing

Contributions of every kind are welcome: bug reports, fixes, new components, new
anti-patterns, docs, and platform support. Start with [CONTRIBUTING.md](CONTRIBUTING.md).
Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

MIT
