# Implementation Plan: Light Home Screen on Google TV (Projectivy)

**Branch**: n/a (spec directory `008-projectivy-launcher`) | **Date**: 2026-11-18 | **Spec**: [spec.md](spec.md)

## Summary

Read-only `launcher status` plus recommended launchers in the profiles. Two new read-only `Adb`
helpers: `default_home()` (`cmd package resolve-activity --brief -a MAIN -c HOME`, last line with
`/`) and `accessibility_services()` (`settings get secure enabled_accessibility_services`, split
on `:`, `null` → empty). `core.launcher_status()` builds the state and next step; the CLI prints
it. README gets a Google TV section.

## Technical Context

Python 3.9+, no dependencies, pytest + `FakeAdb` (answers the two new reads), CLI.

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I. Reversible | `status` is read-only; `set` reversible; stock launcher never disabled here. | Pass |
| II. Dry run | Nothing new changes the TV. | Pass |
| III. Never unusable | Google TV stays installed; spec 007 guard unchanged. | Pass |
| IV. Generic core | Recommended launchers live in profiles; `core.py` names no packages. | Pass |
| V. Device-free tests | Each status state tested with `FakeAdb`. | Pass |
| Safety (FR-004) | No Play installs, terms or accessibility changes by the tool. | Pass |

## Design

- `base.RecommendedLauncher(name, package, play_url, reason)`; `Profile.recommended_launchers`
  (merged: own first, then other's new ones). Generic: Projectivy, FLauncher.
- `core.LauncherStatus(default, real, fake, overrides, step, recommended)`;
  `core.launcher_status(adb, profile)`:
  - `overrides` = enabled accessibility services whose package is an installed real launcher.
  - step: `install` (no real launcher besides stock ones declared `is_launcher` in the profile) →
    `set` (a third-party real launcher installed but not default and no override) → `done`
    (default or override is a third-party launcher). `override` hint is printed with `set`.
- `cli.cmd_launcher`: new `status` action; Spanish messages per spec stories.

## Project Structure

```text
cleanmytv/adb.py               # default_home(), accessibility_services()
cleanmytv/profiles/base.py     # RecommendedLauncher, Profile.recommended_launchers
cleanmytv/profiles/generic.py  # Projectivy, FLauncher
cleanmytv/core.py              # LauncherStatus, launcher_status()
cleanmytv/cli.py               # launcher status
tests/conftest.py              # FakeAdb answers resolve-activity and accessibility reads
tests/test_launcher_status.py  # NEW
README.md                      # Google TV section
```

## Complexity Tracking

No violations.
