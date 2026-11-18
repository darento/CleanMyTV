# Feature Specification: Xiaomi Profile From Community Lists

**Feature Branch**: n/a (spec directory only)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: User description: "Update the Xiaomi (and generic) profile using community debloat
lists so removal is faster to benefit from and safer. Default removal method becomes `disable`,
since every community guide uses it and the one that used uninstall reported broken features.
Add packages found on a real MiTV-MOSR4 (Google TV 11), protect packages that break the TV, move
the Google TV app to moderate, mark entries confirmed on the MOSR4 as verified and record each
entry's source. Existing backups made with the uninstall method must still restore."

## Context

Research done on 2026-11-18 compared one list made for the MiTV-MOSR4 (cleanyourtv) and four
other public Xiaomi TV guides (AlPeFe, rc0j, RamXcorp, tvdebloat) with a `scan` of the user's
MiTV-MOSR4. No source has hardware-tested "safe" ratings, so this spec only adopts what several
sources agree on, what was confirmed on the MOSR4, and the packages sources say break the TV.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Safe cleanup removes Xiaomi telemetry and junk (Priority: P1)

A Xiaomi Google TV owner runs `clean` at the default `safe` level and gets rid of Xiaomi
telemetry and the Xiaomi apps that community lists agree are useless, without losing anything
they use.

**Why this priority**: This is the speed and privacy gain users came for; today the safe level
on a MOSR4 misses all Xiaomi telemetry.

**Independent Test**: On a fake MOSR4 with the packages from the real scan, the safe plan
includes the telemetry and low-risk entries and none of the moderate, advanced or protected
ones.

**Acceptance Scenarios**:

1. **Given** a MOSR4 with `com.miui.tv.analytics`, `com.xiaomi.statistic` and
   `com.xiaomi.tvqs.overseas` installed, **When** the user runs `clean`, **Then** all three are
   in the safe plan, described as telemetry.
2. **Given** `com.mitv.toolhouse`, `com.xiaomi.mitv.tvmanager`, `com.xiaomi.mitv.manualhelp`
   and `com.xiaomi.mimusic2` installed, **When** the user runs `clean`, **Then** they are in the
   safe plan.
3. **Given** the Google TV app (`com.google.android.videos`) installed, **When** the user runs
   `clean` at `safe`, **Then** it is not in the plan; it appears only from `moderate`, with a
   note that on Google TV it powers the home screen.

---

### User Story 2 - Removals are disabled, not uninstalled (Priority: P1)

Every removal in the lists disables the app for the user instead of uninstalling it for the
user, matching what every community guide does.

**Why this priority**: Disabling is the gentlest reversible change; the one guide that
uninstalled reported broken features (options button, picture settings).

**Independent Test**: A safe `clean --apply` on a fake device issues only disable commands, and
`restore` brings the packages back.

**Acceptance Scenarios**:

1. **Given** any planned package, **When** the user runs `clean --apply`, **Then** it is
   disabled for the user, and the plan shows `disable` as its method.
2. **Given** a backup created before this change with `uninstall` entries, **When** the user
   runs `restore`, **Then** those packages are restored as before.
3. **Given** packages disabled by CleanMyTV, **When** the user runs `scan`, **Then** they are
   listed as already removed, not as installed bloat.

---

### User Story 3 - Packages that break the TV can never be removed (Priority: P1)

Packages that community sources say break the remote, Netflix, inputs, settings, casting or boot
are protected, so neither the lists nor `--include` can remove them.

**Why this priority**: Constitution III. Two public guides remove the Bluetooth remote pairing
package; `scan` on the MOSR4 currently lists several of these as "unknown" packages the user is
invited to `--include`.

**Independent Test**: `clean --include <pkg>` is refused for each protected package, and `scan`
no longer lists them as unknown.

**Acceptance Scenarios**:

1. **Given** `--include com.xiaomi.android.tvsetup.partnercustomizer` (or any package in FR-005),
   **When** the plan is built, **Then** it is refused and nothing changes.
2. **Given** a MOSR4 scan, **When** it lists unknown Xiaomi packages, **Then** protected ones
   (settings, live TV, Netflix service, remote pairing) are not among them.

---

### User Story 4 - Moderate and advanced levels cover features and updates (Priority: P2)

Users who don't use some features can remove PatchWall ad rows, content sharing and Miracast at
`moderate`, and firmware updates at `advanced`, with a clear warning about security.

**Why this priority**: Useful, but each removes something someone may use.

**Independent Test**: The moderate plan adds the PatchWall rows, smartshare and Miracast; the
advanced plan adds the update packages, and their description warns that security patches stop.

**Acceptance Scenarios**:

1. **Given** `--level moderate`, **When** the plan is built, **Then** it includes
   `com.mitv.tvhome.mitvplus`, `com.mitv.tvhome.oemtab`, `com.xiaomi.mitv.smartshare` and
   `com.xiaomi.wfdsinkhelperservice` if installed.
2. **Given** `--level advanced`, **When** the plan is built, **Then** it includes
   `com.xiaomi.mitv.updateservice`, `com.mitv.upgrader` and `com.mitv.ABUpdateStatus`, each
   described as stopping firmware and security updates.

---

### User Story 5 - Users can tell what was tested (Priority: P3)

`scan` marks entries that were never confirmed on a real TV, and each entry records where it
came from.

**Why this priority**: Helps users and contributors judge risk; package names change between
models.

**Independent Test**: Entries confirmed on the MOSR4 show no "unverified" mark; every Xiaomi
entry has a source.

**Acceptance Scenarios**:

1. **Given** a MOSR4 scan, **When** it lists bloat present on the TV, **Then** entries confirmed
   on the MOSR4 show no "sin verificar" mark, and the rest still do.
2. **Given** the Xiaomi profile, **When** a contributor reads it, **Then** every entry names its
   source (MOSR4 scan, cleanyourtv, other guide).

### Edge Cases

- Some firmware re-enables a disabled package after a reboot (reported for Netflix): `scan`
  then shows it as installed again and the next `clean` disables it again.
- A package already uninstalled for the user by v0.1.0 is not installed any more, so it is not
  planned again; `restore` still brings it back.
- An entry's package is also protected: the profile itself is inconsistent. Tests must catch it,
  so the user never sees a refused plan caused by the lists.
- Older Android TV (non-Google TV) Xiaomi models: the same entries apply when the packages
  exist; packages that don't exist are simply not planned.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The default removal method for bloat entries MUST be `disable`. Entries MAY still
  use `uninstall` only when there is a stated reason.
- **FR-002**: `restore` MUST keep restoring entries recorded with either method.
- **FR-003**: The Xiaomi profile MUST include as `safe`: `com.miui.tv.analytics`,
  `com.xiaomi.statistic`, `com.xiaomi.tvqs.overseas` (telemetry), `com.mitv.toolhouse`,
  `com.xiaomi.mitv.tvmanager`, `com.xiaomi.mitv.manualhelp`, `com.xiaomi.mimusic2`.
- **FR-004**: The Xiaomi profile MUST include as `moderate`: `com.mitv.tvhome.mitvplus`,
  `com.mitv.tvhome.oemtab` (PatchWall ad rows), `com.xiaomi.mitv.smartshare`,
  `com.xiaomi.wfdsinkhelperservice` (Miracast); and as `advanced`:
  `com.xiaomi.mitv.updateservice`, `com.mitv.upgrader`, `com.mitv.ABUpdateStatus`, each
  described as stopping firmware and security updates.
- **FR-005**: These MUST be protected: `com.xiaomi.android.tvsetup.partnercustomizer` (Bluetooth
  remote pairing), `com.mitv.overseaservice` (Netflix key), `mitv.service`,
  `com.xiaomi.gtv.settings`, `com.mitv.livetv` and every `com.mitv.livetv.*` package (inputs and
  tuner), `com.google.android.tv.remote.service`, `com.android.location.fused` (boot loop),
  `com.google.android.apps.mediashell` (Chromecast).
- **FR-006**: `com.google.android.videos` MUST move to `moderate`, with a description saying it
  powers the Google TV home screen.
- **FR-007**: Entries confirmed present on the MOSR4 MUST be marked verified; all others keep
  `verified=False`.
- **FR-008**: Every Xiaomi entry MUST record its source.
- **FR-009**: No package may be both a bloat entry and protected, in any profile or merged
  profile; a test MUST enforce it.
- **FR-010**: Everything MUST be testable with the fake device (Constitution V).

### Key Entities

- **Bloat entry**: package, description, level, method (now `disable` by default), launcher
  flag, verified flag, source.
- **Protected package**: exact name or prefix that no plan may include.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On a MOSR4, the safe level removes all 3 Xiaomi telemetry packages found by `scan`.
- **SC-002**: 0 packages that public guides report as breaking the remote, Netflix, inputs,
  settings, casting or boot can be removed by any level or `--include`.
- **SC-003**: Every backup from v0.1.0 or spec 005 still restores 100% of its packages.
- **SC-004** (verified on the MOSR4, 2026-11-18): After a safe `clean --apply` on the MOSR4, the home screen, remote, HDMI inputs,
  Netflix and casting keep working (checked manually on the real TV).

## Assumptions

- Package names come from the MOSR4 scan of 2026-11-18 and the public guides listed in Context;
  other Xiaomi models may differ, which `scan` shows.
- Protecting Chromecast (`mediashell`) instead of offering it as an option is the safer default;
  it can be revisited if users ask for it.
- Launcher replacement on Google TV (and the `setupwraith` HOME issue) is out of scope; it gets
  its own spec.
- Performance tweaks stay as they are (animations 0.5x, cache trim); limiting background
  processes is not added.
