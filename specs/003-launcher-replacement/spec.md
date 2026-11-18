# Feature Specification: Launcher Replacement

**Feature Branch**: n/a (retroactive spec of existing behaviour)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: Retroactive spec for `cleanmytv launcher` and `clean --replace-launcher` as they exist
in v0.1.0.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Install a light launcher (Priority: P1)

The user installs a lightweight launcher APK (e.g. FLauncher) and makes it the default home
screen in one command.

**Why this priority**: Stock launchers (PatchWall, Google TV) are the main cause of slowness and
ads, and can only be removed once there is a replacement.

**Independent Test**: `launcher install flauncher.apk` installs the APK and the new package's
HOME activity becomes the default.

**Acceptance Scenarios**:

1. **Given** an APK of a launcher not yet installed, **When** the user runs
   `launcher install <apk>`, **Then** it is installed and set as the default home activity, and
   the tool prints which one.
2. **Given** the APK's package was already installed, **When** the user installs it, **Then**
   it is updated, the tool says so, and the default home is not changed.

---

### User Story 2 - List and pick the home screen (Priority: P2)

The user lists the installed launchers and chooses which one is the default.

**Why this priority**: Useful when several launchers are installed, or to switch back.

**Independent Test**: `launcher list` prints every HOME activity; `launcher set <pkg>` makes it
the default.

**Acceptance Scenarios**:

1. **Given** installed launchers, **When** the user runs `launcher list`, **Then** each HOME
   activity is printed.
2. **Given** `launcher set PKG` for a package with a HOME activity, **When** it runs, **Then**
   that activity becomes the default.
3. **Given** `launcher set PKG` for a package without one, **When** it runs, **Then** the tool
   says it is not a launcher and exits with code 1.
4. **Given** `launcher install` or `launcher set` without a value, **When** it runs, **Then** the
   tool says the APK or package is missing and exits with code 2.

---

### User Story 3 - Remove the stock launcher safely (Priority: P1)

The user disables the stock launcher as part of an advanced cleanup, only after a replacement
is installed.

**Why this priority**: Without this guard, the TV could be left with no home screen
(Constitution III).

**Independent Test**: On a fake device with only PatchWall, an advanced plan with
`--replace-launcher` is refused; after adding another launcher, PatchWall is in the plan.

**Acceptance Scenarios**:

1. **Given** `clean --level advanced` without `--replace-launcher`, **When** the plan is built,
   **Then** launcher entries are left out.
2. **Given** `--replace-launcher` and no other launcher installed (TV settings apps don't
   count), **When** the plan is built, **Then** it is refused with a message to install one
   first with `launcher install`.
3. **Given** `--replace-launcher` and another launcher installed, **When** the plan is built,
   **Then** the stock launcher is included, with method `disable`.

### Edge Cases

- All stock launchers are being removed in the same plan: none of them counts as the
  replacement.
- Settings, setup/recovery (`setupwraith`) and factory test apps can show up as HOME activities;
  they never count as a replacement and can't be set as default (fake homes, spec 007).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `launcher install` MUST install the APK with replace (`adb install -r`) and, if
  it added a new package, set that package's HOME activity as the default.
- **FR-002**: `launcher set` MUST set the default with `cmd package set-home-activity` and fail
  if the package has no HOME activity.
- **FR-003**: Launcher bloat entries MUST be left out of every plan unless
  `--replace-launcher` is passed.
- **FR-004**: With `--replace-launcher`, the plan MUST be refused unless at least one HOME
  activity remains whose package is not being removed and is not a settings app.
- **FR-005**: Stock launcher entries MUST use the `disable` method.

### Key Entities

- **HOME activity**: `package/activity` that handles the home intent; listed from the device.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: No combination of flags can leave the TV with no launcher.
- **SC-002**: Replacing the stock launcher takes two commands (`launcher install`,
  `clean --level advanced --replace-launcher --apply`).

## Assumptions

- The user provides the launcher APK; the tool does not download launchers.
- `cmd package set-home-activity` is available on the TV's Android version.
