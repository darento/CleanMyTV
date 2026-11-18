---

description: "Tasks for 005-stable-device-backups"
---

# Tasks: Backups That Survive an IP Change

**Input**: Design documents from `specs/005-stable-device-backups/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/cli.md](contracts/cli.md)

**Tests**: Required. Constitution V says every safety rule and every change to clean/restore
needs a test, and the spec's FR-009 asks for it. All tests use `FakeAdb` + `tmp_path`.

**Organization**: Grouped by user story. Single project: `cleanmytv/`, `tests/`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: US1, US2, US3 from spec.md

---

## Phase 1: Setup

**Purpose**: Test support for the new identity values

- [X] T001 Extend `FakeAdb` in tests/test_core.py: `getprop("ro.serialno")` returns `props["ro.serialno"]` (default `"SER123"` in `make()`), and `shell("settings get secure android_id")` returns a configurable `android_id` (default `""`); move `FakeAdb`, `PKGS` and `make()` to tests/conftest.py so tests/test_backup.py can share them

---

## Phase 2: Foundational (blocks all stories)

**Purpose**: The backup module with identity, file format and lookup without legacy migration

- [X] T002 Create cleanmytv/backup.py with `BackupError(RuntimeError)` and frozen dataclass `DeviceIdentity` with fields per data-model.md `DeviceIdentity.model`, `DeviceIdentity.source`, `DeviceIdentity.id_hash`, plus a `stable` property
- [X] T003 Implement `identify(adb, props) -> DeviceIdentity` in cleanmytv/backup.py: read `ro.serialno`, fall back to `settings get secure android_id`, treat placeholders as missing and hash per data-model.md `DeviceIdentity.id_hash` (research R1, R2)
- [X] T004 Implement `load(path)` and `save(path, state, identity, props)` in cleanmytv/backup.py: `load` returns `{"actions": []}` for a missing file and raises `BackupError` naming the file on invalid JSON without touching it; `save` writes data-model.md `Backup.format` (2), `Backup.device_id`, `Backup.id_source`, `Backup.device`, `Backup.actions`, and keeps `Backup.migrated_from`
- [X] T005 Implement `backup_name(identity, adb_serial)` and a first `locate(backup_dir, identity, adb_serial, explicit=None, log=print) -> Path` in cleanmytv/backup.py: `<model>-<id_hash>.json` when stable, else the v0.1.0 name plus the Spanish warning from contracts/cli.md
- [X] T006 Change `core.clean` to `clean(adb, items, backup_path, props, identity, log=print)` and `core.restore` to `restore(adb, backup_path, packages=None, log=print)` in cleanmytv/core.py, using `backup.load`/`backup.save`; remove `_backup_path` and `load_backup`
- [X] T007 Update cleanmytv/cli.py: `cmd_clean` calls `identify` + `locate` only when `--apply` is set; `cmd_restore` calls them before `core.restore`; add `backup.BackupError` to the handled errors in `main`
- [X] T008 Update existing calls in tests/test_core.py (`test_clean_then_restore_round_trip`) to the new signatures; `python -m pytest` passes

**Checkpoint**: Same behaviour as v0.1.0 for new backups, but named by stable identity

---

## Phase 3: User Story 1 - Restore after the TV's IP changed (P1) 🎯 MVP

**Goal**: Same backup for the same TV whatever address is used

**Independent Test**: Clean a fake TV with serial `A`, change its adb serial to `B`, restore →
all packages back

### Tests

- [X] T009 [P] [US1] Test in tests/test_backup.py: clean at adb serial `192.168.1.50:5555`, restore at `192.168.1.77:5555` with the same `ro.serialno` → every package restored, one backup file (US1-1)
- [X] T010 [P] [US1] Test in tests/test_backup.py: clean at A, clean more packages at B, restore → both batches restored (US1-2)
- [X] T011 [P] [US1] Test in tests/test_backup.py: two fake TVs, same model, different `ro.serialno` → two files, each restore only touches its own packages (US1-3)
- [X] T012 [P] [US1] Tests in tests/test_backup.py for `identify`: placeholder `0123456789ABCDEF` falls back to `android_id`; no identifier → `stable` false and v0.1.0 name with warning (edge cases)
- [X] T013 [P] [US1] Test in tests/test_backup.py: corrupt JSON → `BackupError` naming the file, file content unchanged (FR-008)
- [X] T014 [P] [US1] Test in tests/test_backup.py: `cli.main(["clean"])` (dry run) with a fake adb leaves the backup folder empty (Constitution II)

### Implementation

- [X] T015 [US1] Fix any failures from T009–T014 in cleanmytv/backup.py and cleanmytv/core.py

**Checkpoint**: MVP: IP changes no longer lose backups

---

## Phase 4: User Story 2 - Keep using v0.1.0 backups (P1)

**Goal**: Old backups are found, merged and kept renamed

**Independent Test**: Put a v0.1.0 file in the folder, restore → packages restored, file
migrated

### Tests

- [X] T016 [P] [US2] Test in tests/test_backup.py: v0.1.0 file named for the current model + adb serial → merged into the new file, old renamed `.json.migrated`, `migrated_from` set (US2-1)
- [X] T017 [P] [US2] Test in tests/test_backup.py: single v0.1.0 file for the model at another address → migrated and the log names it (US2-2)
- [X] T018 [P] [US2] Test in tests/test_backup.py: two v0.1.0 files for the model → `BackupError` listing both, no file renamed or written (US2-3)
- [X] T019 [P] [US2] Test in tests/test_backup.py: new-format file and a v0.1.0 file both exist → merged without duplicate package/method entries (edge case)

### Implementation

- [X] T020 [US2] Add legacy discovery and migration to `locate` in cleanmytv/backup.py per the lookup in data-model.md (research R3, R4): write the new file first, then rename the old one; Spanish messages from contracts/cli.md

**Checkpoint**: Upgrading users keep their backups

---

## Phase 5: User Story 3 - Choose a backup file by hand (P3)

**Goal**: `restore --backup-file PATH`

**Independent Test**: restore with `--backup-file` restores that file's packages

### Tests

- [X] T021 [P] [US3] Test in tests/test_backup.py: `locate(..., explicit=path)` returns the path without migrating anything; missing path → `BackupError` (US3-1, US3-2)

### Implementation

- [X] T022 [US3] Support `explicit` in `locate` in cleanmytv/backup.py
- [X] T023 [US3] Add `--backup-file` to the `restore` parser in cleanmytv/cli.py and pass it to `locate`, per contracts/cli.md

**Checkpoint**: All stories work

---

## Phase 6: Polish

- [X] T024 [P] Update README.md "Deshacer" section: backup naming, migration, `--backup-file` (Spanish)
- [X] T025 [P] Update specs/002-safe-clean-restore/spec.md: replace the IP "known limitation" edge case and FR-006/FR-008 wording with a reference to spec 005
- [X] T026 [P] Update CLAUDE.md architecture section: mention cleanmytv/backup.py
- [X] T027 Run `python -m pytest` and the automated part of quickstart.md; all green

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 → US1 → US2 → US3 → Polish.
- US2 and US3 both change `locate` in cleanmytv/backup.py, so they run one after the other.
- Within a story, tests [P] are written together first, then the implementation.

## Parallel Example: User Story 1

```text
T009, T010, T011, T012, T013, T014 all add separate tests to tests/test_backup.py; write them
in one pass, run them, then do T015.
```

## Implementation Strategy

MVP = Phases 1–3 (US1). US2 is also P1 and comes right after, before any release, so existing
users don't lose v0.1.0 backups. US3 is a small addition. Everything is committed to the main
branch, no feature branch.
