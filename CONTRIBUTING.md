# Contributing

Thanks for helping. Every kind of contribution is welcome: bug reports, fixes, new components,
new anti-patterns and checks, library support, platform and browser support, docs, and
reports of systems that came out wrong. You don't need to ask before opening an issue or a pull
request. For a large change, an issue first saves you time.

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## What the plugin believes

The plugin is opinionated on purpose, and contributions keep it that way:

- **Clarity over cleverness.** Systems look like dependable product UI, not a showcase.
- **Every rule is checked.** An anti-pattern a script can catch belongs in `lint_system.py`;
  one only a person can see belongs in SKILL.md's screenshot review list.
- **Checks never get weaker to make something pass.** If a rule is wrong, change the rule on
  purpose, in its own pull request, and say why. `tests/run_negative.py` exists so that a
  weakened check turns CI red.
- **User-given values are exact.** Derive around a brand's colors, fonts and logo; never "improve" them.
- **Real libraries where hand-rolled is worse.** NavBar, Tooltip, Drawer and Table are built on
  shadcn/ui (Radix, vaul) and TanStack Table. Everything else is the system's own component,
  built once and reused.
- **Nothing to install but Python and a browser.** Scripts use the Python standard library only.
  Users never need Node.

A change that goes against one of these is still welcome as an issue. Make the case there first.

## Setting up

1. Fork and clone the repo.
2. Run the requirements check. It prints the install command for anything missing:
   - macOS, Linux: `sh skills/design-system/scripts/preflight.sh`
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File skills\design-system\scripts\preflight.ps1`
3. Load your copy in Claude Code:
   ```
   /plugin marketplace add /path/to/your/clone
   /plugin install design-system-builder@design-system-builder
   ```
   After a change, run `/plugin marketplace update design-system-builder` to pick it up.

## Testing a change

CI runs these on every pull request. Run them locally first:

```bash
python3 tests/check_repo.py                       # manifests, SKILL.md, libraries, templates
python3 tests/build_fixture.py /tmp/ds-fixture    # builds a whole system with the scripts, then every check
python3 tests/run_negative.py /tmp/ds-fixture     # breaks the system 13 ways; every one must be caught
```

`build_fixture.py` builds **Fernway**, the sample trip-planner brand the templates are written
for, without Claude: it's the fastest way to see what your change does to a real system. Add
`--browser firefox` to render with Firefox. Then open the screenshots it prints, in light and
dark, and look at what you touched.

For changes to the workflow itself (SKILL.md, the interview, publishing), also build one real
system with Claude and publish it.

When you add a check, add a case to `tests/run_negative.py` that breaks a system the way your
check catches, so the check can't quietly stop working.

## Rules for code

- **Python 3.9+, standard library only.** 3.9 is what Apple's command-line tools install.
  CI runs on 3.9 and on the newest released version.
- **Windows works too.** Open files with `encoding="utf-8"`, build paths with `os.path`, and keep
  the UTF-8 guard at the bottom of each script.
- **Keep the browser lists in sync.** `preflight.sh`, `preflight.ps1` and `render_check.py`
  each list where browsers live on each platform. Change all three together.
- **SKILL.md stays short.** Claude reads it on every run. Put detail in `references/` or in a
  script's messages, which Claude reads only when it needs them.
- **Templates use the sample brand.** Example wording in `templates/docs/` is Fernway's, marked
  `{{…}}` so `build.py` can swap it for each brand's. Sample words that leak into a finished
  system make the docs check fail.
- **Version bump.** A change users will notice bumps `version` in both
  `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (CI checks they match).

## Components built on libraries

The libraries ship pre-built in `skills/design-system/templates/lib/`, so users never need
Node. Each file is one npm package bundled as a browser global (`window.RadixTooltip`, `window.Vaul`…),
using the page's own React. Each file's header lists every package inside it with its license.

To update a library or add one (maintainers need Node 20+):

```bash
cd vendor
npm install <package>@<exact version> --save-exact   # or edit package.json
# add the package to the list in build.mjs if it's new
npm ci && npm run build                              # rewrites templates/lib/ and libraries.json
```

Then:

- Map a new global to its file in `LIB_FILES` in `templates/runtime.js`. Components get it with `lib("Name")`.
- Rebuild the fixture and look at the components that use it.
- Commit `vendor/package.json`, `vendor/package-lock.json` and the rebuilt files together.
  CI rebuilds them from the lockfile and fails if they differ.
- Only add libraries under permissive licenses (MIT, ISC, BSD, Apache-2.0). `build.mjs` stops if
  it can't find a package's license.
- Stay on the major versions shadcn/ui is written for (TanStack Table v8, for example).

## Pull requests

- One change per pull request, with a short description of what and why. The template has a checklist.
- CI must pass: repo checks on Python 3.9 and the latest, a full fixture build on Linux, macOS
  and Windows, a Firefox render, the must-fail cases, and the library rebuild.
- The maintainer reviews every pull request (see `.github/CODEOWNERS`) and may ask for changes.
  Squash-merge is the default.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
