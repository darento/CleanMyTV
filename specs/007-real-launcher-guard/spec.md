# Feature Specification: Only Real Launchers Count as a Replacement

**Feature Branch**: n/a (spec directory only)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: User description: "The launcher guard counts `com.google.android.tungsten.setupwraith`
(a setup/recovery screen that declares HOME) as an alternative launcher, so on a Google TV
`--replace-launcher` would let the user disable the only real home screen. Only real launchers
must count, and the list of fake homes must live in the profiles, not in core."

## Context

Found on a real MiTV-MOSR4 (Google TV 11): `launcher list` shows three HOME activities —
`com.google.android.apps.tv.launcherx` (the real home screen),
`com.google.android.tungsten.setupwraith/.RecoveryActivity` and
`com.android.tv.settings/.system.FallbackHome`. The guard from spec 003 only ignores the two
settings apps, so setupwraith counts as a replacement. Community notes (cleanyourtv, MiTV-MOOQ0)
also report `com.duokan.factorytest` declaring HOME on Xiaomi TVs: with the stock launcher
disabled, Home can land on the factory test app.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The stock launcher can't be removed without a real replacement (Priority: P1)

A Google TV owner runs `clean --level advanced --replace-launcher` without having installed a
launcher. The tool refuses, as it does on classic Android TV.

**Why this priority**: Constitution III. Today this command would leave the TV with no usable
home screen.

**Independent Test**: On a fake MOSR4 (launcherx, setupwraith, settings FallbackHome), the plan
is refused; after adding a real launcher it includes launcherx.

**Acceptance Scenarios**:

1. **Given** a MOSR4 whose only HOME activities are launcherx, setupwraith and settings,
   **When** the user runs `clean --level advanced --replace-launcher`, **Then** the plan is
   refused with the message to install a launcher first.
2. **Given** a real launcher (e.g. FLauncher) installed as well, **When** the user runs the same
   command, **Then** launcherx is in the plan.
3. **Given** a Xiaomi TV where `com.duokan.factorytest` declares HOME, **When** the plan is
   built, **Then** it doesn't count as a replacement.

---

### User Story 2 - A fake home can't be set as the default (Priority: P1)

`launcher set` and `launcher install` never make a setup, recovery, settings or factory screen
the default home.

**Why this priority**: Same outcome as Story 1 by another path.

**Independent Test**: `launcher set com.google.android.tungsten.setupwraith` is refused;
installing an APK that isn't a launcher fails without changing the default.

**Acceptance Scenarios**:

1. **Given** `launcher set <fake home package>`, **When** it runs, **Then** it is refused, exit
   code 1, and the default home is unchanged.
2. **Given** `launcher install` with an APK whose package has no HOME activity, **When** it runs,
   **Then** the tool says the app isn't a launcher, exit code 1, and the default home is unchanged.
3. **Given** `launcher list`, **When** it runs, **Then** fake homes are shown marked as "no es un
   launcher".

### Edge Cases

- The real replacement is itself being removed in the same plan: it doesn't count (spec 003).
- A device with no fake homes behaves as before.
- Fake homes are matched by package (exact or prefix ending in `.`), like protected packages.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Profiles MUST declare which packages declare HOME without being launchers. Generic:
  `com.android.tv.settings`, `com.android.settings`, `com.google.android.tungsten.setupwraith`.
  Xiaomi: `com.duokan.factorytest`. Merged profiles combine both lists.
- **FR-002**: The launcher guard MUST only count HOME activities whose package is neither a fake
  home nor being removed.
- **FR-003**: `launcher set` MUST refuse fake homes; `launcher install` MUST refuse to set a
  default when the installed package has no HOME activity, and MUST never fall back to another
  package.
- **FR-004**: `launcher list` MUST mark fake homes.
- **FR-005**: The device-independent core MUST contain no package names (Constitution IV); a test
  MUST check it.

### Key Entities

- **Fake home**: package that declares the HOME intent but isn't a usable home screen.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the MOSR4, `clean --level advanced --replace-launcher` without a third-party
  launcher is refused (checked as a dry run on the real TV).
- **SC-002**: No CLI command can make a fake home the default.

## Assumptions

- Launcher replacement itself (installing FLauncher/Projectivy on Google TV, Home button,
  `set_auto_play`) is out of scope; this spec only makes the guard correct.
