# Implementation Plan: Backups That Survive an IP Change

**Branch**: n/a (spec directory `005-stable-device-backups`) | **Date**: 2026-11-18 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/005-stable-device-backups/spec.md`

## Summary

Name each TV's backup after a stable identifier read from the TV (`ro.serialno`, falling back
to `android_id`) instead of the adb serial (ip:port). Old v0.1.0 backups are found and merged
into the new file, and the old file is kept renamed. `restore --backup-file` lets the user
pick a file by hand. Backup handling moves into a new `cleanmytv/backup.py`. See
[research.md](research.md).

## Technical Context

**Language/Version**: Python 3.9+

**Primary Dependencies**: none at runtime (standard library: `hashlib`, `json`, `pathlib`); external `adb` binary

**Storage**: JSON files in `--backup-dir` (default `backups/`), format v2 ([data-model.md](data-model.md))

**Testing**: pytest with `FakeAdb` and `tmp_path`

**Target Platform**: Windows/macOS/Linux computer talking to Android TV over ADB

**Project Type**: CLI

**Performance Goals**: Two extra shell reads per command at most (`ro.serialno`, maybe `android_id`)

**Constraints**: No root; nothing written to the TV; dry-run `clean` doesn't touch backups

**Scale/Scope**: A handful of TVs per user; backup folder with tens of files at most

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Reversible by Default | Fixes a gap in it: backups are found after IP changes. Old files are renamed, never deleted. Backup still written after each removal. | Pass |
| II. Dry Run Before Apply | Lookup and migration only on `clean --apply` and `restore`; dry run reads nothing from `backups/`. | Pass |
| III. Never Leave the TV Unusable | No change to what gets removed or protected. | Pass |
| IV. Generic Core, Vendor Profiles | Identity reading is brand-independent; no package names or brand checks added. | Pass |
| V. Device-Free Tests | `FakeAdb` gains `ro.serialno` / `android_id`; every scenario in [quickstart.md](quickstart.md) is a pytest test. | Pass |
| Technical constraints | Standard library only; Spanish messages; values put in shell commands are constants (no new user input reaches the shell). | Pass |

Post-design re-check: still passes; no exceptions to track.

## Project Structure

### Documentation (this feature)

```text
specs/005-stable-device-backups/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/cli.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
cleanmytv/
├── backup.py      # NEW: DeviceIdentity, identify(), locate() + migration, load/save, BackupError
├── core.py        # clean()/restore() take a resolved backup Path; old _backup_path/load_backup removed
└── cli.py         # resolve backup via backup.locate(); restore --backup-file; catch BackupError
tests/
├── test_core.py   # FakeAdb: ro.serialno + android_id; update clean/restore calls
└── test_backup.py # NEW: scenarios from quickstart.md
```

**Structure Decision**: Single project, existing layout. One new module for backup storage so
`core.py` stays focused on device operations.

## Implementation Notes

- `identify(adb, props) -> DeviceIdentity`: read `ro.serialno`; if missing/placeholder, run
  `settings get secure android_id`; hash `"<source>:<value>"`.
- `locate(backup_dir, identity, adb_serial, explicit=None, log=print) -> Path`: implements
  the lookup in [data-model.md](data-model.md); performs migration (write new, then rename
  old) and raises `BackupError` on ambiguity, unreadable files or a missing explicit file.
- `load(path)` raises `BackupError` on invalid JSON; `save(path, state)` writes format v2
  (`format`, `device_id`, `id_source`, `device`, `actions`, `migrated_from`).
- `core.clean(adb, items, backup_path, props, identity, log)` and
  `core.restore(adb, backup_path, packages, log)`: same behaviour as today otherwise.
- `cli._device()` keeps returning `(adb, props, profile)`; `cmd_clean` (only with `--apply`)
  and `cmd_restore` call `identify` + `locate`.
- Update spec 002's "known limitation" edge case once this ships.

## Complexity Tracking

No constitution violations.
