# Feature Specification: Safe Clean and Restore

**Feature Branch**: n/a (retroactive spec of existing behaviour)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: Retroactive spec for `cleanmytv clean` and `cleanmytv restore` as they exist in
v0.1.0.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Preview a cleanup (Priority: P1)

The user runs `clean` and sees the list of packages that would be removed at the chosen level,
without anything being changed.

**Why this priority**: Seeing the plan first is what makes it safe to run on a TV the user
depends on (Constitution II).

**Independent Test**: On a fake device, `clean` without `--apply` prints the plan and runs no
removal commands.

**Acceptance Scenarios**:

1. **Given** a TV with bloat installed, **When** the user runs `clean`, **Then** the plan for
   level `safe` is printed with each package, method and description, followed by a note that
   it is a simulation and `--apply` runs it.
2. **Given** `--level moderate` or `--level advanced`, **When** the user runs `clean`, **Then**
   the plan includes entries of that level and every level below it.
3. **Given** nothing to remove at that level, **When** the user runs `clean`, **Then** the tool
   says there is nothing to clean.

---

### User Story 2 - Apply the cleanup (Priority: P1)

The user runs `clean --apply` and the packages in the plan are hidden or disabled for the user,
with a backup recorded as it goes.

**Why this priority**: This is the core value of the tool: a faster TV without ads.

**Independent Test**: On a fake device, `clean --apply` removes the planned packages for
user 0 and the backup file lists exactly those packages.

**Acceptance Scenarios**:

1. **Given** a plan, **When** the user adds `--apply`, **Then** each package is removed with
   its method (`uninstall` = hidden for user 0, `disable` = disabled for user 0), and a ✔ or ✘
   line is printed for each.
2. **Given** a successful removal, **When** the next package is processed, **Then** the
   backup file already includes the previous one.
3. **Given** some packages fail, **When** the run ends, **Then** the tool reports how many were
   removed and how many failed, and suggests rebooting the TV.

---

### User Story 3 - Customize the plan (Priority: P2)

The user keeps an app they use (`--exclude`) or removes one the lists don't cover
(`--include`).

**Why this priority**: The lists are generic; users have their own apps.

**Independent Test**: `--exclude com.netflix.ninja` removes it from a moderate plan;
`--include com.mitv.unknownthing` adds it.

**Acceptance Scenarios**:

1. **Given** `--exclude PKG`, **When** the plan is built, **Then** PKG is not in it.
2. **Given** `--include PKG` for an installed package not in the lists, **When** the plan is
   built, **Then** it is added as a manually included entry.
3. **Given** `--include PKG` for a known entry above the chosen level, **When** the plan is
   built, **Then** that entry is added with its own method.
4. **Given** `--include` or the lists name a protected package, **When** the plan is built,
   **Then** the tool refuses with an error and changes nothing.

---

### User Story 4 - Undo (Priority: P1)

The user brings back everything that was removed, or one package, with `restore`.

**Why this priority**: Reversibility is the tool's main promise (Constitution I).

**Independent Test**: Clean then restore on a fake device; installed packages match the start
and the backup has no actions left.

**Acceptance Scenarios**:

1. **Given** a backup with removed packages, **When** the user runs `restore`, **Then** every
   package is reinstalled for user 0 and enabled, most recent first.
2. **Given** `restore PKG`, **When** it runs, **Then** only that package is restored.
3. **Given** a package that fails to restore, **When** the run ends, **Then** it stays in the
   backup so it can be retried, and restored ones are removed from the backup.

### Edge Cases

- A planned package is installed but disabled: it is not active, so it is not planned again.
- The TV's IP changes between clean and restore: the same backup is used, because backups are
  named after a stable device identifier (see spec 005).
- A factory reset also brings everything back, since nothing is deleted from the system.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plan MUST include only bloat entries at or below the chosen level that are
  installed and not disabled for user 0, plus `--include` additions, minus `--exclude`.
- **FR-002**: The plan MUST be refused (no changes) if it contains a protected package.
- **FR-003**: Launcher entries MUST follow the launcher replacement spec (`003`), and are left
  out by default.
- **FR-004**: Without `--apply`, `clean` MUST NOT run any command that changes the device.
- **FR-005**: Removal MUST use only `pm uninstall -k --user 0` or `pm disable-user --user 0`.
- **FR-006**: After each successful removal, the package, method and time MUST be written to
  the TV's backup file (located as described in spec 005) before the next package is processed.
- **FR-007**: `restore` MUST run `cmd package install-existing` and `pm enable --user 0` for each
  target, and keep failed targets in the backup.
- **FR-008**: The backup directory MUST be configurable with `--backup-dir` (default `backups`);
  `restore --backup-file` picks a file directly (spec 005).

### Key Entities

- **Plan**: ordered list of bloat entries to remove.
- **Backup file**: device identity and properties plus a list of actions (package, method,
  timestamp), one file per TV (format in spec 005's data model).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Clean then restore leaves the user's package list exactly as it was.
- **SC-002**: Interrupting `clean --apply` at any point leaves a backup that can restore every
  package removed up to then.
- **SC-003**: No run of `clean` without `--apply` changes the device.

## Assumptions

- Hiding a package for user 0 frees the RAM/CPU it used, which is what makes the TV faster.
- Packages removed by other tools (not in the backup) can still be restored by name with
  `restore PKG`.
