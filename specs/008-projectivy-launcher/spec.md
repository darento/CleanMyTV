# Feature Specification: Light Home Screen on Google TV (Projectivy)

**Feature Branch**: n/a (spec directory only)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: User description: "Use Projectivy Launcher as the light home screen on the user's
Google TV (MiTV-MOSR4). Keep the stock Google TV launcher installed so it can be undone at once,
guide the user through the steps only they can do on the TV, and let the tool show where the
setup stands."

## Context

Research (2026-11-18) picked Projectivy for Google TV: free, no ads, actively maintained,
installed from Google Play on the TV itself, and able to take over the Home button without
disabling the stock launcher (through an optional accessibility service). Google TV has no
setting to choose the default launcher. On the MOSR4 the default HOME is
`com.google.android.apps.tv.launcherx`, no accessibility service is enabled, and Google Play is
present.

Some steps are the user's alone and CleanMyTV must not do them: signing in and installing from
Google Play, accepting the app's terms, and granting an accessibility permission (a security
setting).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See where the home screen setup stands (Priority: P1)

The user runs `cleanmytv launcher status` and sees the current default home screen, which real
launchers are installed, whether a launcher is taking over the Home button, and the next step
in plain Spanish.

**Why this priority**: Every other step depends on knowing the current state; it's read-only.

**Independent Test**: On fake devices in each state (no launcher, Projectivy installed, Projectivy
default, Projectivy override on), `status` prints the matching state and next step and changes
nothing.

**Acceptance Scenarios**:

1. **Given** only the Google TV launcher, **When** the user runs `launcher status`, **Then** it shows
   Google TV as the default and recommends installing "Projectivy Launcher" from Google Play on
   the TV, with its Play link.
2. **Given** Projectivy installed but not default and its override off, **When** the user runs
   `status`, **Then** it suggests `cleanmytv launcher set com.spocky.projengmenu` and, if Home
   still opens Google TV, enabling Projectivy's Home override on the TV.
3. **Given** Projectivy's accessibility service enabled, **When** the user runs `status`, **Then** it
   says Home is taken over by Projectivy and how to undo it (turn the override off).
4. **Given** any state, **When** `status` runs, **Then** no command that changes the TV is sent.

---

### User Story 2 - Make Projectivy the default without removing Google TV (Priority: P1)

Once Projectivy is installed, `launcher set com.spocky.projengmenu` makes it the default home and
`launcher set com.google.android.apps.tv.launcherx` puts Google TV back.

**Why this priority**: This is the speed gain; it must be reversible with one command.

**Independent Test**: On a fake MOSR4 with Projectivy installed, `set` changes the default home
both ways; Google TV is never disabled by these commands.

**Acceptance Scenarios**:

1. **Given** Projectivy installed, **When** the user runs `launcher set com.spocky.projengmenu`,
   **Then** it becomes the default home and the stock launcher stays installed and enabled.
2. **Given** Projectivy as default, **When** the user runs `launcher set` with the Google TV
   launcher, **Then** Google TV is the default again.

---

### User Story 3 - The README explains the Google TV path (Priority: P2)

The README's "clean layer" section covers Google TV with Projectivy (install from Play, `launcher
status`, `launcher set`, optional override, how to undo), and keeps the classic Android TV path.

**Why this priority**: Users follow the README; today it only covers PatchWall and an APK.

**Independent Test**: The README section names Projectivy, the Play install, `launcher status`,
`launcher set` and the undo steps.

### Edge Cases

- `resolve-activity` isn't available or returns nothing: status says the default couldn't be read
  and still lists installed launchers.
- Another launcher also has an accessibility override enabled: status lists every enabled override
  and warns that two overrides make the Home button misbehave.
- Projectivy updated or reinstalled: status reflects the new state; nothing is cached.
- Disabling the stock launcher stays possible only through `clean --replace-launcher` with the
  spec 007 guard; this spec never does it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `launcher status` MUST show the default home activity, the installed real launchers,
  fake homes, and the enabled accessibility services that belong to installed launchers.
- **FR-002**: `launcher status` MUST print exactly one next step for its state (install / set /
  override / done), and MUST NOT change anything on the TV.
- **FR-003**: Recommended launchers MUST be declared in the profiles (Constitution IV), with name,
  package and Play link. Generic: Projectivy (`com.spocky.projengmenu`), then FLauncher
  (`me.efesser.flauncher`).
- **FR-004**: CleanMyTV MUST NOT install apps from Google Play, accept app terms, or enable
  accessibility services; it tells the user how to do it on the TV.
- **FR-005**: `launcher set` MUST keep working both ways (spec 003/007 rules apply).
- **FR-006**: Everything MUST be testable with the fake device.

### Key Entities

- **Recommended launcher**: name, package, Play link, short reason.
- **Launcher status**: default home, real homes, fake homes, launcher overrides, next step.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the MOSR4, the user goes from Google TV to Projectivy with: install from Play,
  `launcher set`, and at most one setting in Projectivy.
- **SC-002**: Going back to Google TV takes one command or one toggle.
- **SC-003**: After the change, the Home button opens Projectivy and apps, inputs and the remote
  keep working (checked manually on the TV).

## Findings on the MiTV-MOSR4 (2026-11-18)

- `cmd package set-home-activity` is accepted without error but ignored: the default HOME stays
  on `launcherx`. `launcher set` now checks the result and says so.
- Projectivy's "Reemplazar el launcher actual" toggle alone does nothing until its accessibility
  service is enabled in Ajustes > Sistema > Accesibilidad. With both, `launcher status` reports
  the override and Home opens Projectivy (checked by the user).
- Projectivy's channel-list and notification permissions aren't needed and were declined.
- After `adb reboot`, the accessibility service stays enabled and the TV boots straight into
  Projectivy (`mResumedActivity` = Projectivy MainActivity), confirmed by the user.

## Assumptions

- `cmd package set-home-activity` may not stick on Google TV; that's why the override is the
  documented fallback, and SC-003 is checked on the real TV.
- Power-on landing on Projectivy depends on Projectivy's own settings; it's documented, not
  automated.
