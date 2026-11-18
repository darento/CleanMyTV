# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

CleanMyTV is a Python (>=3.9, stdlib only, no runtime dependencies) CLI that debloats Android/Google TV sets over network ADB without root. It shells out to the external `adb` binary (Android platform-tools). User-facing strings, README and package descriptions are in **Spanish**; code, comments and docstrings are in English — keep that split.

## Commands

```bash
pip install .                      # installs the `cleanmytv` entry point (cleanmytv.cli:main)
python -m cleanmytv <command>      # run without installing
python -m pytest                   # run all tests
python -m pytest tests/test_core.py::test_clean_then_restore_round_trip   # single test
```

There is no linter/formatter configured. Tests need no device or `adb`: they use a `FakeAdb` in `tests/test_core.py` that simulates `pm` / `cmd package` state (user-0 installed set, system set, disabled set, HOME activities).

## Architecture

Three layers:

- `cleanmytv/adb.py` — `Adb` wraps `subprocess` calls to `adb` (optionally `-s <serial>`) and parses `pm list packages` output. Key distinction: `installed_packages()` (`--user 0`, what the user sees), `all_packages()` (`-u`, includes ones hidden for user 0), `disabled_packages()` (`-d`).
- `cleanmytv/core.py` — device-independent logic taking an `Adb`-like object and a `Profile`: `scan`, `plan`, `clean`, `restore`, `run_tweaks`, `install_launcher`/`set_home`. Anything with the same methods as `Adb` (like `FakeAdb`) works.
- `cleanmytv/cli.py` — argparse front end; `_device()` connects, reads `ro.product.*` props and resolves the profile. `AdbError`, `PlanError` and `ValueError` are turned into `Error: ...` with exit code 1.

### Profiles

`cleanmytv/profiles/base.py` defines `Level` (SAFE < MODERATE < ADVANCED, cumulative), `Bloat`, `Tweak` and `Profile`. `profiles.resolve()` always starts from `GenericAndroidTV` and merges the first vendor profile in `VENDOR_PROFILES` whose `matches(props)` returns true (or the one forced with `--profile`). In `merged_with`, the vendor's bloat entries and tweaks override generic ones by package/name; `protected` and `vendor_prefixes` are unioned.

To add a brand: create `profiles/<brand>.py` with a `Profile` subclass (model on `xiaomi.py`), register it in `VENDOR_PROFILES` in `profiles/__init__.py`. Entries from community lists, not checked on a real device, get `verified=False`.

## Spec-Driven Development (GitHub Spec Kit)

This repo follows Spec Kit. Read these before changing behaviour:

- `.specify/memory/constitution.md`: the non-negotiable rules (reversible by default, dry run before apply, never leave the TV unusable, generic core + brand profiles, tests without a device). It takes priority over this file.
- `specs/NNN-*/spec.md`: what each feature does. 001–004 are retroactive specs of v0.1.0 (scan/profiles, clean/restore, launcher replacement, tweaks). When behaviour changes, update the matching spec in the same change.

New features and new brand profiles go through the skills in `.claude/skills/`: `/speckit-specify` → `/speckit-clarify` (optional) → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`. Spec Kit was set up with PowerShell scripts (`.specify/scripts/powershell/`). Spec Kit docs are written in English.
