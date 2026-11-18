# Implementation Plan: Only Real Launchers Count as a Replacement

**Branch**: n/a (spec directory `007-real-launcher-guard`) | **Date**: 2026-11-18 | **Spec**: [spec.md](spec.md)

## Summary

Add `Profile.fake_homes` (merged like `protected`), a `Profile.is_fake_home()` matcher, and
`core.real_homes(adb, profile)`. The plan guard, `set_home` and `install_launcher` use it; the
CLI passes the profile and marks fake homes in `launcher list`. The hard-coded settings
packages leave `core.py`.

## Technical Context

**Language/Version**: Python 3.9+ · **Dependencies**: none · **Testing**: pytest + `FakeAdb`
(gains `install()`) · **Project Type**: CLI · **Constraints**: no new device commands

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I. Reversible | No change to removals or backups. | Pass |
| II. Dry run | Unchanged; SC-001 checked as a dry run. | Pass |
| III. Never unusable | Fixes a hole in the launcher guard and in `launcher install`/`set`. | Pass |
| IV. Generic core | Removes package names from `core.py`; test enforces it. | Pass |
| V. Device-free tests | All stories tested with `FakeAdb`. | Pass |

## Design

- `base.Profile.fake_homes: tuple[str, ...] = ()`; `merged_with` unions it;
  `is_fake_home(pkg)` uses the same exact/prefix rule as `is_protected` (shared helper).
- `core.real_homes(adb, profile) -> list[str]`: HOME activities whose package isn't a fake home.
- `core.plan`: alternatives = real homes not being removed.
- `core.set_home(adb, package, profile)`: `PlanError` for fake homes; `AdbError` as before when
  the package has no HOME.
- `core.install_launcher(adb, apk, profile)`: new packages with a real HOME → set the first as
  default; new package(s) without HOME → `PlanError` ("no es un launcher"), no default change;
  nothing new (update) → log and return the current first real home, no change.
- `cli.cmd_launcher`: passes the profile; `list` appends "  (no es un launcher)" to fake homes.

## Project Structure

```text
cleanmytv/profiles/base.py     # fake_homes, is_fake_home, shared matcher
cleanmytv/profiles/generic.py  # fake_homes: tv.settings, settings, setupwraith
cleanmytv/profiles/xiaomi.py   # fake_homes: com.duokan.factorytest
cleanmytv/core.py              # real_homes, plan guard, set_home, install_launcher
cleanmytv/cli.py               # pass profile, mark fake homes
tests/conftest.py              # FakeAdb.install()
tests/test_launcher.py         # NEW
```

No contracts change beyond the new "(no es un launcher)" marker and exit code 1 on refusals.

## Complexity Tracking

No violations.
