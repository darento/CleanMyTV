# Feature Specification: Backups That Survive an IP Change

**Feature Branch**: n/a (spec directory only)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: User description: "Backups must survive a change of the TV's IP address. Today the
backup file is named after the model and adb serial (ip:port), so if the router gives the TV a
new IP, `cleanmytv restore` can't find what was removed. Identify the device by something
stable (e.g. its hardware serial / Android ID), keep reading old IP-named backups, and keep
restore fully working."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Restore after the TV's IP changed (Priority: P1)

The user cleaned their TV weeks ago. Since then the router gave the TV a different IP address.
They connect to the new address and run `restore`, and everything they removed comes back.

**Why this priority**: This is the bug. Today the user sees "Restaurados 0" and may think the
removed apps are lost, which breaks the tool's main promise (Constitution I).

**Independent Test**: Clean a fake device reachable at one address, then change its address
and run restore; every removed package is restored.

**Acceptance Scenarios**:

1. **Given** a cleanup done while the TV had address A, **When** the user connects at address
   B and runs `restore`, **Then** every package from that cleanup is restored.
2. **Given** a second cleanup done at address B after one at address A, **When** the user runs
   `restore`, **Then** packages from both cleanups are restored, because both were recorded in
   the same backup for that TV.
3. **Given** two TVs of the same model, **When** each is cleaned and restored, **Then** each TV
   only restores its own packages.

---

### User Story 2 - Keep using backups made by older versions (Priority: P1)

A user who cleaned their TV with v0.1.0 (backup named after model and address) upgrades and
runs `restore`. Their old backup is found and used, whether or not the address changed.

**Why this priority**: Existing users already have backups in the old format; losing them on
upgrade would be the same bug.

**Independent Test**: Put an old-format backup in the backup folder, run restore against the
matching fake device; its packages are restored and the backup is carried over to the new
format.

**Acceptance Scenarios**:

1. **Given** an old-format backup for this model and the current address, **When** the user
   runs `restore` or `clean --apply`, **Then** its entries are carried into this TV's new
   backup and the old file is kept under a name that marks it as migrated.
2. **Given** an old-format backup for this model but a different address, and it is the only
   old backup for this model, **When** the user runs `restore`, **Then** it is used and
   carried over the same way, and the tool says which file it used.
3. **Given** several old-format backups for this model at different addresses, **When** the
   user runs `restore`, **Then** the tool does not guess: it lists them and tells the user how
   to choose one, and changes nothing.

---

### User Story 3 - Choose a backup file by hand (Priority: P3)

The user can point `restore` at a specific backup file, for example one copied from another
computer or one of several old backups.

**Why this priority**: Rare, but it is the way out of the ambiguous case in Story 2.

**Independent Test**: `restore --backup-file <path>` restores the packages listed in that file.

**Acceptance Scenarios**:

1. **Given** `--backup-file PATH`, **When** the user runs `restore`, **Then** that file is used
   and no other lookup happens.
2. **Given** `--backup-file` pointing at a file that doesn't exist, **When** the user runs
   `restore`, **Then** the tool says so and exits with an error.

### Edge Cases

- The TV doesn't report a stable identifier: the tool falls back to the current naming (model
  + address), warns that the backup will be tied to the address, and keeps working.
- A factory reset may change the TV's identifier. That's acceptable: a factory reset already
  brings every removed package back.
- The user connects by USB instead of the network: the same TV gets the same backup.
- Both a new-format backup and an old-format one exist for the TV: entries from both are
  combined, without duplicating packages.
- A backup file can't be read (corrupt or hand-edited): the tool says which file and stops,
  without overwriting it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Each TV's backup MUST be identified by a value the TV reports that doesn't change
  when its network address or connection type changes.
- **FR-002**: The backup MUST store that identifier and the device details alongside the list
  of removed packages.
- **FR-003**: `clean --apply` and `restore` MUST use the same backup for the same TV,
  regardless of the address used to connect.
- **FR-004**: If the TV reports no stable identifier, the tool MUST fall back to model +
  address naming and print a warning.
- **FR-005**: When an old-format backup for this TV is found (same model and address, or the
  only one for this model), its entries MUST be merged into the new backup, and the old file
  MUST be kept, renamed to show it was migrated. It MUST NOT be deleted.
- **FR-006**: When several old-format backups could belong to this TV, the tool MUST NOT pick
  one. It MUST list them and stop, without changing the device or any file.
- **FR-007**: `restore` MUST accept a path to a specific backup file, which overrides the lookup.
- **FR-008**: A backup file that can't be read MUST cause an error naming the file, and MUST
  NOT be overwritten.
- **FR-009**: Everything in this feature MUST be testable with the fake device (Constitution V).

### Key Entities

- **Device identity**: a stable identifier reported by the TV, plus model; used to name and
  match backups.
- **Backup**: device identity, device details, list of removed packages (package, method,
  time).
- **Old-format backup**: v0.1.0 file named after model and address, with device details but no
  stable identifier.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After any number of address changes, `restore` brings back 100% of the packages
  recorded for that TV.
- **SC-002**: 100% of single v0.1.0 backups are found and used after upgrading, with no action
  from the user.
- **SC-003**: No backup file is ever deleted or silently overwritten by the migration.
- **SC-004**: Two TVs of the same model never restore each other's packages.

## Assumptions

- Every TV CleanMyTV supports reports at least one identifier that stays the same across
  network changes; how to read it is decided in the plan.
- One computer per TV: backups from other computers are only used if the user copies them and
  points to them with `--backup-file`.
- Keeping the old file after migration (renamed) is preferred to deleting it, following
  Constitution I.
