## What this changes

<!-- One or two sentences. Link the issue it closes: "Closes #12". -->

## Why

<!-- The problem it solves, or what people get from it. -->

## How I checked it

- [ ] `python3 tests/check_repo.py` passes
- [ ] `python3 tests/build_fixture.py <out-dir>` prints `check: ALL PASS`
- [ ] `python3 tests/run_negative.py <out-dir>` catches every broken system
- [ ] I looked at the screenshots in `<out-dir>/build/render/` (light and dark) for anything I touched
- [ ] For a change to the workflow: I built a real system with the plugin and it published

<!-- Paste screenshots for any visual change. -->

## Checklist

- [ ] No check was weakened to make something pass (if a rule changed on purpose, say why above)
- [ ] Scripts stay standard-library Python and run on Python 3.9
- [ ] Browser lists match in `preflight.sh`, `preflight.ps1` and `render_check.py` (if touched)
- [ ] Version bumped in `plugin.json` and `marketplace.json` (if this changes what users get)
- [ ] Docs updated: `SKILL.md`, references, templates or README (if behavior changed)
